from setupsim import *
import csv
def read(n):return list(csv.DictReader(open('data/'+n+'.csv')))
def vals(a,c):return np.array([float(r[c]) for r in a])
def filt(a,**kw):return [r for r in a if all(r[c]==str(v) for c,v in kw.items())]
names=['拼装 PLA','拼装 PETG','C V3','D V5','D V6']
A=[]
for k in models:
 b=read(k+'_impact');assert len(b)==324
 c=filt(b,wall_N_mm=10.,velocity_m_s=1.)
 s=read(k+'_static')[:56];s=[r for r in s if r['direction'] not in ('squeeze','gravity')]
 assert len(s)==len(c)==54
 def gaps(v,w=10.):return vals(filt(b,wall_N_mm=w,velocity_m_s=v),'rotor_gap_sample_mm')
 g=gaps(1.);f=vals(c,'peak_N');d=vals(c,'max_mm')
 cone=filt(read('optics'),shell=k,lens_z=-20.7)
 area=vals(filt(read('block'),shell=k,resolution_mm=.1),'mean_pct')
 A.append([grams(k),g.min(),(gaps(2.)>0).mean(),f.max(),vals(s,'max_mm').max(),float(cone[0]['cone_deg']),area.mean(),d.max(),min(vals(cone,'cone_deg')),sum(gaps(2.,1.)<=0),gaps(1.,1.).min(),gaps(.5).min(),f.mean(),vals(s,'max_mm').mean(),vals(filt(s,direction='lower45'),'max_mm')[0],g[[r['direction'] for r in c].index('lower45')]])
 print(k,c[g.argmin()]['direction'],np.round(A[-1],3))
A=np.array(A);R=A[:,:7].copy()
for j in [0,3,4,6]:R[:,j]=A[:,j].min()/A[:,j]
for j in [1,5]:R[:,j]=A[:,j].clip(0)/A[:,j].max()
W=np.array([[15,20,15,10,10,20,10],[15,30,20,10,15,0,10],[10,15,10,5,5,45,10],[10,10,10,20,40,0,10]])
scores=R@W.T
print(scores.round(2))
with open('data/ranking.csv','w') as f:
 w=csv.writer(f);w.writerow('shell grams gap1 clear2_fraction peakN static_mm cone_deg blockage_pct impact_mm offset_cone soft_warn2 soft_gap1 gap05 meanN mean_static lower45_static lower45_gap balanced no_sensor optics stiff'.split())
 for k,row in zip(models,np.c_[A,scores]):w.writerow([k,*row])
