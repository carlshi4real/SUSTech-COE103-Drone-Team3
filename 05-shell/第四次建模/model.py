from params import *
from shape import *
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from pathlib import Path
import manifold3d as md
from functools import reduce
M=md.Manifold
def vec(x):return np.array(x,float)
Z=vec([0,0,1])
def matrix(x,y,z,p):return np.c_[x,y,z,p]
def tr(m,x,y,z,p):return m.transform(matrix(x,y,z,p))
def mesh(m):
 s=m.to_mesh();return t.Trimesh(s.vert_properties[:,:3],s.tri_verts,process=False)
def union(a):return M.batch_boolean(a,md.OpType.Add)
def slab(poly,z,h):
 v,f=t.creation.triangulate_polygon(poly,engine='earcut');s=t.creation.extrude_triangulation(v,f,h)
 return M(md.Mesh(s.vertices.astype('f'),s.faces.astype('uint32'))).translate((0,0,z))
def tube(axis,at,r,length,n=32):
 a=unit(axis);x=unit(np.cross(a,Z if abs(a[2])<.95 else [1,0,0]));y=np.cross(a,x)
 return tr(M.cylinder(length,r,r,n,True),x,y,a,at)
def octa(axis,at,r,length):
 x=unit(axis);y=unit(np.cross(Z,x));return tr(M.cylinder(length,r,r,8,True).rotate([0,0,22.5]),y,Z,x,at)
def box(size,p):return M.cube(size,True).translate(p)
from PIL import Image,ImageDraw,ImageFont
import zipfile
from shapely.geometry import box as rect
from shapely.affinity import rotate
def disk(r):return Point(0,0).buffer(r,90)
def hub(g,reach):
 sh=[g,disk(32)-disk(30)];holes=[]
 for x in [-15.255,15.255]:
  for y in [-15.255,15.255]:
   a=vec([x,y]);sh.extend([Point(a).buffer(4.7),LineString([a,unit(a)*31]).buffer(2.3)])
   holes.append(Point(a).buffer(1.8,32))
 for a in poly(8,1,pi/8):sh.append(LineString([a*31,a*reach]).buffer(1.75/2,cap_style=2))
 return unary_union(sh)-unary_union(holes)
def flat(g,h):return slab(g,-h/2,h)
from shapely.affinity import translate,scale
def rot(g,a):return rotate(g,a,origin=(0,0))
def move(g,x,y):return translate(g,xoff=x,yoff=y)
def flip(g):return scale(g,1,-1,origin=(0,0))
tilt=14
sn=np.sin(np.radians(tilt));cs=np.cos(np.radians(tilt))
N=12
def thick(h):return (h+2*sn)/cs
def hook(h):
 a=h/2+.19
 # lower cantilever, clearance underneath
 return Polygon([(2,-a),(2,-a-1.22),(-10.7,-a-1.22),(-10.7,-a-.18),(-9.1,-a+.76),(-8.24,-a+.76),(-8.24,-a)])
cfg=[(0,81.9,mid),(45,69.9,1.8),(80,24,2),(-dep,rx,1.8),(-69,46.7,1.8)]
def hoop(z,x,h):
 y=-sn*z; r=np.hypot(x,y);w=thick2=(2+h*sn)/cs/2+.2
 g=disk(r+width(z)-.32)-disk(r-.32)
 # flatten notch around the inclined rib
 pad=move(Polygon([(-8,-w-.45),(-6.4,-w-1.26),(1.6,-w-1.26),(1.6,w+1.26),(-6.4,w+1.26),(-8,w+.45)]),x,y)
 cut=rect(x,y-w,96,y+w)
 g=unary_union([g]+[rot(pad,j*30) for j in range(12)])-unary_union([rot(cut,j*30) for j in range(12)])
 if z==80:
  g=g|disk(4)
  for j in range(6):
   g=g|rot(rect(0,-1.1,30.7,1.1),j*60+0)
  g=g|(disk(15)-disk(13))
 if z==0:g=hub(g,82)
 return g
def rib():
 g=((disk(85)-disk(85-lower))&rect(0,-69,90,0))|((disk(85)-disk(85-upper))&rect(0,0,90,80))
 for z,x,t0 in cfg:
  h=thick(t0);a=h/2+.19
  outer=unary_union([rect(.22,-a-3,3,a+1.55),rect(-8.45,a,2,a+1.28),hook(h)])
  def pos(b):return move(b if z>=0 else flip(b),x,z)
  g=g.union(pos(outer))-pos(rect(-13,-a-2.47,1.95,-a-1.22))
  g=g-pos(rect(-8.21,-a,.22,a))
 return g
