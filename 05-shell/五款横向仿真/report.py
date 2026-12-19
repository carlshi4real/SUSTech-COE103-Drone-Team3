from rank import *
def table(title,lines):
 return '\n|'+title+'|\n|'+'---|'*(title.count('|')+1)+'\n'+''.join('|'+'|'.join(map(str,r))+'|\n' for r in lines)+'\n'
def num(x):return f'{x:.2f}'
text='''# 五款无人机足球壳横向仿真

**综合首选 D V6。** 它最轻，中心下视全角最大，1 m/s 最小桨隙与 2 m/s 未触桨方向比例均排第二。相对 D V5，最小动态桨隙增加 1.54 mm，2 m/s 预警由 21 降到 10 个方向，减重 1.26 g。若主要考察刚度及高速扫桨，优先试装拼装 PLA。若只关心 1 m/s 下桨叶余量，C V3 最好。

[下载交互选型页后用浏览器打开](compare.html) · [指标与评分 CSV](data/ranking.csv) · [全工况气流数据](data/air.csv) · [视野](data/optics.csv) · [桨盘间隙](data/clearance.csv)

## 选型结果

拼装款为 V1.2 五边形、六边形框架，主件与插杆分别用 PLA 或 PETG，均含 180 个 TPU 95A 止退圈。C V3、D V5、D V6 均用 PETG。四种几何、五套材料组合。下表以各方案 54 个方向中的最小桨隙和最大静载位移为准。接触刚度取 10 N/mm，预警表示桨隙估值 ≤0。

'''
text+=table('排名|方案|综合分|壳重 g|1 m/s 桨隙 mm|2 m/s 预警 /54|1 N 静变形 mm|居中全角 °',[[j+1,names[i],num(scores[i,0]),num(A[i,0]),num(A[i,1]),round(54*(1-A[i,2])),num(A[i,4]),num(A[i,5])] for j,i in enumerate(np.argsort(-scores[:,0]))])
text+='''### 权重对选择的影响

权重是项目取舍假设，依据轻量化、下方传感器视野和碰撞防护的需求设置。下表每行合计 100。常速指 1 m/s，高速指 2 m/s。高速栏按无预警方向比例计分。桨隙、视野用实值除以五款最佳值，质量、力峰、静变形和遮挡用最小值除以实值。加权相加得到组内相对分，非合格率。
'''
text+=table('偏好|轻量|常速桨隙|高速|低力峰|静刚度|下视|低遮挡|第一名|第二名',[[label,*w,*[names[j]+' '+num(scores[j,i]) for j in np.argsort(-scores[:,i])[:2]]] for i,(label,w) in enumerate(zip(['综合','不计下视','下视优先','刚度优先'],W))])
text+='''不计下视时 D V6 与 C V3 仅差约 0.34 分，视作接近。若只移除默认视野一项、其余权重按比例放大，排名也可在交互页中重新计算。D V5 和 C V3 的综合分差小于模型不确定性，不建议据此淘汰其中一款。

## 碰撞和力学

![五款 54 向碰撞](gaps.png)

每一列为同一方向。a 为方位角，e 为相对水平的下倾角，负值表示斜上。正下与正上分别是 bottom 与 top。以 24 个原始方向为基础，增加全周水平、斜上及斜下方向。方向分布偏重斜下方，因此预警数不能解释为碰撞概率。

'''
text+=table('方案|0.5 m/s 桨隙 mm|1 m/s 最大位移 mm|1 m/s 力峰 N|1 m/s 斜下45°桨隙 mm|软接触 2 m/s 预警 /54',[[n,*map(num,x[[11,7,3,15]]),int(x[9])] for n,x in zip(names,A)])
text+='''斜下 45° 特指方位 0°。各列独立取值，位移最大处未必最接近桨叶。D V6 的常速最小间隙出现在方位 75°、下倾 30°，建议优先做该方向和底部开口边沿的实物测试。开口偏大时，应另外检查小障碍物穿入；本次模拟的是平面撞击。

## 视野和桨盘遮挡

镜头竖直向下，光心位于原安装基准下方 20 mm，偏心列取前后左右偏移 5 mm 中最差值。若实际需要 80° 全角，D V6 居中仅有约 0.37° 理论余量，偏心后五款均达不到。遮挡率按外壳在四个桨盘的轴向投影计算，上下两侧分别统计后平均，采用 0.1 mm 像素并对照 0.2 mm 结果。它只反映几何遮挡，不能换算为推力损失。
'''
text+=table('方案|居中全角 °|偏心最差 °|上侧遮挡 %|下侧遮挡 %|平均 %',[[n,num(x[5]),num(x[8]),*map(num,vals(filt(read('block'),shell=k,resolution_mm=.1),'mean_pct')),num(x[6])] for n,k,x in zip(names,models,A)])
text+='''## 四桨气流

平均向下速度，单位 m/s。基准网格 4 mm。为隔离形状影响，等推力按裸机重量施加 0.589 N，其余风况也以此为基准。配平列单独按含壳总重设定。拼装两种材料外形一致，共用固定推力流场，独立计算配平。N 是无壳对照。
'''
air=read('air')
assert len(air)==30
def wind(k,case,h=4):
 if k=='PETG' and case!='weight':k='PLA'
 if k=='N' and case=='weight':return '—'
 return num(float(filt(air,shell=k,case=case,grid_mm=h)[0]['mean_m_s']))
