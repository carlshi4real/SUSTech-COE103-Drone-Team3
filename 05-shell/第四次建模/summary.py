import csv,numpy as np
def rows(f):
 return list(csv.DictReader(open('data/'+f+'.csv')))
def sel(f,k):
 return [r for r in rows(f) if r['shell']==k]
def slanted(r):return r['direction'].startswith('a') or r['direction']=='lower45'
def st(k):return [r for r in sel('static',k) if r['refinement']=='1' and r['E_MPa']=='1800' and r['joint_Nmm_rad']=='45']
def imp(k,w=10,s=1):return [r for r in sel('impact',k) if float(r['wall_N_mm'])==w and float(r['velocity_m_s'])==s and slanted(r)]
if __name__=='__main__':
 for k in 'DV':
  print(k)
  for w in (1,10):
   for v in (.5,1,2):
    a=imp(k,w,v);print(w,v,*[np.round(f([float(r[m]) for r in a]),2) for m,f in [('max_mm',np.mean),('max_mm',max),('rotor_gap_sample_mm',min),('peak_N',np.mean)]],sum(float(r['rotor_gap_sample_mm'])<=0 for r in a))
  print([r for r in st(k) if r['direction']=='lower45'])
  print('neg',sum(float(r['min_mm'])<0 and float(r['adjacent_gap_mm'])>0 for r in sel('clearance',k)))
  print('offaxis',min(float(r['cone_deg']) for r in sel('optics',k) if r['lens_z']=='-20.7'))
