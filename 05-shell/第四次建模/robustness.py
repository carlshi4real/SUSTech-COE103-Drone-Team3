import fem as f, csv
from pathlib import Path
s=Path('fem.py').read_text().split("if __name__")[0]
s=s.replace('for name,direction in cases.items():','for name,direction in cases.items():\n  if name not in ["lower45","a75e30","a0e60"]:continue').replace('if full:np.savez','if False:np.savez').replace('if wall==10:np.savez','if False:np.savez').replace('in [1.,10.]','in [10.]').replace('in [.5,1.,2.]','in [1.]')
exec(s)
class W:
 def __init__(self,name):
  self.f=open('data/'+name+'.csv','w');self.w=csv.writer(self.f);self.w.writerow(['radial_axes','sub','joint','E']+next(csv.reader(open('data/'+name.split('_')[0]+'.csv'))))
 def writerow(self,r): self.w.writerow([orient,sub,stiff,E]+r)
stat=W('static_sensitivity');dyn=W('impact_sensitivity')
for orient,sub,stiff,E in [(False,1,45,1800),(True,2,45,1800),(True,1,9,1800),(True,1,225,1800),(True,1,45,1200),(True,1,45,2400)]:
 for k in 'DV':run(k,sub,E,stiff,True)
