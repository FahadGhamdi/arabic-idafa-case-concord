#!/usr/bin/env python3
"""Local-interference probe for LLMs (no dependencies; talks to any OpenAI-compatible server).
  Ollama:    ollama pull hf.co/mradermacher/Gemma-4-E4B-Arabic-It-i1-GGUF:Q4_K_M
             python3 run_llm_eval.py --model hf.co/mradermacher/Gemma-4-E4B-Arabic-It-i1-GGUF:Q4_K_M
  LM Studio: python3 run_llm_eval.py --base http://localhost:1234/v1 --model <model-id>
Two tasks per sentence: (A) diacritize the whole sentence, (B) choose the correct vowelled form of the adjective.
Output: results_<model>.jsonl (resumable). Scoring is done later from this file; nothing here needs human judgement."""
import argparse, csv, itertools, json, os, re, sys, time, urllib.request
ap=argparse.ArgumentParser(); ap.add_argument('--base',default='http://localhost:11434/v1'); ap.add_argument('--model',required=True)
ap.add_argument('--stim',default='llm_stimuli.tsv'); ap.add_argument('--limit',type=int,default=0); ap.add_argument('--tasks',default='A,B'); ap.add_argument('--key',default='none')
a=ap.parse_args()
out='results_'+re.sub(r'[^A-Za-z0-9_.-]+','_',a.model)+'.jsonl'
done=set()
if os.path.exists(out):
    for l in open(out,encoding='utf8'):
        try: j=json.loads(l); done.add((j['id'],j['task']))
        except Exception: pass
def chat(msgs,max_tokens):
    body=json.dumps({'model':a.model,'messages':msgs,'temperature':0,'max_tokens':max_tokens,'stream':False}).encode()
    rq=urllib.request.Request(a.base.rstrip('/')+'/chat/completions',data=body,headers={'Content-Type':'application/json','Authorization':'Bearer '+a.key})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(rq,timeout=300) as r: return json.loads(r.read())['choices'][0]['message'].get('content') or ''
        except Exception as e:
            err=str(e); time.sleep(2)
    return 'ERROR: '+err
SYS_A='أنت مدقق لغوي. شكّل الجملة التي يرسلها المستخدم تشكيلًا كاملًا يشمل حركات أواخر الكلمات. أعد الجملة المشكولة فقط في سطر واحد، دون أي شرح ودون تغيير الكلمات أو ترتيبها.'
SYS_B='أنت مدقق لغوي. سيعطيك المستخدم جملة غير مشكولة وكلمة منها وثلاثة ضبوط محتملة لآخر هذه الكلمة. أجب برقم الضبط الصحيح إعرابيًا فقط (1 أو 2 أو 3) دون أي شرح.'
ENDS=[('u','ُ'),('a','َ'),('i','ِ')]
rows=list(csv.DictReader(open(a.stim,encoding='utf8'),delimiter='\t'))
if a.limit: rows=rows[:a.limit]
f=open(out,'a',encoding='utf8'); t0=time.time(); n=0
for r in rows:
    for task in a.tasks.split(','):
        if (r['id'],task) in done: continue
        if task=='A':
            resp=chat([{'role':'system','content':SYS_A},{'role':'user','content':r['sent']}],200); extra={}
        else:
            order=list(PERMS[int(r['id'])%6])   # option order balanced across the six permutations
            opts='\n'.join(f'{k+1}) {r["adj_word"]}{d}' for k,(v,d) in enumerate(order))
            resp=chat([{'role':'system','content':SYS_B},{'role':'user','content':f'الجملة: {r["sent"]}\nالكلمة: {r["adj_word"]}\nالخيارات:\n{opts}'}],16); extra={'order':[v for v,d in order]}
        f.write(json.dumps({'id':r['id'],'task':task,'model':a.model,'response':resp,**extra},ensure_ascii=False)+'\n'); f.flush(); n+=1
        if n%25==0: print(f'{n} calls, {time.time()-t0:.0f}s',flush=True)
print('finished ->',out)
