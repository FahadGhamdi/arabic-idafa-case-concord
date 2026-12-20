#!/usr/bin/env python3
"""Find a generation setup under which a Gemma model diacritizes without degenerate loops.
Tries several configurations on a few sentences, logs every output, and writes gen_flags.json with the first
configuration that produces no repeated-diacritic loops and reproduces the words of at least most sentences.
If a fix is found, task-A records produced under the broken setup are moved out of the results file so they get redone."""
import json, os, re, sys, time, csv, shutil
import torch
from transformers import AutoTokenizer
import transformers
model_id=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else 'all'
SYS_A='أنت مدقق لغوي. شكّل الجملة التي يرسلها المستخدم تشكيلًا كاملًا يشمل حركات أواخر الكلمات. أعد الجملة المشكولة فقط في سطر واحد، دون أي شرح ودون تغيير الكلمات أو ترتيبها.'
rows=list(csv.DictReader(open('llm_stimuli.tsv',encoding='utf8'),delimiter='\t'))
sents=[rows[i]['sent'] for i in (0,5,17,40,77,300)]
DIAC='[ً-ْ]'
loop=lambda t: bool(re.search(f'({DIAC})\\1{{2,}}',t))
strip=lambda w: re.sub(DIAC,'',w)
same_words=lambda s,t: [strip(x) for x in re.sub('[^ء-ْ ]',' ',t).split()]==s.split()
tok=AutoTokenizer.from_pretrained(model_id,local_files_only=True)
def encode(msgs):
    for variant in (msgs,[{'role':'user','content':msgs[0]['content']+'\n\n'+msgs[1]['content']}]):
        for kw in ({'enable_thinking':False},{}):
            try: return tok.apply_chat_template(variant,add_generation_prompt=True,return_tensors='pt',return_dict=True,**kw)
            except Exception as e: last=e
    raise last
def patched_config():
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
def load(dev,dtype,attn):
    kw={'local_files_only':True}; cfg=patched_config()
    if cfg is not None: kw['config']=cfg
    if attn: kw['attn_implementation']=attn
    for cls in ['AutoModelForCausalLM','AutoModelForImageTextToText']:
        if not hasattr(transformers,cls): continue
        try:
            dkw='dtype' if int(transformers.__version__.split('.')[0])>=5 else 'torch_dtype'   # 4.x silently ignores 'dtype'
            m=getattr(transformers,cls).from_pretrained(model_id,**{dkw:dtype},**kw)
            print('   loaded',cls,'param dtype:',next(m.parameters()).dtype,flush=True)
            return m.to(dev).eval()
        except Exception as e: err=e
    raise err
mps='mps' if torch.backends.mps.is_available() else 'cpu'
if MODE=='fp32':     # Gemma: does float32 on the Mac GPU avoid the bf16 fault? CPU float32 is the known-good fallback
    CONFIGS=[('MPS float32 (sdpa, cache)',mps,torch.float32,None,{}),('CPU float32 reference','cpu',torch.float32,'eager',{})]
elif MODE=='g2':     # Gemma-2-based models: bfloat16 on the Mac GPU (eager attention, as Gemma 2 requires) vs CPU float32
    CONFIGS=[('MPS bfloat16 eager',mps,torch.bfloat16,'eager',{}),('MPS float32 eager',mps,torch.float32,'eager',{}),('CPU float32 reference','cpu',torch.float32,'eager',{})]
elif MODE=='big':    # models too large for a CPU float32 reference: compare bfloat16 and float16 on the Mac GPU
    CONFIGS=[('MPS bfloat16',mps,torch.bfloat16,None,{}),('MPS float16',mps,torch.float16,None,{})]
elif MODE=='check':  # any model: compare the setting used in the runs (MPS float16) with CPU float32
    CONFIGS=[('MPS float16',mps,torch.float16,None,{}),('MPS float32',mps,torch.float32,None,{}),('CPU float32 reference','cpu',torch.float32,'eager',{})]
