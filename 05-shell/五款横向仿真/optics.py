from setupsim import *
import csv
# minimum radial and perspective distance on projected edges, clipped at sensor height
with open('data/optics.csv','w') as out:
 w=csv.writer(out);w.writerow(['shell','x_mm','y_mm','lens_z','aperture_mm','cone_deg'])
 for k in models:
  a=tm.util.concatenate(shell(k))
  for dep in [10,20,30]:
   z=-.7-dep
   s=a.slice_plane([0,0,z-.00001],[0,0,-1]);edges=s.vertices[s.edges_unique]
   for x,y in [(0,0),(5,0),(-5,0),(0,5),(0,-5)]:
    t=edges[:,:,:2]-[x,y];vals=[]
    for arr in (t,t/(z-edges[:,:,2:])):
     a0=arr[:,0];v=arr[:,1]-a0
     k0=np.clip(-np.sum(a0*v,axis=1)/np.maximum(1e-12,np.sum(v*v,axis=1)),0,1)
     vals.append(np.linalg.norm(a0+v*k0[:,None],axis=1).min())
    w.writerow([k,x,y,z,2*vals[0],2*np.degrees(np.arctan(vals[1]))])
