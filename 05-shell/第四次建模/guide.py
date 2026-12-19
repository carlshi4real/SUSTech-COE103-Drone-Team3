from model import *
canvas=Image.new('RGB',(1800,1780),'#f3f6f8');dr=ImageDraw.Draw(canvas)
if True:
 scene=t.load('D6/assembly.glb');meshes=list(scene.geometry.values())
 def rgb(j):return meshes[j].visual.face_colors[0,:3]
 def render(ids,view,up,w,h,pad=.92,explode=False):
  d=unit(vec(view));x=unit(np.cross(up,d));y=np.cross(x,d);proj=np.array([x,y,d]).T
  allf=[]
  for i in ids:
   m=meshes[i];v=m.vertices.copy()
   if explode and i:v+=unit(v.mean(0))* (45 if i>=17 else 18) * (np.ptp(v,axis=0).max()>1 or .001)
   v=v@proj;norm=m.face_normals@proj;mask=norm[:,2]>0
   colors=np.clip((.57+.50*np.maximum(norm[mask]@unit(vec([-.4,-.7,.6])),0)+.12*norm[mask,2])[:,None]*np.array(list(rgb(i))),0,255).astype('uint8')
   allf.append((v[m.faces[mask]],colors))
  f=np.concatenate([a for a,b in allf]);c=np.concatenate([b for a,b in allf])
  mm=f.reshape(-1,3);center=(mm.max(0)+mm.min(0))/2
  f=(f-center)*min(w/np.ptp(mm[:,0]),h/np.ptp(mm[:,1]))*pad*2+[w,h,0]
  im=Image.new('RGB',(2*w,2*h),'#f3f6f8');draw=ImageDraw.Draw(im)
  for j in np.argsort(f[:,:,2].mean(1)):draw.polygon(list(map(tuple,f[j,:,:2])),fill=tuple(c[j]))
  return im.resize((w,h),Image.Resampling.LANCZOS)
def txt(x,y,s,n=34):
 dr.text((x,y),s,font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',n),fill='#193857')
txt(70,42,'D V6    /    斜下加强版     ·     上护网，下视窗',54)
txt(1260,56,'17 件   /   5 盘   /   PETG',34)
canvas.paste(render(range(17),[.32,-1,.48],Z,930,890),(0,140))
canvas.paste(render(range(17),[.12,-1,0],Z,815,810),(952,175))
txt(245,1020,'上方   /   六辐护网与双圈',37)
txt(1120,1020,'侧面   /   肋条同向倾斜 14°',37)
for n in range(5,17):meshes[n]=meshes[n].slice_plane([0,0,-1],[0,0,-1])
canvas.paste(render([3,4]+list(range(5,17)),[0,0,-1],[0,1,0],630,610),(70,1100))
txt(134,1710,'从下方看   /   隐去中盘和上环',30)
for j,t0 in enumerate(['装配顺序   ·   以 3.6 mm 厚外环中面为零','01    中盘四孔中心距 30.51 × 30.51 mm。','02    上环在 +43.7 mm，护网在 +77.6 mm。','03    下环在 −50.5 mm，视窗环在 −67.0 mm。','04    先用一条肋定位，逐环转动对齐槽口。','05    对侧补入第二条，再交替装入其余十条。','06    每条肋的五处弹片都要越过环内沿。','镜头若居中朝下，离中盘越近，视窗越容易入镜。']):
 txt(745,1140+j*76,t0,32 if j else 42)
canvas.save(p/'guide.png');canvas.resize((630,623)).save('small.png')
for z in (-10.7,-20.7,-30.7):
 lower=[m for m in sc.dump() if m.bounds[0,2]<z/1000]
 edges=np.concatenate([m.vertices[m.edges]*1000 for m in lower])
 edges=edges[edges[:,:,2].max(axis=1)<z]
 for arr in (edges[:,:,:2],edges[:,:,:2]/(z-edges[:,:,2:])):
  a=arr[:,0];v=arr[:,1]-a
  t0=np.clip(-np.sum(a*v,axis=1)/np.maximum(1e-12,np.sum(v*v,axis=1)),0,1)
  r=np.linalg.norm(a+v*t0[:,None],axis=1).min()
  print(z,r*2 if r>2 else 2*np.degrees(np.arctan(r)))

with zipfile.ZipFile('D-V6-PETG-17.zip','w',8) as f:
 for q in sorted(p.glob('0*.stl')):f.write(q,'D6_'+q.name)
with zipfile.ZipFile('D-V6-PETG-17.zip') as f:assert not f.testzip() and len(f.namelist())==5