else: CONFIGS=[('default (sdpa, cache)',mps,torch.bfloat16,None,{}),
         ('eager attention, cache',mps,torch.bfloat16,'eager',{}),
         ('sdpa, no cache',mps,torch.bfloat16,None,{'use_cache':False}),
         ('eager attention, no cache',mps,torch.bfloat16,'eager',{'use_cache':False}),
         ('CPU float32 reference',  'cpu',torch.float32,'eager',{})]
if MODE=='fp32' or MODE=='check': pass
results=[]; current=None
print('rendered prompt:',repr(tok.decode(encode([{'role':'system','content':SYS_A},{'role':'user','content':sents[0]}])['input_ids'][0]))[:400],flush=True)
for name,dev,dt,attn,gk in CONFIGS:
    key=(dev,dt,attn)
    try:
        if current is None or current[0]!=key:
            current=None; import gc; gc.collect()
            current=(key,load(dev,dt,attn))
        m=current[1]; outs=[]; t=time.time()
        for s in sents:
            enc={k:v.to(dev) for k,v in encode([{'role':'system','content':SYS_A},{'role':'user','content':s}]).items() if hasattr(v,'to')}
            with torch.no_grad(): o=m.generate(**enc,max_new_tokens=80,do_sample=False,**gk)
            outs.append(tok.decode(o[0][enc['input_ids'].shape[1]:],skip_special_tokens=True).strip())
        nl=sum(map(loop,outs)); nw=sum(same_words(s,t) for s,t in zip(sents,outs))
        print(f'\n=== {name}: loops {nl}/{len(sents)}, words reproduced {nw}/{len(sents)}, {time.time()-t:.0f}s',flush=True)
        for s,t in zip(sents,outs): print('   ',s,' => ',t[:120],flush=True)
        results.append(dict(name=name,dev=dev,dtype=str(dt),attn=attn,gen=gk,loops=nl,words=nw))
    except Exception as e:
        print(f'\n=== {name}: FAILED {e!r}'[:400],flush=True); results.append(dict(name=name,error=repr(e)[:300]))
json.dump(results,open('diag_gen_results_'+re.sub(r'[^A-Za-z0-9_.-]+','_',model_id)+'.json','w'),ensure_ascii=False,indent=1)
if MODE in ('check','g2','big'): print('\nCHECK ONLY: compare the two blocks above.'); sys.exit(0)
if MODE=='fp32':
    ok=lambda r: 'error' not in r and r['loops']==0 and r['words']>=len(sents)-1
    pick=('mps','_fp32mps') if ok(results[0]) else ('cpu','_fp32cpu')
    flags={'gemma':{'device':pick[0],'dtype':'float32','attn_implementation':(None if pick[0]=='mps' else 'eager'),'generate':{},'tag':pick[1]}}
    json.dump(flags,open('gen_flags.json','w')); print('\nDECISION ->',flags); sys.exit(0)
default=results[0]
good=[r for r in results[:4] if 'error' not in r and r['loops']==0 and r['words']>=len(sents)//2]
if default.get('loops',1)==0: print('\nDEFAULT IS FINE: no change needed.')
elif good:
    g=good[0]; flags={'attn_implementation':g['attn'],'generate':g['gen']}
    json.dump(flags,open('gen_flags.json','w')); print('\nFIX FOUND ->',g['name'],'written to gen_flags.json')
    for f in [x for x in os.listdir('.') if x.startswith('results_') and 'gemma' in x.lower() and x.endswith('_bf16.jsonl')]:
        recs=open(f,encoding='utf8').read().splitlines()
        isA=lambda l: bool(l.strip()) and json.loads(l).get('task')=='A'
        keep=[l for l in recs if l.strip() and not isA(l)]; moved=[l for l in recs if isA(l)]
        if moved:
            open(f.replace('.jsonl','_A_broken_generation.jsonl'),'a',encoding='utf8').write('\n'.join(moved)+'\n')
            open(f,'w',encoding='utf8').write('\n'.join(keep)+'\n'); print(f'moved {len(moved)} task-A records out of {f}')
else:
    cpu=results[-1]
    print('\nNO MPS CONFIG FIXES IT. CPU reference loops:',cpu.get('loops'),'-> if CPU also loops, the degeneration is the model itself under greedy decoding.')
