import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as p
import numpy as np
from stats import *
p.rcParams.update({'font.family':'Heiti TC','axes.spines.top':False,'axes.spines.right':False})
ks=['PLA','PETG'];colors=['#007c75','#ce541d']
fig,ax=p.subplots(2,2,figsize=(12,7),layout='constrained')
for i,k in enumerate(ks):
 d=np.load('data/'+k+'lower45.npz');a=ax[0,0];a.plot(d['time']*1000,d['force'],label=k,color=colors[i]);a.set(xlabel='时间 (ms)',ylabel='接触力 (N)',title='斜下 45° · 1 m/s · 10 N/mm');a.legend()
 a=ax[0,1];v=[.5,1,2];a.plot(v,[group(k,10,x)[5] for x in v],'-o',color=colors[i],label=k);a.set(xlabel='碰撞速度 (m/s)',ylabel='最小桨隙 (mm)',title='24 个方向最小值 · 10 N/mm');a.axhline(0,color='grey',ls=':');a.legend()
 a=ax[1,i];frm=np.load('data/'+k+'frame.npz')
 for pos,c in [(frm['P'],'#c6cfd5'),(frm['P']+d['disp'],colors[i])]:
  lines=pos[frm['edges']][:,:,[0,2]];a.add_collection(mpl.collections.LineCollection(lines,colors=c,linewidths=.8))
 for x in [-32.5,32.5]:a.plot([x-27.5,x+27.5],[20,20],color='#203553',lw=3)
 a.set(xlim=(-100,100),ylim=(-100,100),aspect='equal',title=k+' · 斜下碰撞最大变形时刻',xlabel='X (mm)',ylabel='Z (mm)')
fig.savefig('impact.png',dpi=145)
fig,ax=p.subplots(2,2,figsize=(10,8),layout='constrained')
for i,k in enumerate(ks):
 for j,case in enumerate(['weight','side']):
  v=np.fromfile('data/'+k+'4_'+case+'.raw','f').reshape(80,80,80,3)
  a=ax[i,j];s=a.imshow(-v[:,48,:,2],origin='lower',extent=(-160,160,-160,160),cmap='RdBu_r',vmin=-6,vmax=6)
  a.set(xlim=(-112,112),ylim=(-112,112),title=k+[' · 按总重配平',' · 横风 2 m/s'][j],xlabel='X (mm)',ylabel='Z (mm)')
  for x in [-32.5,32.5]:a.plot([x-27.5,x+27.5],[20,20],'k-',lw=1.5)
fig.colorbar(s,ax=ax,label='向下速度 (m/s)');fig.savefig('air.png',dpi=140)