ms=[flat(hoop(*args),args[2]) for args in cfg]+[flat(rib(),2)]
# flat print bed. preserve centre mounting thickness at bottom face, transition on inner ring
ms[0]=ms[0]-M.cylinder(3,30.5,30.5,144).translate([0,0,2.6-mid/2])
ps=[(i,ms[i].translate([0,0,z*cs])) for i,(z,x,h) in enumerate(cfg)]
for j in range(12):ps.append((5,ms[5].rotate([90+tilt,0,j*30])))
for i,(_,a) in enumerate(ps):
 print(i,mesh(a).extents.round(2),mesh(a).body_count)
 for j,(_,b) in enumerate(ps[:i]):
  v=(a^b).volume()
  assert v<1e-6,(i,j,v)
from shapely import affinity
pressed=rib()
for z,x,t0 in cfg:
 h=thick(t0);a=h/2+.19
 arm=hook(h)&rect(-11,-5,1.94,1)
 def pos(b):return move(b if z>=0 else flip(b),x,z)
 rest=pressed-pos(arm)
 for u in np.linspace(0,.75,15):
  b=affinity.affine_transform(arm,[1,0,u/10,1,0,-1.94*u/10])
  assert (rest&pos(b)).area<1e-5
 pressed=rest|pos(b)
m=flat(pressed,2).rotate([104,0,0])
for dist in np.arange(0,60,.5):
 for j in [0,1,2,3,4,6,16]:
  v=(m.translate([dist,0,0])^ps[j][1]).volume()
  assert v<1e-6,(dist,j,v)
print('sweep ok')
def place(m,x,y):
 q=mesh(m);q.apply_translation([x-q.bounds[0,0],y-q.bounds[0,1],-q.bounds[0,2]])
 return q
def proj(q):
 return unary_union([Polygon(v[:,:2]) for v in q.triangles[q.face_normals[:,2]>.99]])
p=Path("D6");p.mkdir(exist_ok=True)
sc=t.Scene(); mask=Image.new('1',(3600,3600));draw=ImageDraw.Draw(mask)
for i,m in ps:
 q=mesh(m);q.apply_translation([0,0,mid/2-2])
 for tri in q.triangles[q.face_normals[:,2]>1e-6]:draw.polygon(list(map(tuple,tri[:,:2]*20+1800)),fill=1)
 q.visual.face_colors=([236,136,31,255] if i==0 else [23,71,113,255] if i in [1,2] else [6,147,134,255] if i in [3,4] else [67,104,182,255])
 sc.add_geometry(q)
print(sc.extents,sc.volume,np.asarray(mask).sum()/400)
for h in [-10,-20,-30]:
 v=np.vstack([m.vertices for m in sc.geometry.values()]);v=v[v[:,2]<h];r=np.linalg.norm(v[:,:2],axis=1)
 print(h,2*r.min(),2*np.degrees(np.arctan((r/(h-v[:,2])).min())))
sc.apply_scale(.001);sc.export("V.glb");sc.export(p/'assembly.glb')
for m in ms:
 g=proj(mesh(m));print(g.buffer(-.46).geom_type)
jobs=[[(0,128,128)],[(1,128,128),(2,128,128)],[(3,128,128),(4,128,128)]]+[[(5,49+31.6*j,128) for j in range(6)]]*2
tests=[flat(hoop(*cfg[0])&rect(70,-10,90,10),mid),flat(rib()&rect(69,-10,88,10),2),flat(hoop(*cfg[1])&rect(59,-18,75,-4),1.8),flat(rib()&rect(57,37,80,53),2)]
jobs.append([(len(ms)+i,68+40*i,128) for i in range(4)])
ms+=tests
for n,job in enumerate(jobs,1):
 qs=[];gs=[]
 for i,x,y in job:
  dx,dy=mesh(ms[i]).extents[:2]/2
  q=place(ms[i],x-dx,y-dy);qs.append(q);gs.append(proj(q))
 gap=min([a.distance(b) for j,a in enumerate(gs) for b in gs[:j]]+[99])
 name=f'{n:02}_x{len(job)}' if n<len(jobs) else 'TEST_ONLY'
 print(name,gap)
 assert gap>2
 f=p/(name+'.stl');t.util.concatenate(qs).export(f);q=t.load(f)
 assert q.is_volume and q.body_count==len(job) and q.bounds[0,:2].min()>7 and q.bounds[1,:2].max()<249 and q.bounds[0,2]==0
 if n==1:
  for x in [-15.255,15.255]:
   for y in [-15.255,15.255]:
    assert abs(np.linalg.norm(q.vertices[:,:2]-[128+x,128+y],axis=1).min()-1.8)<.001
