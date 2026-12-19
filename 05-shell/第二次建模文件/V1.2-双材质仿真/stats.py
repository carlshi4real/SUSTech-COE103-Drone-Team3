from setupsim import grams
import csv
def rows(n):return list(csv.DictReader(open('data/'+n+'.csv')))
def col(a,key):return [float(r[key]) for r in a]
def group(k,w,v):
 a=[r for r in rows('impact') if r['shell']==k and float(r['wall_N_mm'])==w and float(r['velocity_m_s'])==v]
 assert len(a)==24
 g=col(a,'rotor_gap_sample_mm')
 return [k,w,v,round(max(col(a,'max_mm')),2),round(max(col(a,'peak_N')),2),round(min(g),2),a[g.index(min(g))]['direction'],sum(x<=0 for x in g)]
if __name__=='__main__':
 for k in ['PLA','PETG']:
  print(k,grams(k))
  for w in [1,10]:
   for v in [.5,1,2]:print(group(k,w,v))
