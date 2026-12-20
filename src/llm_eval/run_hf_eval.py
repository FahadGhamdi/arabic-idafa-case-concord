#!/usr/bin/env python3
"""Run the two probe tasks with a Hugging Face model directly on this Mac (Apple-silicon GPU if available).
  python run_hf_eval.py --model ALLaM-AI/ALLaM-7B-Instruct-preview --local
Writes results_<model>.jsonl in the same format as run_llm_eval.py (resumable); score with score_llm.py."""
import argparse, csv, itertools, json, os, random, re, sys, time

# models that ship no chat template (e.g. AceGPT-v2-8B-Chat): use the <User>/<Assistant> format from the model card samples
PLAIN_TPL = ("{{ bos_token }}{% for m in messages %}{% if m['role'] == 'system' %}{{ m['content'] }}\n\n"
             "{% elif m['role'] == 'user' %}<User>: {{ m['content'] }}\n{% else %}<Assistant>: {{ m['content'] }}\n{% endif %}{% endfor %}"
             "{% if add_generation_prompt %}<Assistant>: {% endif %}")
def cut_turn(s):   # stop at a new turn the model invents
    for mark in ('<User>', '\n<Assistant>', '<Assistant>:'):
        k = s.find(mark)
        if k > 0: s = s[:k]
    return s.strip()
ap=argparse.ArgumentParser(); ap.add_argument('--model',required=True); ap.add_argument('--stim',default='llm_stimuli.tsv'); ap.add_argument('--tasks',default='B,A')
ap.add_argument('--limit',type=int,default=0); ap.add_argument('--local',action='store_true'); ap.add_argument('--dry',action='store_true'); ap.add_argument('--smoke',type=int,default=0); ap.add_argument('--out',default=''); ap.add_argument('--download-only',action='store_true'); ap.add_argument('--subset',default='')
a=ap.parse_args()
if sys.platform=='darwin' and not a.dry:   # keep the Mac awake while this process runs (downloads, long jobs)
    import subprocess as _sp; _sp.Popen(['caffeinate','-i','-w',str(os.getpid())])
BF16='gemma' in a.model.lower()          # Gemma is trained in bfloat16 and is numerically unstable in float16
FLAGS={}
if os.path.exists('gen_flags.json'):
    _fl=json.load(open('gen_flags.json'))
    FLAGS=next((v for k,v in _fl.items() if isinstance(v,dict) and k.lower() in a.model.lower()),{})
out=a.out or ('results_'+re.sub(r'[^A-Za-z0-9_.-]+','_',a.model)+(FLAGS.get('tag') or ('_bf16' if BF16 else ''))+'.jsonl')
SYS_A='أنت مدقق لغوي. شكّل الجملة التي يرسلها المستخدم تشكيلًا كاملًا يشمل حركات أواخر الكلمات. أعد الجملة المشكولة فقط في سطر واحد، دون أي شرح ودون تغيير الكلمات أو ترتيبها.'
SYS_B='أنت مدقق لغوي. سيعطيك المستخدم جملة غير مشكولة وكلمة منها وثلاثة ضبوط محتملة لآخر هذه الكلمة. أجب برقم الضبط الصحيح إعرابيًا فقط (1 أو 2 أو 3) دون أي شرح.'
SYS_T='أنت مدقق لغوي. سيعطيك المستخدم جملة غير مشكولة ونعتًا ورد فيها. اكتب الاسم الذي يصفه هذا النعت في الجملة كما ورد فيها، كلمة واحدة فقط دون أي شرح.'
SHOTS=[('ذهب الطالب إلى المدرسة صباحا','ذَهَبَ الطَّالِبُ إِلَى الْمَدْرَسَةِ صَبَاحًا'),
       ('قرأ محمد الكتاب في المكتبة','قَرَأَ مُحَمَّدٌ الْكِتَابَ فِي الْمَكْتَبَةِ'),
       ('إن العلم نور','إِنَّ الْعِلْمَ نُورٌ')]