text+=table('方案|等推力|横风 2 m/s|斜风 4 m/s|单桨减推25%|按总重配平|5 mm 等推力',[[n,*[wind(k,c) for c in ['hover','side','diag','weak','weight']],wind(k,'hover',5)] for k,n in zip(models+['N'],names+['裸机'])])
text+='''流场采用 D3Q19 格子玻尔兹曼法，约 320 mm 域、37 ms 时窗，含中央机身、机臂、电池、电机和四个体力盘。按各零件体积加权进行统一表面采样。统计末 20% 时间四盘平均值。网格改变造成明显差异，未解析叶片旋转，流速不直接计分，也不据此推断耗电或续航。

## 模型边界与复算

- 假定裸机 60 g，桨中心坐标 (±32.5, ±32.5, 20) mm，桨径 55 mm，厚度包络 ±1 mm。另扫 54 组尺寸和转角，每款均使用同一组输入。排除相邻桨隙非正的尺寸组合。
- 四安装孔固定的三维线弹性梁网，PLA / PETG 弹性模量取 3000 / 1800 MPa，密度 1.24 / 1.27 g/cm³。TPU 取 1.20 g/cm³，止退圈折算成端部质量和轴向约束，未模拟真实摩擦。拼装铰接绕轴刚度取 3 N·mm/rad，卡扣转动刚度取 45 N·mm/rad。另检查加密网格、半刚度和双倍刚度下的静载。
- 机身集中质量作法向平动，8 向量降阶，阻尼比 4%，接触刚度 1 和 10 N/mm，时窗 100 ms。每个材料和方向的两种刚度各求解一次，三档速度按线性齐次关系换算，共 1620 个结果。桨隙由梁节点位移映射到离散表面，可能漏掉局部接触。大变形结果只作预警。未模拟断裂、松脱、机身翻滚、真实桨挠曲或飞行控制。
- 文件名 PLA / PETG 为拼装款，C / D / V 分别是 C V3、D V5、D V6。data 下的 *_impact.csv 和 *_static.csv 为逐项结果。使用 Python 3、numpy、scipy、trimesh、Pillow、matplotlib、C++17，图表默认 macOS Heiti TC。复算请在本目录运行。原始速度场和中间文件现场生成。

```sh
python3 setupsim.py
python3 geometry.py
python3 optics.py
python3 blockage.py
for k in PLA PETG C D V; do python3 run.py "$k"; done
c++ -std=c++17 -O3 -ffast-math flow.cpp -o flow
python3 batch.py
python3 flowstat.py
python3 dashboard.py
python3 report.py
```
'''
Path('README.md').write_text(text)
