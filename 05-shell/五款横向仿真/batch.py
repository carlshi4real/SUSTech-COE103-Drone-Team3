from setupsim import models
import subprocess,concurrent.futures as cf
from pathlib import Path
def go(a):
 k,h,name,x,y,T,f=a
 pre=f'data/{k}{h}_{name}'
 if Path(pre+'.raw').exists():return
 r=subprocess.run(['./flow',k,pre,str(h),str(round(4800/h)),str(x),str(y),str(T),str(f)])
 print(pre,r.returncode,flush=True)
jobs=[]
for h in [4,5]:
 for name,x,y,f in [('hover',0,0,1),('side',2,0,1),('diag',2.828,2.828,1),('weak',0,0,.75),('weight',0,0,1)]:
  if h!=4 and name!='hover':continue
  for k in models+['N']:
   if k=='PETG' and name!='weight':continue
   if name=='weight' and k=='N':continue
   from setupsim import grams
   T=(60+(grams(k) if name=='weight' else 0))*.00981
   jobs.append((k,h,name,x,y,T,f))
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(go,jobs))
