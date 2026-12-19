from summary import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm
from matplotlib.collections import LineCollection
from pathlib import Path
fp=Path('/System/Library/Fonts/STHeiti Medium.ttc')
if fp.exists():fm.fontManager.addfont(str(fp));plt.rcParams['font.family']=[fm.FontProperties(fname=str(fp)).get_name(),'DejaVu Sans']
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':'#456','text.color':'#173b50','xtick.color':'#456','ytick.color':'#456','axes.unicode_minus':False})
colors=['#596783','#007e77']
def save(n):
 plt.savefig(n+'.png',dpi=145,bbox_inches='tight',pad_inches=.12);plt.close()
def byangle(k,metric):
 return np.array([float(next(r for r in imp(k) if r['direction']==('lower45' if (a,e)==(0,45) else f'a{a}e{e}'))[metric]) for e in (30,45,60) for a in range(0,90,15)]).reshape(3,6)
fig,ax=plt.subplots(2,2,figsize=(11,6),layout='constrained')
for j,(k,ver) in enumerate(zip('DV',['V5','V6'])):
 for i,(metric,m,cmap,lo,hi) in enumerate([('rotor_gap_sample_mm','桨盘最小净距','GnBu',0,6),('max_mm','最大位移','Oranges',15,24)]):
  a=ax[i,j];v=byangle(k,metric)
  a.imshow(v,vmin=lo,vmax=hi,cmap=cmap,aspect='auto')
  for (y,x),u in np.ndenumerate(v):a.text(x,y,'%.2f'%u,ha='center',va='center',color='white' if (u-lo)/(hi-lo)>.63 else '#172837')
  a.set_xticks(range(6),[str(x)+'°' for x in range(0,90,15)]);a.set_yticks(range(3),['30°','45°','60°']);a.set_title(ver+'   '+m+' / mm',loc='left',pad=9)
  if j==0:a.set_ylabel('向下倾角')
  if i==1:a.set_xlabel('水平方位角')
save('angles')
fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
for k,ax,col,ver in zip('DV',axs,colors,['V5','V6']):
 st0=np.load('data/'+k+'frame.npz');q=np.load('data/'+k+'lower45.npz')
 P=st0['P'];e=st0['edges'];u=q['disp'];pr=np.array([[.98,.18,0],[-.04,.22,.975]]).T
 ax.add_collection(LineCollection((P@pr)[e],colors='#c2cdd2',linewidths=.9))
 lc=LineCollection(((P+u)@pr)[e],cmap='plasma',linewidths=1.5);lc.set_array(np.linalg.norm(u,axis=1)[e].mean(1));lc.set_clim(0,23);ax.add_collection(lc)
 ax.set(title=ver+'   %.2f mm'%np.linalg.norm(u,axis=1).max(),xlim=(-95,95),ylim=(-95,95),aspect='equal')
 axs[2].plot(q['time']*1000,q['force'],color=col,label=ver,lw=1.6)
fig.colorbar(lc,ax=axs[:2],label='位移 (mm)',shrink=.75)
axs[2].set(xlabel='时间 (ms)',ylabel='力 (N)',title='接触力',xlim=(0,68));axs[2].legend();axs[2].grid(alpha=.2)
save('impact')
for case in ['hover','side','diag','weak','weight']:
 fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
 for k,ax,ver in zip('DV',axs,['V5','V6']):
  f='data/'+k+'4_'+case+'.raw'
  if not Path(f).exists():break
  V=np.fromfile(f,dtype='f').reshape(80,80,80,3)[:,48];g=np.arange(80)*4-158;A=np.fromfile(k+'4.bin',dtype='f').reshape(80,80,80)[:,48]
  im=ax.imshow(-V[:,:,2],origin='lower',extent=(-160,160,-160,160),vmin=-2,vmax=9,cmap='turbo')
  ax.contourf(g,g,A,[.055,1.1],colors=['#162331']);s=slice(11,71,4);ax.quiver(g[s],g[s],V[s,s,0],V[s,s,2],color='white',scale=108,width=.0032)
  for x in [-32.5,32.5]:ax.plot([x-27.5,x+27.5],[20,20],color='white',lw=2)
  ax.set(title=ver,xlim=(-115,115),ylim=(-115,115),xlabel='X (mm)',ylabel='Z (mm)')
 else:
  fig.colorbar(im,ax=axs,label='下洗速度 (m/s)',shrink=.8);save(case)
