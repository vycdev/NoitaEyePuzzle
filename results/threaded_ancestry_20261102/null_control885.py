from law885 import *
from decision885 import *
clock('strict_null_control_before');assert read(D/'SHIFT_WITNESS_INDEPENDENT.json')['passed']
w=read(D/'SHIFT_WITNESSES.json')['witnesses'][0];s=read(G/(w['setting']+'_SHIFT_WITNESS_SOURCE.json'));u=unalign(s,885270000);keybatch(1,885280000,'strict_null_keys');outputs=[]
for m in ['I_ARC','K_N1']:
 k=key(885280000,s['A'],m);a=packet(s,k,m,'WITNESS',0,'strict_null_control');b=packet(u,k,m,'WITNESS_UNALIGN',0,'strict_null_control')
 result=finalize([a,b],[s],dict(selected=['WITNESS'],null_pairs=[dict(source=s,null=u)]))
 assert result['label']=='FAILED_CONTROL'and result['error']=='NULL_CHANGED_REPEAT_MAP',result
 outputs.append(dict(machine=m,result=result,parent_map=maprow(s),null_map=maprow(u),parent_row=a['row'],null_row=b['row'],roundtrip=True,zero_doubles=True))
 with(G/('strict_null_'+m+'.json')).open('w')as f:f.write(canon(dict(source=s,null=u,parent=a,packet=b))+'\n')
old=read(D/'CONTROLS.json');write(D/'CONTROLS_BEFORE_STRICT_NULL.json',old);old.update(passed=False,label='FAILED_CONTROL',previous_constructor_controls_passed=True,strict_null=outputs,blocker='The accepted fixed-frame witness has no nonzero full-map-preserving cyclic or forward strip shift. Frozen source rules cannot reject it or fence extra map positions; main is forbidden by the mandatory control rule.')
write(D/'CONTROLS.json',old);write(D/'STRICT_NULL_CONTROL.json',dict(label='FAILED_CONTROL',outputs=outputs,blocker=old['blocker']))
checkpoint('strict_null_control_complete',label='FAILED_CONTROL',machines=2)
