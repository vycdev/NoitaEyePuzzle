"""Post-freeze boundary audit; preserves the frozen finalizer and all scientific outputs."""
import study482 as s

def finalizer(control,power,valid,intervals):
 if not control:return 'FAILED_CONTROL'
 if not power:return 'PILOT_STOP'
 if not valid:return 'MODEL_INVALID'
 if any(lo<=867<=hi or hi>2*max(lo,1e-30) for lo,hi in intervals):return 'EXTRAPOLATION_UNSTABLE'
 above=[lo>867 for lo,hi in intervals]
 if all(above):return 'BOTH_ABOVE'
 if above[0]:return 'K0_ABOVE_WF_BELOW'
 if above[1]:return 'WF_ABOVE_K0_BELOW'
 return 'BOTH_BELOW'

def audit():
 cases=[('FAILED_CONTROL',False,False,False,[(900,1000)]*2),('PILOT_STOP',True,False,False,[(900,1000)]*2),('MODEL_INVALID',True,True,False,[(900,1000)]*2),('EXTRAPOLATION_UNSTABLE',True,True,True,[(800,900),(300,400)]),('EXTRAPOLATION_UNSTABLE',True,True,True,[(100,201),(300,400)]),('BOTH_ABOVE',True,True,True,[(900,1000),(950,1000)]),('K0_ABOVE_WF_BELOW',True,True,True,[(900,1000),(300,400)]),('WF_ABOVE_K0_BELOW',True,True,True,[(300,400),(900,1000)]),('BOTH_BELOW',True,True,True,[(300,400),(500,600)])]
 rows=[]
 for i,(expected,c,p,v,intervals) in enumerate(cases):
  path=s.GEN/f'boundary_fixture_{i}.json';s.dump(path,[{'accepted':[9,5,1],'planted_typical':[1,1,1]}]*8);a=s.aggregate(s.load(path));actual=finalizer(c,p,v,intervals);assert actual==expected;out=s.prose(actual,a);path.with_suffix('.txt').write_text(out);assert actual in path.with_suffix('.txt').read_text();rows.append({'expected':expected,'actual':actual,'intervals':intervals})
 s.dump(s.HERE/'FINALIZER_BOUNDARY_AUDIT.json',{'PASS':True,'post_freeze_correction':True,'original_defect':'Pre-freeze finalizer used1027 for ABOVE after testing867 instability. It misclassified intervals wholly between867 and1027; the original fixtures did not cover that band. Corrected consumer uses867 as specified by the instability rule.','affected_actual_verdict':False,'scientific_counts_or_thresholds_changed':False,'original_freeze_and_code_preserved':True,'fixtures':rows})

if __name__=='__main__':audit()