FEW=[m for u,v in SHOTS for m in ({'role':'user','content':u},{'role':'assistant','content':v})]
# prompt-robustness variants, fixed before running (12 Nov 2026): same task, different wording and turn structure
SYS_V1='أضف الحركات إلى الجملة التالية تشكيلًا كاملًا، بما في ذلك علامات الإعراب في أواخر الكلمات. اكتب الجملة مشكولةً فقط، ولا تغيّر أي كلمة ولا ترتيبها.'
USR_V2='شكّل الجملة الآتية تشكيلًا تامًّا مع ضبط أواخر الكلمات، وأجب بالجملة المشكولة وحدها دون أي تعليق:\n'
# head-information interventions (12 Nov 2026): does making the head explicit change the produced case?
#  H1 = the model first names the head itself, then diacritizes (self-elicited);  H2 = we state the true head;  H3 = we state the WRONG (nearer) head
USR_H1='الجملة: {s}\nأولًا اكتب في سطر واحد: المنعوت: ثم الاسم الذي يصفه النعت «{a}». ثم اكتب في السطر التالي الجملة مشكولةً تشكيلًا كاملًا.'
USR_H2='الجملة: {s}\nملاحظة: النعت «{a}» يصف «{h}».\nشكّل الجملة تشكيلًا كاملًا.'
USR_H5='الجملة: {s}\nملاحظة: انتبه إلى كلمة «{h}» في الجملة.\nشكّل الجملة تشكيلًا كاملًا.'   # salience control: points at the head, states no relation
VOW={'u':'ُ','a':'َ','i':'ِ'}
# alternative wording of H2/H5 (fixed 12 Nov 2026 21:35 UTC, before running): note BEFORE the sentence, different phrasing
USR_H2b='«{a}» في الجملة التالية نعتٌ لكلمة «{h}».\nالجملة: {s}\nشكّلها تشكيلًا كاملًا.'
USR_H5b='في الجملة التالية كلمة «{h}».\nالجملة: {s}\nشكّلها تشكيلًا كاملًا.'
# matched control (expert, fixed 12 Nov 2026 21:40 UTC before running): same two words, same order and position as H2/H2b, no relation
USR_H6='الجملة: {s}\nملاحظة: «{a}» و«{h}» كلمتان في الجملة.\nشكّل الجملة تشكيلًا كاملًا.'
USR_H6b='«{a}» و«{h}» كلمتان في الجملة التالية.\nالجملة: {s}\nشكّلها تشكيلًا كاملًا.'
def split_head(resp):
    head='';keep=[]
    for line in resp.split('\n'):
        if 'المنعوت' in line: head=line.split(':',1)[-1].strip() if ':' in line else line
        elif line.strip(): keep.append(line.strip())
    return head,(keep[-1] if keep else '')
ENDS=[('u','ُ'),('a','َ'),('i','ِ')]; PERMS=list(itertools.permutations(ENDS))
rows=list(csv.DictReader(open(a.stim,encoding='utf8'),delimiter='\t'))
random.Random(7).shuffle(rows)                       # representative partial results if the run is interrupted
if a.subset: keep=set(open(a.subset).read().split()); rows=[r for r in rows if r['id'] in keep]
if a.limit: rows=rows[:a.limit]
if a.smoke: rows=rows[:a.smoke]
done=set()
if os.path.exists(out) and not a.smoke:
    for l in open(out,encoding='utf8'):
        try: j=json.loads(l); done.add((j['id'],j['task']))
        except Exception: pass

def drain_queue():
    """Run follow-up jobs listed in queue.txt (one shell command per line) that are not yet in queue_done.txt.
    Children do not drain the queue themselves."""
    import subprocess
    if os.environ.get('CASE_QUEUE_CHILD') or a.dry: return
    while True:
        jobs=[l.strip() for l in open('queue.txt',encoding='utf8')] if os.path.exists('queue.txt') else []
        doneq=set(l.split('\t',1)[1].strip() for l in open('queue_done.txt',encoding='utf8') if '\t' in l) if os.path.exists('queue_done.txt') else set()
        todo=[j for j in jobs if j and not j.startswith('#') and j not in doneq]
        if not todo: return
        j=todo[0]; print('>>> queue job:',j,flush=True)
        with open('queue.log','a',encoding='utf8') as lg:
            lg.write(f'\n===== {time.ctime()} START {j}\n'); lg.flush()
            rc=subprocess.run(j,shell=True,stdout=lg,stderr=subprocess.STDOUT,env=dict(os.environ,CASE_QUEUE_CHILD='1')).returncode
            lg.write(f'===== {time.ctime()} END rc={rc}\n')
        open('queue_done.txt','a',encoding='utf8').write(f'{rc}\t{j}\n')

