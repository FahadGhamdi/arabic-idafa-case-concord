#!/usr/bin/env python3
"""Job worker for case_llm_eval: runs the commands in queue.txt that are not yet in queue_done.txt, in order,
then keeps watching queue.txt for new lines. Stops after IDLE_HOURS without new work, or when a file named STOP exists.
Each job's output goes to queue.log. Keeps the Mac awake while running."""
import os, subprocess, sys, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
IDLE_HOURS=float(os.environ.get('IDLE_HOURS','12'))
if sys.platform=='darwin': subprocess.Popen(['caffeinate','-i','-w',str(os.getpid())])
def pending():
    jobs=[l.strip() for l in open('queue.txt',encoding='utf8')] if os.path.exists('queue.txt') else []
    done=set(l.split('\t',1)[1].strip() for l in open('queue_done.txt',encoding='utf8') if '\t' in l) if os.path.exists('queue_done.txt') else set()
    return [j for j in jobs if j and not j.startswith('#') and j not in done]
print(f'worker started {time.ctime()} (stops after {IDLE_HOURS}h idle or when a STOP file appears)',flush=True)
last=time.time()
while not os.path.exists('STOP'):
    todo=pending()
    if not todo:
        if time.time()-last>IDLE_HOURS*3600: break
        time.sleep(60); continue
    j=todo[0]; print(f'{time.strftime("%H:%M")} >>> {j}',flush=True)
    with open('queue.log','a',encoding='utf8') as lg:
        lg.write(f'\n===== {time.ctime()} START {j}\n'); lg.flush()
        rc=subprocess.run(j,shell=True,stdout=lg,stderr=subprocess.STDOUT,env=dict(os.environ,CASE_QUEUE_CHILD='1')).returncode
        lg.write(f'===== {time.ctime()} END rc={rc}\n')
    open('queue_done.txt','a',encoding='utf8').write(f'{rc}\t{j}\n'); print(f'{time.strftime("%H:%M")}     rc={rc}',flush=True)
    last=time.time()
print('worker stopped',time.ctime(),flush=True)
