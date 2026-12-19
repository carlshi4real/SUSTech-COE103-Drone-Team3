import shape as sh
import numpy as np,scipy.sparse as sp, scipy.linalg as la
from scipy.sparse.linalg import splu
from scipy.integrate import solve_ivp
from scipy.spatial import cKDTree
from geometry import *
def unit(x):return x/np.linalg.norm(x)
pi=np.pi
def pol(r,t,z):return np.array([r*np.cos(t),r*np.sin(t),z])
def build(k,sub,E,stiff):
 nodes=[];el=[];fixed=[];joint=[];labels=[];caps=[]
 def node(v,group):
  nodes.append(v);labels.append(group);return len(nodes)-1
 def line(i,j,w,h):
  pt=i
  for l in range(1,sub+1):
   nx=j if l==sub else node(nodes[i]+(nodes[j]-nodes[i])*l/sub,labels[i])
   el.append((pt,nx,w,h));pt=nx
 pins={}
 for e,pair in sh.edges.items():
  x=unit(pair[0][1]-pair[0][2]);pins[e]={}
  for d in [-13.35,-9.95,-5.65,0,5.65,9.95,13.35]:
   j=node(np.array(e)+d*x,2)
   if d!=-13.35:line(j-1 if sub==1 else prev,j,1.65,1.65)
   if abs(d)>13:caps.append(j)
   pins[e][d]=j;prev=j
 for i,f in enumerate(sh.faces):
  c=f.mean(0);n=sh.normals[i];g=int(i>=12)
  corners=[node(c+(v-c)*(1-4.32/(sh.L/2/np.tan(pi/len(f))))-1.275*n,g) for v in f]
  for j,(a,b) in enumerate(zip(f,np.roll(f,-1,axis=0))):
   e=tuple(((a+b)/2).round(5));x=unit(b-a);r=np.cross(n,x);prev=corners[j]
   axis=unit(sh.edges[e][0][1]-sh.edges[e][0][2])
   for d in [-9.95,5.65]:
    m=node(np.array(e)+d*x+4.32*r-1.275*n,g);line(prev,m,1.4,1.65)
    joint.append((m,pins[e][d*np.sign(axis@x)],axis));prev=m
   line(prev,corners[(j+1)%len(f)],1.4,1.65)
 arm=[e for e in sh.cross if abs(e[0])>1]
 ang=sorted(set([round(np.arctan2(y,x),7) for x,y,z in arm]+[round((i+.5)*pi/2,7) for i in [-2,-1,0,1]]+list(np.arange(-12,12)*pi/12)))
 ang=[a for i,a in enumerate(ang) if i==0 or a-ang[i-1]>.001]
 ring=[node(pol(30.5,a,-.7),3) for a in ang]
 for a,b in zip(ring,ring[1:]+ring[:1]):line(a,b,3,2.6)
 def near(x):return min(ring,key=lambda j:np.linalg.norm(nodes[j]-30.5*x))
 for e in arm:
  x=unit(np.array(e));prev=near(x)
  for r in [43,56,69,np.linalg.norm(e)]:
   m=node(x*r+[0,0,-.7],3);line(prev,m,2.9,2.6);prev=m
  joint.append((prev,pins[e][0],unit(sh.edges[e][0][1]-sh.edges[e][0][2])))
 for x,y in X:
  v=np.array([x*15.255,y*15.255,0]);j=node(v+[0,0,-.7],3);fixed.append(j);line(j,near(unit(v)),4.6,2.6)
 P=np.array(nodes);n=len(P);A=[];B=[];K=[];stress=[];mass=np.zeros(n)
 def add(a,b,m):
  ix=(np.array([a,b])[:,None]*6+np.arange(6)).ravel()
  A.extend(np.repeat(ix,12));B.extend(np.tile(ix,12));K.extend(m.ravel());return ix
 for a,b,w,h in el:
  l=np.linalg.norm(P[b]-P[a]);x=unit(P[b]-P[a]);y=unit(np.cross([0,0,1] if abs(x[2])<.98 else [1,0,0],x));z=np.cross(x,y)
  if labels[a]<2:
   z=unit(P[b]+P[a]);y=unit(np.cross(z,x));z=np.cross(x,y)
  Q=np.kron(np.eye(4),np.array([x,y,z]));m=np.zeros((12,12));area=w*h
  mass[[a,b]]+=area*l/2
  for i,s in [(0,E*area/l),(3,E/2.76*.14*min(w,h)**3*max(w,h)/l)]:m[np.ix_([i,i+6],[i,i+6])]=s*np.array([[1,-1],[-1,1]])
  for i,I,e in [(1,h*w**3/12,l),(2,w*h**3/12,-l)]:
   ix=[i,6-i,i+6,12-i]
   m[np.ix_(ix,ix)]=E*I/l**3*np.array([[12,6*e,-12,6*e],[6*e,4*l*l,-6*e,2*l*l],[-12,-6*e,12,-6*e],[6*e,2*l*l,-6*e,4*l*l]])
  ix=add(a,b,Q.T@m@Q)
  stress.append((ix,(m@Q)[[0,4,5,6,10,11]]/np.array([area,w*h*h/6,h*w*w/6]*2)[:,None]))
 for a,b,axis in joint:
  x,y,z=P[b]-P[a];cross=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
  T=np.c_[np.eye(6),-np.eye(6)];T[:3,3:6]=-cross
  U=np.outer(axis,axis);D=np.eye(3)-U
  add(a,b,T.T@la.block_diag(30*D+8*U,45*D+stiff*U)@T)
 K=sp.coo_matrix((K,(A,B)),shape=(6*n,6*n)).tocsc()
 free=np.setdiff1d(np.arange(6*n),(np.array(fixed)[:,None]*6+np.arange(6)).ravel())
 lu=splu(K[free][:,free])
 for group,vol in enumerate([10083.819,20524.952,7089.859,5582.534]):
  mask=np.array(labels)==group;mass[mask]*=vol*(1.24 if k=='PLA' else 1.27)*1e-9/mass[mask].sum()
 mass[caps]+=17.065565*1.2e-9
 assert abs(mass.sum()*1e6-grams(k))<.001
 return P,free,lu,mass,np.array([e[:2] for e in el]),np.array([s[0] for s in stress]),np.array([s[1] for s in stress])
