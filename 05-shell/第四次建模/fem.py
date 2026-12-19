from params import *
import numpy as np,scipy.sparse as sp, scipy.linalg as la
from scipy.sparse.linalg import splu
from scipy.integrate import solve_ivp
from scipy.spatial import cKDTree
from geometry import *
def unit(x):return x/np.linalg.norm(x)
pi=np.pi
def pol(r,t,z):return np.array([r*np.cos(t),r*np.sin(t),z])
def build(k,sub=1,E=1800,stiff=45):
 nodes=[];index={};el=[];joint=[];fixed=[]
 def node(p,tag=''):
  nm=tuple(np.round(p,5))+(tag,)
  if nm not in index:index[nm]=len(nodes);nodes.append(p)
  return index[nm]
 def beam(a,b,w,h):
  if a!=b:el.append((a,b,w,h))
 def row(r,z,extra,w,h):
  t=np.unique(np.round(np.mod(np.r_[np.arange(48*sub)*2*pi/(48*sub),extra],2*pi),9))
  ids=[node(pol(r,x,z)) for x in t]
  for a,b in zip(ids,ids[1:]+ids[:1]):beam(a,b,w,h)
  return lambda x:ids[np.argmin(abs(np.exp(1j*t)-np.exp(1j*x)))]
 holes=np.arange(4)*pi/2+pi/4;arms=np.arange(8)*pi/4+pi/8
 mh=mid if k=='V' else 2.6
 center=row(31,-.7,[],2,mh)
 for t in holes:
  a=node(pol(15.255*np.sqrt(2),t,-.7));fixed.append(a);beam(a,center(t),4.6,2.6)
 tilt=np.radians(14 if k!='C' else 0);ct=np.cos(tilt);sn=np.sin(tilt)
 cfg=([(0,81.9,2.6),(46,69,1.8),(-46,69,1.8),(80,24,1.8),(-80,24,1.8)] if k=='C' else [(0,81.9,2.6),(45,69.9,1.8),(80,24,2),(-39,73,1.8),(-69,46.7,1.8)])
 if k=="V":cfg[3]=(-dep,rx,1.8)
 ang=np.arange(12)*pi/6;R=83.5;lat=[]
 for z,x,h in cfg:
  ph=np.arcsin(z/R);alpha=np.arctan2(-z*sn,R*np.cos(ph));r=np.hypot(x,z*sn)+1
  ring=row(r,z*ct-.7,ang+alpha,(width(z) if k=='V' else 2.77),h if z else mh)
  if not z:
   for t in arms:
    a=center(t)
    for j in range(1,6*sub+1):
     b=node(pol(31+(r-31)*j/(6*sub),t,-.7)) if j!=6*sub else ring(t)
     beam(a,b,arm if k=='V' else 2.1,mh);a=b
  if k!='C' and z==80:
   small=row(14,z*ct-.7,[],2,2)
   for t in ang[::2]:
    beam(node(pol(0,t,z*ct-.7)),small(t),2.2,2);beam(small(t),ring(t),2.2,2)
  lat.append((ph,ring,alpha))
 ribstart=len(nodes)
 for t in ang:
  last=None
  for ph,ring,alpha in sorted(lat):
   def pt(q):
    return node(pol(R*np.cos(q),t,R*np.sin(q)*ct-.7)+pol(-R*np.sin(q)*sn,t+pi/2,0),'rib')
   b=pt(ph);a=ring(t+alpha);joint.append((a,b))
   if last is not None:
    v=pt(last)
    for q in np.linspace(last,ph,8*sub+1)[1:]:
     u=pt(q);beam(v,u,ribwidth((Pz:=nodes[u][2]+nodes[v][2]+1.4)/2/ct) if k=='V' else 2.35,2);v=u
   last=ph
 P=np.array(nodes);P[:,2]+=(mh-2.6)/2;n=len(P);A=[];B=[];K=[];stress=[];mass=np.zeros(n)
 def add(a,b,m):
  ix=(np.array([a,b])[:,None]*6+np.arange(6)).ravel()
  A.extend(np.repeat(ix,12));B.extend(np.tile(ix,12));K.extend(m.ravel());return ix
 for a,b,w,h in el:
  l=np.linalg.norm(P[b]-P[a]);x=unit(P[b]-P[a]);y=unit(np.cross([0,0,1] if abs(x[2])<.98 else [1,0,0],x));z=np.cross(x,y)
  if orient and a>=ribstart:
   y=unit((P[b]+P[a])/2+[0,0,.7]);z=unit(np.cross(x,y));y=unit(np.cross(z,x))
  Q=np.kron(np.eye(4),np.array([x,y,z]));m=np.zeros((12,12));area=w*h
  mass[[a,b]]+=area*l/2
  for i,s in [(0,E*area/l),(3,E/2.76*.14*min(w,h)**3*max(w,h)/l)]:m[np.ix_([i,i+6],[i,i+6])]=s*np.array([[1,-1],[-1,1]])
  for i,I,e in [(1,h*w**3/12,l),(2,w*h**3/12,-l)]:
   ix=[i,6-i,i+6,12-i]
   m[np.ix_(ix,ix)]=E*I/l**3*np.array([[12,6*e,-12,6*e],[6*e,4*l*l,-6*e,2*l*l],[-12,-6*e,12,-6*e],[6*e,2*l*l,-6*e,4*l*l]])
  ix=add(a,b,Q.T@m@Q)
  stress.append((ix,(m@Q)[[0,4,5,6,10,11]]/np.array([area,w*h*h/6,h*w*w/6]*2)[:,None]))
 for a,b in joint:
  x,y,z=P[b]-P[a];cross=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
  T=np.c_[np.eye(6),-np.eye(6)];T[:3,3:6]=-cross
  add(a,b,T.T@np.diag([15*stiff/45]*3+[stiff]*3)@T)
 K=sp.coo_matrix((K,(A,B)),shape=(6*n,6*n)).tocsc()
 free=np.setdiff1d(np.arange(6*n),(np.array(fixed)[:,None]*6+np.arange(6)).ravel())
 lu=splu(K[free][:,free])
 mass*=dict(D=35.61696,V=volume)[k]*1.27e-6/mass.sum()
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
   subset=np.arange(0,len(A),12)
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
  for k in 'DV':
   for sub,E,stiff in [(1,1800,45),(2,1800,45),(1,1200,45),(1,2400,45),(1,1800,9),(1,1800,225)]:
    print(k,sub,E,stiff,flush=True);run(k,sub,E,stiff,sub==1 and E==1800 and stiff==45);a.flush();b.flush()
