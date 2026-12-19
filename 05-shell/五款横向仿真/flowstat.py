import numpy as np, csv
from pathlib import Path
with open('data/air.csv','w') as f:
 w=csv.writer(f);w.writerow(['shell','grid_mm','case','SW','SE','NW','NE','mean_m_s','range_over_mean_pct','window_drift_pct','density_min','density_max','time_ms'])
 for file in sorted(Path('data').glob('*?_*.csv')):
  tag,case=file.stem.split('_',1)
  if not tag[-1].isdigit():continue
  k,h=tag[:-1],tag[-1]
  a=np.loadtxt(file,delimiter=',',skiprows=1)
  flow=a[-len(a)//5:,2:6].mean(0);s=len(a)//10
  drift=100*(a[-s:,2:6].mean()-a[-2*s:-s,2:6].mean())/flow.mean()
  w.writerow([k,h,case,*flow,flow.mean(),np.ptp(flow)/flow.mean()*100,drift,a[:,6].min(),a[:,7].max(),a[-1,1]])
  print(file.stem,round(flow.mean(),3),round(100*np.ptp(flow)/flow.mean(),1),round(drift,2))