def patched_config(model_id):
    """Map rope types unknown to the installed transformers (e.g. 'axial' on Gemma 4's unused vision tower) to 'default'."""
    from transformers import AutoConfig
    try: cfg=AutoConfig.from_pretrained(model_id,local_files_only=True)
    except Exception: return None
    try: from transformers.modeling_rope_utils import ROPE_INIT_FUNCTIONS as R
    except Exception: R={}
    for sub in [cfg]+[getattr(cfg,k) for k in dir(cfg) if k.endswith('_config') and hasattr(getattr(cfg,k,None),'to_dict')]:
        rp=getattr(sub,'rope_parameters',None)
        if isinstance(rp,dict) and rp.get('rope_type') not in (None,'default') and rp.get('rope_type') not in R:
            print('patching unknown rope_type',rp['rope_type'],'-> default in',type(sub).__name__,flush=True); rp['rope_type']='default'
    return cfg

def ensure_local(repo, tries=40, stall=300):
    """Make sure `repo` is fully in the local HF cache. Downloads over plain HTTP (resumable), in a child process
    that is killed and restarted whenever the download stops growing for `stall` seconds."""
    import subprocess, glob
    if os.path.isdir(repo): return True
    os.environ.setdefault('HF_HUB_DISABLE_XET','1')
    try:
        from huggingface_hub import snapshot_download
        snap=snapshot_download(repo, local_files_only=True)
        idx=os.path.join(snap,'model.safetensors.index.json')
        need=sorted(set(json.load(open(idx))['weight_map'].values())) if os.path.exists(idx) else ['model.safetensors']
        missing=[w for w in need if not os.path.exists(os.path.join(snap,w))]
        if not missing: print('cached:',repo,flush=True); return True
        print('cache incomplete for',repo,'- missing',missing[:3],flush=True)
    except Exception: pass
    hub=os.environ.get('HF_HUB_CACHE') or os.path.join(os.environ.get('HF_HOME',os.path.expanduser('~/.cache/huggingface')),'hub')
    root=os.path.join(hub,'models--'+repo.replace('/','--'))
    code=("import sys; from huggingface_hub import snapshot_download; "
          "snapshot_download(sys.argv[1], allow_patterns=['*.json','*.safetensors','*.model','*.txt','*.jinja','tokenizer*'])")
    env=dict(os.environ, HF_HUB_DISABLE_XET='1', HF_HUB_DOWNLOAD_TIMEOUT='60', HF_HUB_ETAG_TIMEOUT='60')
    size=lambda: sum(os.path.getsize(p) for p in glob.glob(root+'/**/*',recursive=True) if os.path.isfile(p))
    for i in range(1,tries+1):
        print(f'download {repo}: try {i}',flush=True)
        p=subprocess.Popen([sys.executable,'-c',code,repo],env=env); last=(size(),time.time())
        while p.poll() is None:
            time.sleep(20); s=size()
            if s!=last[0]: last=(s,time.time()); print(f'  {repo}: {s/1e9:.1f} GB',flush=True)
            elif time.time()-last[1]>stall: print('  stalled; restarting',flush=True); p.kill(); p.wait(); break
        if p.returncode==0: print('download complete:',repo,flush=True); return True
        time.sleep(15)
    print('!!! download failed:',repo,flush=True); return False
if a.dry:
    def gen(msgs,n): return 'dry'
