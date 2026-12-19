import numpy as np,trimesh as t
from scipy.spatial import ConvexHull
from itertools import combinations
pi=np.pi
def unit(a):return a/np.linalg.norm(a)
def poly(n,r,off=0):
 a=np.arange(n)*2*pi/n+off;return r*np.c_[np.cos(a),np.sin(a)]
u=np.vstack(([0,0,1],np.c_[poly(5,2/np.sqrt(5)),np.full(5,1/np.sqrt(5))]))
u=np.vstack([u,-u])
V=np.array([unit(2*a+b)*85 for a in u for b in u if abs(a@b-1/np.sqrt(5))<1e-6])
normals=list(u)+[unit(u[f].sum(0)) for f in ConvexHull(u).simplices]
faces=[];edges={}
for k,n in enumerate(normals):
 v=V[np.isclose(V@n,max(V@n))];c=v.mean(0);x=unit(v[0]-c);y=np.cross(n,x);v=v[np.argsort(np.arctan2(v@y,v@x))]
 faces.append(v)
 for a,b in zip(v,np.roll(v,-1,axis=0)):
  key=tuple(((a+b)/2).round(5));edges.setdefault(key,[]).append((k,a,b))
L=np.linalg.norm(faces[0][1]-faces[0][0])
cross=sorted([i for i in edges if abs(i[2])<1e-4],key=lambda i:np.arctan2(i[1],i[0]))
if __name__=='__main__':
 print(L,V.ptp(0) if hasattr(V,"ptp") else np.ptp(V,0));print(np.round(cross,2));print(edges[cross[0]])
