from summary import *
from pathlib import Path
import base64
def img(n):return '<img alt="'+n+'" src="data:image/png;base64,'+base64.b64encode(Path(n+'.png').read_bytes()).decode()+'">'
def table(a):return '<table>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in a)+'</table>'
t=[['接触刚度 N/mm','速度 m/s','最大位移 mm','最小桨隙 mm','间隙≤0方向数 /18']]
for w in (1,10):
 for v in (.5,1,2):
  a=[imp(k,w,v) for k in 'DV']
  t.append([w,v]+[' → '.join(str(round(fn([float(r[m]) for r in b]),2)) for b in a) for m,fn in [('max_mm',max),('rotor_gap_sample_mm',min),('rotor_gap_sample_mm',lambda x:sum(q<=0 for q in x))]])
u=[['工况','网格 mm','V5 m/s','V6 m/s','变化']]
p=''
for n,title in zip(['hover','side','diag','weak','weight'],['无风等推力','横风 2 m/s','斜风 4 m/s','右上桨推力减 25%','按各自总重配平']):
 for h in ([3,4,5] if n=='hover' else [4]):
  x,y=[float(r['mean_m_s']) for r in rows('air') if r['case']==n and int(r['grid_mm'])==h]
  u.append([title,h,round(x,3),round(y,3),f'{100*(y/x-1):+.2f}%'])
 p+='<details><summary>'+title+' · 查看流场</summary>'+img(n)+'</details>'
Path('D6.html').write_text('''<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>D V6 斜下防护对比</title><style>body{max-width:980px;margin:auto;padding:4%;font:17px/1.75 system-ui;color:#162e43}h2,summary{color:#007269}summary{cursor:pointer}img,table{width:100%;margin:12px 0}table{border-collapse:collapse;font-size:clamp(11px,2vw,16px)}td{padding:6px;border-bottom:1px solid #ccc}tr:first-child{background:#14364a;color:white}article{padding:18px;background:#edf6f5}h2{margin-top:42px}</style>
<small>无人机足球壳　/　工程估算　/　D V5 → D V6</small><h1>把防护环下移，给桨叶留出更多空间</h1>
<article>适合进入样件验证。1 m/s、10 N/mm 接触下，18 个斜下方向的最小动态桨隙从 1.08 提高到 2.62 mm。更硬的支撑会增加部分方向的接触峰值力。2 m/s 时仍有 9 个方向出现扫桨预警。</article>
<h2>01　结构与视野</h2>下护环相对外环中面由 −37.84 下移到 −50.46 mm。下肋宽由 2.35 增至 2.65 mm，上肋减到 2.05 mm。外环及辐条厚度从 2.6 增至 3.6 mm，辐条宽从 2.1 减至 1.75 mm。保留 30.51 mm 正方形孔距、孔径 3.6 mm 和原安装面。外形约 170 × 170 × 150.82 mm。17 件一体卡扣拼装，无额外连接件。
'''+img('D6/guide')+table([['指标','V5','V6'],['PETG 实体估重，密度 1.27 g/cm³','45.23 g','43.98 g'],['中心净开口','78.07 mm','78.07 mm'],['镜头下移 10 mm，无遮挡全角','69.2°','70.1°'],['下移 20 mm','79.3°','80.4°'],['下移 30 mm','92.0°','93.3°'],['下移 20 mm，四向偏心 5 mm 最差','72.2°','73.3°'],['静止桨壳最小间隙','7.59 mm','8.04 mm']])+'''
<p>镜头位置以原安装基准计，按竖直向下点光心对壳体三角面求无遮挡圆锥。实际镜头位置和对角视场角未知，以上仅反映壳体遮挡。若居中下移 20 mm 且需要 90°，新版仍会入镜。</p>
<p>估计裸机含电池 60 g，四电机中心位于 (±32.5, ±32.5) mm，桨径 55 mm，桨面高 20 mm，扫掠厚度 ±1 mm。机身按 40×40×8 mm 主板、36×22×13 mm 电池、四臂及直径 10 mm 电机估算。排除相邻桨间距非正的组合后，两版各有 7/36 组尺寸出现壳体干涉。此比例不代表实机概率。</p>
<h2>02　静载与碰撞</h2>两版均重新计算，采用相同的矩形梁局部轴向，旧版数字与此前略有差别。向下倾角从水平算起。典型 45°、方位 0° 的结果如下。
'''+table([['指标','V5','V6'],['1 N 静载最大位移 mm','4.37','3.62'],['静载梁正应力 MPa','4.11','3.32'],['1 m/s，10 N/mm 最大位移 mm','21.95','20.77'],['峰值接触力 N','7.86','9.19'],['最小桨隙 mm','3.08','3.58']])+img('impact')+'''
<p>倾角 30°、45°、60° 各扫方位 0° 至 75°，步长 15°。下表分别取 18 个方向中的极值，箭头表示 V5 到 V6。负间隙仅作碰桨预警。30° 方位 0° 在较硬接触 1 m/s 时位移由 16.99 增至 19.43 mm，不宜仅凭最大值认定全方向变硬。</p>'''+table(t)+img('angles')+'''
<p>三维线弹性梁网，弹性模量 1800 MPa，泊松比 0.38，卡扣平动和转动刚度取 15 N/mm、45 N·mm/rad。静载固定四孔，外侧 1.8 mm 范围分载。碰撞采用机体集中质量、法向整体平动、八向量降阶及单边接触弹簧，阻尼比 4%，时窗 100 ms。三档速度按线性齐次关系换算。桨隙用近邻节点位移映射到外壳采样点估计。另作网格、截面方向、材料和接头敏感性检查。</p>
<p>未模拟姿态翻滚、真实桨叶弹性、卡扣脱落、层间开裂及塑性。大位移下线性预测误差可能很大。接触力不等于传感器或机体承受的力。</p>
<h2>03　四旋翼气流</h2>三维 D3Q19 格子玻尔兹曼计算，含机身及四个独立体力盘，未解析旋转叶片。基准总推力 0.589 N，仅配平组按含壳重量设置。约 320 mm 计算域，约 37 ms，统计末段四盘平均轴向流速。
'''+table(u)+'''<p>等推力无风下，改变网格造成的绝对流速差远大于两个版本的差异。尚不能判定气动性能改善或续航变化。配平组输入推力不同。</p>'''+p+'''
<h2>04　实物验证顺序</h2>先称重并核对四孔与各卡扣。断电状态用桨盘模板检查四桨全周，按实际镜头视野拍摄标定板。再用假机配重，在 30° 与 45° 位置做静压和低速碰撞，记录最小间隙、松扣和残余变形。实测前不将本报告作为飞行许可或耐撞等级。</html>''')