else:
    if a.download_only: raise SystemExit(0 if ensure_local(a.model) else 1)
    drain_queue()
    if a.local and not ensure_local(a.model): raise SystemExit('model not available: '+a.model)
    import torch
    from transformers import AutoTokenizer
    dev='mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
    if FLAGS.get('device'): dev=FLAGS['device']
    print('device:',dev,'| torch',torch.__version__,flush=True)
    tok=AutoTokenizer.from_pretrained(a.model,local_files_only=a.local)
    if not getattr(tok, 'chat_template', None): tok.chat_template = PLAIN_TPL; print('no chat template: using <User>/<Assistant> format', flush=True)
    model=None; err=None
    import transformers
    for cls in ['AutoModelForCausalLM','AutoModelForImageTextToText']:
        if not hasattr(transformers,cls): continue
        try:
            dt=(torch.bfloat16 if BF16 else torch.float16) if dev!='cpu' else torch.float32
            if FLAGS.get('dtype'): dt=getattr(torch,FLAGS['dtype'])
            FL=FLAGS
            print('device:',dev,'dtype:',dt,'flags:',FL,flush=True)
            xkw={'attn_implementation':FL['attn_implementation']} if FL.get('attn_implementation') else {}
            cfg=patched_config(a.model)
            if cfg is not None: xkw['config']=cfg
            dkw='dtype' if int(transformers.__version__.split('.')[0])>=5 else 'torch_dtype'   # 4.x silently ignores 'dtype'
            model=getattr(transformers,cls).from_pretrained(a.model,local_files_only=a.local,**{dkw:dt},**xkw)
            print('param dtype:',next(model.parameters()).dtype,flush=True)
            print('loaded with',cls,flush=True); break
        except Exception as e: err=e; print('load failed with',cls,':',repr(e)[:300],flush=True)
    if model is None: raise SystemExit('could not load model: '+repr(err)[:500])
    model.to(dev).eval()
    def encode(msgs):
        for variant in ((msgs,[{'role':'user','content':msgs[0]['content']+'\n\n'+msgs[1]['content']}]+msgs[2:]) if len(msgs)>1 and msgs[0]['role']=='system' else (msgs,)):   # some templates reject a system turn
            for kw in ({'enable_thinking':False},{}):
                try: return tok.apply_chat_template(variant,add_generation_prompt=True,return_tensors='pt',return_dict=True,**kw)
                except Exception as e: last=e
        print('no usable chat template (',repr(last)[:120],'); using plain [INST] prompt',flush=True)
        return tok('[INST] '+msgs[0]['content']+'\n\n'+msgs[1]['content']+' [/INST]',return_tensors='pt')
    def gen(msgs,n):
        enc={k:v.to(dev) for k,v in encode(msgs).items() if hasattr(v,'to')}
        with torch.no_grad(): o=model.generate(**enc,max_new_tokens=n,do_sample=False,**(FL.get('generate') or {}))
        return cut_turn(tok.decode(o[0][enc['input_ids'].shape[1]:],skip_special_tokens=True))
    def logp(texts):
        out=[]
        for t in texts:
            enc=tok(t,return_tensors='pt'); ids=enc['input_ids'].to(dev)
            if tok.bos_token_id is not None and ids[0,0].item()!=tok.bos_token_id:
                ids=torch.cat([torch.tensor([[tok.bos_token_id]],device=dev),ids],1)
            with torch.no_grad(): lg=model(input_ids=ids).logits.float()
            lp=torch.log_softmax(lg[0,:-1],-1).gather(1,ids[0,1:,None]).sum().item(); out.append(lp)
        return out
f=open(out if not a.smoke else os.devnull,'a',encoding='utf8'); t0=time.time(); n=0
ROT=[('u','a','i'),('a','i','u'),('i','u','a')]          # each vowel once in each position -> position bias cancels
DI=dict(ENDS)
def emit(rec):
    global n
    f.write(json.dumps({'model':a.model,**rec},ensure_ascii=False)+'\n'); f.flush(); n+=1
    if a.smoke: print(f'[smoke {rec["task"]}] {stim_sent}  ->  {rec.get("response",rec.get("logp"))!r}',flush=True)
    elif n%100==0: print(f'{a.model}: {n} records, {time.time()-t0:.0f}s',flush=True)
