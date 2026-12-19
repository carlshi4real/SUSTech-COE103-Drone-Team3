from geometry import *
from PIL import Image,ImageDraw
with open('data/block.csv','w') as f:
 w=csv.writer(f);w.writerow('shell resolution_mm side SW SE NW NE mean_pct'.split())
 for k in models:
  a=tm.util.concatenate(shell(k))
  for scale in [5,10]:
   n=180*scale
   for sign in [1,-1]:
    im=Image.new('1',(n,n));d=ImageDraw.Draw(im)
    tris=a.triangles
    for tri in tris[((tris[:,:,2]-20)*sign).max(axis=1)>0]:
     d.polygon(((tri[:,:2]+90)*scale).flatten().tolist(),fill=1)
    grid=(np.arange(n)+.5)/scale-90
    cover=[100*np.asarray(im)[(grid[:,None]-y)**2+(grid-x)**2<=27.5**2].mean() for x,y,z in disks()]
    w.writerow([k,1/scale,'above' if sign==1 else 'below',*cover,np.mean(cover)])
