from setupsim import *
Path("data").mkdir(exist_ok=True)
import csv,itertools
from scipy.spatial import cKDTree
X=np.array([[-1,-1],[1,-1],[-1,1],[1,1]])
def disks(s=65,r=27.5,h=20,angle=0):
 a=np.radians(angle);return np.c_[X@srot(a)*s/2,np.full(4,h)]
def srot(a):return np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
def clearance(P,s=65,r=27.5,h=20,angle=0):
 out=[]
 for x,y,z in disks(s,r,h,angle):
  rad=np.hypot(P[:,0]-x,P[:,1]-y)-r;v=abs(P[:,2]-z)-1
  out.append(np.min(np.hypot(rad.clip(0),v.clip(0))+np.minimum(0,np.maximum(rad,v))))
 return out
if __name__=='__main__':
 with open('data/clearance.csv','w') as f:
  w=csv.writer(f);w.writerow(['shell','pitch_mm','diam_mm','height_mm','angle_deg','SW','SE','NW','NE','min_mm','adjacent_gap_mm'])
  for k in ['PLA','PETG']:
   m=shell(k);a=tm.util.concatenate(m)
   # fixed dense points close to rotor elevation, add vertices + mid-edges
   np.random.seed(10);P=np.vstack([a.vertices,a.vertices[a.edges_unique].mean(1),a.sample(120000,seed=10)])
   np.save('surface'+k,P);print(k,a.center_mass,a.volume)
   P=P[(P[:,2]>-4)&(P[:,2]<49)]
   for s,d,h,ang in itertools.product([55,65,75],[45,55,65],[12,20,28],[0,22.5]):
    vals=clearance(P,s,d/2,h,ang);w.writerow([k,s,d,h,ang,*vals,min(vals),s-d])
    if (s,d,h,ang)==(65,55,20,0):print(vals)
