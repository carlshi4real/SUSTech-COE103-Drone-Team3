import csv,sys
import pin,fem
k=sys.argv[1];m=pin if k in ('PLA','PETG') else fem
E=3000 if k=='PLA' else 1800
stiff=3 if m==pin else 45
with open('data/'+k+'_static.csv','w') as a,open('data/'+k+'_impact.csv','w') as b:
 m.stat=csv.writer(a);m.dyn=csv.writer(b)
 m.stat.writerow('shell refinement E_MPa joint_Nmm_rad direction nodes contacts work2_Nmm max_mm normal_MPa rotor_gap_mm'.split())
 m.dyn.writerow('shell direction wall_N_mm velocity_m_s contact_ms peak_N mean_indent_mm max_mm normal_sample_MPa rotor_gap_sample_mm separated'.split())
 for sub,j in [(1,1),(2,1),(1,.5),(1,2)]:
  m.run(k,sub,E,stiff*j,sub==1 and j==1);a.flush();b.flush()
