from rank import *
import json,base64
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Heiti TC','axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,1,figsize=(13,6.6),layout='constrained')
for i,v in enumerate([1.,2.]):
 arr=[]
 for k in models:
  r=filt(read(k+'_impact'),wall_N_mm=10.,velocity_m_s=v)
  arr.append(vals(r,'rotor_gap_sample_mm'))
 a=ax[i];m=a.imshow(arr,aspect='auto',vmin=0,vmax=8,cmap=mpl.colormaps['YlGnBu'].with_extremes(under='#ce3d2e'))
 for y,x in zip(*np.where(np.array(arr)<=0)):a.text(x,y,'×',ha='center',va='center',color='white')
 a.set_yticks(range(5),names)
 a.set_xticks([0,1,2,3,4,5,6,9,12,15,18,21,24,29,34,40,46,51],[r[j]['direction'].replace('lower45','a0e45') for j in [0,1,2,3,4,5,6,9,12,15,18,21,24,29,34,40,46,51]],rotation=35,ha='right')
 a.set_title(f'{v:g} m/s    ·    54 个碰撞方向    /    红色 × 表示扫桨预警',loc='left')
fig.colorbar(m,ax=ax,label='最小桨壳间隙 (mm)')
fig.savefig('gaps.png',dpi=150)
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>五款足球壳 · 选型对比</title>
<style>body{margin:auto;max-width:1050px;padding:4%;font:16px/1.65 system-ui;color:#152e42;background:#f4f7fa}section{padding:3%;background:white;border-radius:16px;margin:18px 0;overflow:auto}h1{line-height:1.3}button{font:inherit;padding:6px 12px;margin:4px;border:1px solid #9cbbc6;background:white;cursor:pointer;border-radius:10px}button:hover{background:#c3e7e9}label{display:inline-grid;margin:6px;width:145px}input{accent-color:#007d77;width:135px}b,small{color:#007d77}img{width:100%}#bars div{display:grid;grid-template-columns:110px auto 52px;align-items:center;margin:10px 0}i{height:16px;border-radius:3px;background:#7494ac}#bars div:first-child i{background:#008379}table{width:100%;border-collapse:collapse;white-space:nowrap}td{padding:7px;border-bottom:1px solid #dedede;text-align:right}td:first-child{text-align:left}tr:first-child{font-weight:bold;color:#007d77}</style>
<small>COE103　 /　 TEAM 3　 /　 05 SHELL</small><h1>五款足球壳，如何取舍？</h1>默认权重下推荐 D V6。若更关注静载变形和高速扫桨风险，可切换方案或自行拖动滑块。分数仅代表本组模型间的相对表现。
<section><h2>选择任务优先级</h2><div id="presets"></div><div id="sliders"></div><div id="bars"></div><small>权重自动按总和归一化。桨隙和视野按实值除以最佳值，其余成本项按最小值除以实值。高速项直接使用未触桨方向占比。</small></section>
<section><h2>原始指标</h2><table>"""
for r in [['型号','质量 g','桨隙 mm','预警 /54','力峰 N','静变形 mm','下视全角 °','遮挡 %']]+[[n,f'{x[0]:.2f}',f'{x[1]:.2f}',round(54*(1-x[2])),*[f'{q:.2f}' for q in x[3:7]]] for n,x in zip(names,A)]:
 html+='<tr>'+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>'
html+='''</table><p>接触刚度 10 N/mm。桨隙、力峰为 1 m/s 的方向极值，预警按 2 m/s 计。静载 1 N，镜头居中下移 20 mm，遮挡为桨盘上、下方壳体投影面积占比的平均值。</p>
<img src="data:image/png;base64,'''+base64.b64encode(Path('gaps.png').read_bytes()).decode()+'''"><p>a 为方位角，e 为下倾角，负值朝上。每列是一个方向，横轴仅标注部分列。模型假定裸机 60 g、电机中心距 65 mm、桨径 55 mm。未验证打印断裂、接头脱出、局部突起穿入及实飞性能。</p></section>'''
html+='<script>const R='+json.dumps(R.tolist())+',W='+json.dumps(W.tolist())+',N='+json.dumps(names)+''';
const $=id=>document.getElementById(id);
function draw(){let a=Array.from(document.querySelectorAll('input'),e=>{e.previousElementSibling.innerText=e.value;return +e.value}),s=a.reduce((x,y)=>x+y,0);
$('bars').innerHTML=s?R.map((r,i)=>[i,r.reduce((q,v,j)=>q+v*a[j],0)*100/s]).sort((a,b)=>b[1]-a[1]).map(([i,v])=>'<div><span>'+N[i]+'</span><i style="width:'+v+'%"></i><b>'+v.toFixed(2)+'</b></div>').join(''):'至少设置一项权重'}
function preset(i){document.querySelectorAll('input').forEach((e,j)=>e.value=W[i][j]);draw()}
$('presets').innerHTML=['综合','不计下视','下视优先','刚度优先'].map((n,i)=>'<button onclick="preset('+i+')">'+n+'</button>').join('');
$('sliders').innerHTML=['轻量化','常速桨隙','高速无预警','低接触力','静载刚度','下方视野','低遮挡'].map(n=>'<label>'+n+'<b></b><input type="range" min="0" max="100" oninput="draw()"></label>').join('');preset(0)</script></html>'''
Path('compare.html').write_text(html)
