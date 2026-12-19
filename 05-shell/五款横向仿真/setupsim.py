import trimesh as tm,numpy as np,os
from pathlib import Path
models=['PLA','PETG','C','D','V']
def shell(k):
 return [q.apply_scale(1000) for q in tm.load("Assembly.glb" if k in models[:2] else k+".glb").dump()]
def grams(k):
 if k in "CDV":return dict(C=36.35949,D=35.61696,V=34.628435)[k]*1.27
 return 43.281163*({'PLA':1.24,'PETG':1.27}[k])+3.071802*1.2
def cloud(k):
 np.random.seed(2026)
 return np.vstack([m.sample(round(m.volume*20),seed=2026+i) for i,m in enumerate(shell(k))])
def body(x,y,z):
 # PCB, central stack, battery, diagonal arms, hubs and shafts
 a,b=abs(x),abs(y)
 return (((a<=20)&(b<=20)&(z>=.6)&(z<=8.6))|((a<18)&(b<11)&(z>=-15)&(z<=-2))|((abs(a-b)<4)&(a+b<=66)&(z>=2)&(z<=6))|(((a-32.5)**2+(b-32.5)**2<=5**2)&(z>=-3)&(z<=16))|(((a-32.5)**2+(b-32.5)**2<=2**2)&(z>=16)&(z<=20)))
if __name__=='__main__':
 for k in models:
  P=cloud(k);np.save(k+'.npy',P);print(k,len(P)/20,flush=True)
 for h in [4,5]:
  n=round(320/h);n+=n%2
  a=(np.arange(n)-n/2+.5)*h;x,y,z=a[None,None,:],a[None,:,None],a[:,None,None]
  B=np.zeros((n,n,n),np.float32)
  for i in [-.333,0,.333]:
   for j in [-.333,0,.333]:
    for l in [-.333,0,.333]:B+=body(x+i*h,y+j*h,z+l*h)/27
  for k in models+['N']:
   A=B.copy()
   if k!='N':
    idx=np.floor(np.load(k+'.npy')/h+n/2).astype(int)
    A+=np.bincount(np.ravel_multi_index(idx[:,::-1].T,A.shape),minlength=A.size).reshape(A.shape)/(20*h**3)
   np.minimum(A,1).tofile(k+str(h)+'.bin')