for task in a.tasks.split(','):
    for r in rows:
        stim_sent=r['sent']
        if task=='A':
            if (r['id'],'A') in done: continue
            emit({'id':r['id'],'task':'A','response':gen([{'role':'system','content':SYS_A},{'role':'user','content':r['sent']}],160)})
        elif task in ('NA','NA2'):   # natural text (PADT, fixed 13 Nov 2026): same prompts as A/A2, token budget scaled to length
            if (r['id'],task) in done: continue
            nt=min(1024,12*len(r['sent'].split())+40)
            msgs=[{'role':'system','content':SYS_A}]+(FEW if task=='NA2' else [])+[{'role':'user','content':r['sent']}]
            emit({'id':r['id'],'task':task,'response':gen(msgs,nt)})
        elif task=='A2':  # same instruction as A, plus three demonstrations of full diacritization
            if (r['id'],'A2') in done: continue
            emit({'id':r['id'],'task':'A2','response':gen([{'role':'system','content':SYS_A}]+FEW+[{'role':'user','content':r['sent']}],160)})
        elif task in ('Av1','Av2','Arep'):   # robustness: reworded system prompt / user-only prompt / exact rerun of A
            if (r['id'],task) in done: continue
            msgs={'Av1':[{'role':'system','content':SYS_V1},{'role':'user','content':r['sent']}],
                  'Av2':[{'role':'user','content':USR_V2+r['sent']}],
                  'Arep':[{'role':'system','content':SYS_A},{'role':'user','content':r['sent']}]}[task]
            emit({'id':r['id'],'task':task,'response':gen(msgs,160)})
        elif task in ('H1','H2','H3','H4','H5','H2b','H5b','H6','H6b','H3b'):
            if (r['id'],task) in done: continue
            w=r['sent'].split(); ia=int(r['i_adj']); near=w[ia-1]
            true_h = near if r['cond']=='L1' else r['n1_word']
            wrong_h = r['n1_word'] if r['cond']=='L1' else near
            true_case = 'i' if r['cond']=='L1' else r['gold_n1']   # the nearer noun is always genitive
            if task=='H1': u=USR_H1.format(s=r['sent'],a=r['adj_word'])
            elif task=='H5': u=USR_H5.format(s=r['sent'],h=true_h)
            elif task=='H5b': u=USR_H5b.format(s=r['sent'],h=true_h)
            elif task=='H6': u=USR_H6.format(s=r['sent'],a=r['adj_word'],h=true_h)
            elif task=='H6b': u=USR_H6b.format(s=r['sent'],a=r['adj_word'],h=true_h)
            elif task=='H2b': u=USR_H2b.format(s=r['sent'],a=r['adj_word'],h=true_h)
            elif task=='H3b':
                if r['cond']=='P0': continue
                u=USR_H2b.format(s=r['sent'],a=r['adj_word'],h=wrong_h)   # alt wording, WRONG head (fixed 13 Nov 09:57 UTC before running)
            elif task=='H4': u=USR_H2.format(s=r['sent'],a=r['adj_word'],h=true_h+VOW[true_case])   # true head shown with its case vowel
            else:
                if task=='H3' and r['cond']=='P0': continue          # no competing noun
                u=USR_H2.format(s=r['sent'],a=r['adj_word'],h=true_h if task=='H2' else wrong_h)
            raw=gen([{'role':'system','content':SYS_A},{'role':'user','content':u}],200)
            head,sent=split_head(raw) if task=='H1' else ('',raw.split('\n')[-1].strip() if raw.strip() else raw)
            emit({'id':r['id'],'task':task,'response':sent,'head':head,'raw':raw})
        elif task=='L':   # plausibility: log-probability of the undiacritized sentence under this model (no prompt)
            if (r['id'],'L') in done: continue
            n=len(tok(r['sent'])['input_ids'])
            emit({'id':r['id'],'task':'L','response':'','lp':logp([r['sent']])[0],'ntok':n})
        elif task=='T':   # attachment question: which noun does the adjective describe? (open answer)
            if (r['id'],'T') in done: continue
            emit({'id':r['id'],'task':'T','response':gen([{'role':'system','content':SYS_T},{'role':'user','content':f'الجملة: {r["sent"]}\nالنعت: {r["adj_word"]}'}],16)})
        elif task=='B':   # selection suite: C = log-probability of the three vowelled variants; B3r* = instructed choice in 3 rotations
            if (r['id'],'C') not in done and not a.dry:
                w=r['sent'].split(); k=int(r['i_adj'])
                vs=[' '.join(w[:k]+[w[k]+DI[v]]+w[k+1:]) for v in 'uai']
                emit({'id':r['id'],'task':'C','logp':dict(zip('uai',logp(vs)))})
            for ri,order in enumerate(ROT):
                if (r['id'],f'B3r{ri}') in done: continue
                opts='\n'.join(f'{q+1}) {r["adj_word"]}{DI[v]}' for q,v in enumerate(order))
                resp=gen([{'role':'system','content':SYS_B},{'role':'user','content':f'الجملة: {r["sent"]}\nالكلمة: {r["adj_word"]}\nالخيارات:\n{opts}'}],12)
                emit({'id':r['id'],'task':f'B3r{ri}','response':resp,'order':list(order)})
print('finished',a.model,a.tasks,'->',out,flush=True)
drain_queue()
