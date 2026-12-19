import trimesh as tm,numpy as np,os
from pathlib import Path
def shell(k):
 s=tm.load(k+'.glb');return [q.apply_scale(1000) for q in s.dump()]
def cloud(k):
 # sample uniform extruded material by area-weighted random top triangles
 rng=np.random.default_rng(2026);allpts=[]
 for q in shell(k):
  n=np.linalg.eigh(np.cov(q.vertices.T))[1][:,0];n=q.face_normals[np.argmax(abs(q.face_normals@n))];v=q.vertices@n;h=np.ptp(v)
  if h>4:
   n=q.face_normals[np.argmax(q.area_faces)];print('unexpected',h);raise ValueError
  if h>3:
   n=np.array([0.,0.,1.])
  tri=q.triangles[q.face_normals@n>.99999]
  if h>3:h=tri[:,:,2].mean(1)-q.bounds[0,2]
  ar=tm.triangles.area(tri)*h;assert abs(ar.sum()/q.volume-1)<.001
  N=round(q.volume*20);ind=rng.choice(len(tri),N,p=ar/ar.sum());a,b,c=tri[ind].transpose(1,0,2)
  if np.ndim(h):h=h[ind,None]
  u=rng.random((N,1))**.5;w=rng.random((N,1))
  allpts.append(a+u*(b-a)+u*w*(c-b)-rng.random((N,1))*h*n)
 return np.vstack(allpts)
def body(x,y,z):
 # PCB, central stack, battery, diagonal arms, hubs and shafts
 a,b=abs(x),abs(y)
 return (((a<=20)&(b<=20)&(z>=.6)&(z<=8.6))|((a<18)&(b<11)&(z>=-15)&(z<=-2))|((abs(a-b)<4)&(a+b<=66)&(z>=2)&(z<=6))|(((a-32.5)**2+(b-32.5)**2<=5**2)&(z>=-3)&(z<=16))|(((a-32.5)**2+(b-32.5)**2<=2**2)&(z>=16)&(z<=20)))
if __name__=='__main__':
 for k in 'DV':
  P=cloud(k);np.save(k+'.npy',P);print(k,len(P)/20,flush=True)
 for h in [4,3,5]:
  n=round(320/h);n+=n%2
  a=(np.arange(n)-n/2+.5)*h;x,y,z=a[None,None,:],a[None,:,None],a[:,None,None]
  B=np.zeros((n,n,n),np.float32)
  for i in [-.333,0,.333]:
   for j in [-.333,0,.333]:
    for l in [-.333,0,.333]:B+=body(x+i*h,y+j*h,z+l*h)/27
  for k in 'DV':
   A=B.copy()
   if k!='N':
    idx=np.floor(np.load(k+'.npy')/h+n/2).astype(int)
    A+=np.bincount(np.ravel_multi_index(idx[:,::-1].T,A.shape),minlength=A.size).reshape(A.shape)/(20*h**3)
   np.minimum(A,1).tofile(k+str(h)+'.bin')