def run(k,sub,E,stiff,full):
 P,free,lu,mass,edges,ix,S=build(k,sub,E,stiff)
 def solve(f):
  q=np.zeros_like(f);q[free]=lu.solve(f[free]);return q
 def xyz(q):return q.reshape(-1,6)[:,:3]
 def stress(q):return np.abs(np.einsum('ijk,ik->ij',S,q[ix])).reshape(-1,2,3).sum(2).max()
 A=np.load('surface'+k+'.npy');A=A[(A[:,2]>-35)&(A[:,2]<75)]
 dist,index=cKDTree(P).query(A)
 def gap(q):
  V=q.reshape(-1,6)[index];v=A+V[:,:3]+np.cross(V[:,3:],A-P[index])
  return min(clearance(v))
 cases={'X':[1,0,0],'Y':[0,1,0],'top':[0,0,1],'bottom':[0,0,-1],'upper45':[1,0,1],'lower45':[1,0,-1],'XY':[1,1,0],'squeeze':[1,0,0],'gravity':[0,0,1]}
 for az in [0,15,30,45,60,75]:
  for elv in [30,45,60]:
   if az==0 and elv==45:continue
   ang=np.radians(az);cases[f"a{az}e{elv}"]=[np.cos(ang),np.sin(ang),-np.tan(np.radians(elv))]
 if full:np.savez('data/'+k+'frame.npz',P=P,edges=edges)
 for name,direction in cases.items():
  if not full and name not in ['X','top','upper45','lower45','bottom']:continue
  d=unit(np.array(direction));f=np.zeros((len(P),6))
  proj=P@d
  sel=proj>=proj.max()-1.8
  f[sel,:3]=-d/sel.sum()
  if name=='squeeze':
   sel2=proj<=proj.min()+1.8;f[sel2,:3]=d/sel2.sum()
  if name=='gravity':f[:,:3]=-9810*mass[:,None]*d
  f=f.ravel();v=solve(f);u=xyz(v)
  stat.writerow([k,sub,E,stiff,name,len(P),sel.sum(),v@f,np.linalg.norm(u,axis=1).max(),stress(v),gap(v)])
  if not full:continue
  if name=='X':np.save('data/'+k+'side.npy',u)
  if name in ('gravity','squeeze'):continue
  # body rigid translation and fixed-interface Krylov vectors
  M=np.repeat(mass,6);M.reshape(-1,6)[:,3:]=0
  base=np.tile(np.r_[-d,0.,0.,0.],len(P));V=[];KV=[]
  for seed in [f,M*base]:
   w=seed.copy()
   for _ in range(4):
    z=solve(w)
    for e,g in zip(V,KV):
     coef=z@g;z-=coef*e;w-=coef*g
    scale=np.sqrt(z@w);V.append(z/scale);KV.append(w/scale);w=M*V[-1]
  T=np.array([base]+V);G=(T*M)@T.T;G[0,0]+=.000060
  H=np.eye(len(T));H[0,0]=0
  ev,Q=la.eigh(H,G);omega=np.sqrt(ev.clip(0));omega[0]=0
  modes=Q.T@T;F=modes@f
  # linear contact stage, stop when wall unloads
  m=len(T);Z=np.zeros((m,m))
  for wall in [1.,10.]:
   init=np.r_[np.zeros(m),Q.T@G[:,0]*1000]
   A0=np.block([[Z,np.eye(m)],[-np.diag(omega**2),-np.diag(.08*omega)]])
   J=A0.copy();J[m:,:m]-=wall*np.outer(F,F)
   def jac(t,y):return J if y[:m]@F>0 else A0
   ans=solve_ivp(lambda t,y:jac(t,y)@y,(0,.100),init,method='Radau',jac=jac,rtol=2e-5,atol=1e-8,dense_output=True,max_step=.0004)
   assert ans.success
   time=np.linspace(0,.1,1001);h=ans.sol(time)[:m].T
   force=wall*(h@F).clip(0);amp=h@(Q[0]-F);i=np.argmax(force);j=np.argmax(amp)
   def relative(i):return h[i]@modes-(h[i]@Q[0])*base
   state=np.unique(np.r_[np.arange(0,1001,10),i,j])
   disp=np.array([np.linalg.norm(xyz(relative(v)),axis=1).max() for v in state])
   sigma=max(stress(relative(v)) for v in state)
   sel=state[np.argmax(disp)]
   if wall==10:np.savez('data/'+k+name+'.npz',time=time,force=force,deflection=amp,disp=xyz(relative(sel)))
   # scan full 100 ms at 1 ms with a coarser secondary surface sample
   subset=np.arange(0,len(A),50)
   ii=index[subset]
   P0=A[subset]
   local=P0-P[ii]
   mv=(modes-Q[0,:,None]*base).reshape(m,-1,6)[:,ii]
   dis=mv[:,:,:3]+np.cross(mv[:,:,3:],local)
   coarse=(h[::10]@dis.reshape(m,-1)).reshape(101,-1,3).astype('f')
   for speed in [.5,1.,2.]:
    gaps=[gap(relative(v)*speed) for v in set([sel,i,j])]
    V=P0.astype('f')+coarse*speed
    rr=np.sqrt(((np.abs(V[:,:,:2])-32.5)**2).sum(axis=2))-27.5
    hh=np.abs(V[:,:,2]-20)-1
    dd=np.sqrt(np.maximum(rr,0)**2+np.maximum(hh,0)**2)+np.minimum(np.maximum(rr,hh),0)
    it=np.argmin(dd.min(axis=1))
    gaps.append(gap(relative(it*10)*speed))
    dyn.writerow([k,name,wall,speed,(force>.001).sum()*.1,force[i]*speed,amp[j]*speed,disp.max()*speed,sigma*speed,min(gaps),int(force[-1]==0)])
if __name__=='__main__':
 with open('data/static.csv','w') as a,open('data/impact.csv','w') as b:
  stat=csv.writer(a);dyn=csv.writer(b)
  stat.writerow('shell refinement E_MPa joint_Nmm_rad direction nodes contacts work2_Nmm max_mm normal_MPa rotor_gap_mm'.split())
  dyn.writerow('shell direction wall_N_mm velocity_m_s contact_ms peak_N mean_indent_mm max_mm normal_sample_MPa rotor_gap_sample_mm separated'.split())
  for k,E in [("PLA",3000),("PETG",1800)]:
   for sub,stiff in [(1,3),(1,.3),(1,30),(2,3)]:
    print(k,sub,E,stiff,flush=True);run(k,sub,E,stiff,sub==1 and stiff==3);a.flush();b.flush()
