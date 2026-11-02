from common881 import *
p=D/'detect881.cpp';s=p.read_text().replace('int total=0;','int total=0;int cut[9]={0};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int f=0;while(f<std::min(L[i],L[j])&&flat[O[i]+f]==flat[O[j]+f])f++;cut[j]=std::max(cut[j],f);}')
s=s.replace('int lo=std::max(0,-d)','int lo=std::max(cut[i],cut[j]-d)')
s=s.replace('return total>cap?-total:total;','if(total<=cap)std::sort(out,out+total,[](const Hit&a,const Hit&b){return std::vector<int>{a.i,a.j,a.s,a.u,a.t}<std::vector<int>{b.i,b.j,b.s,b.u,b.t};});return total>cap?-total:total;');p.write_text(s)
p=D/'rebuild881.py';s=p.read_text();a=s.index('def encode(pt,key):');b=s.index('\ndef first():',a)
s=s[:a]+'''ENC=None
def encode(pt,key):
 global ENC
 if ENC is None:
  ENC=C.CDLL(str(G/'encoder881.dylib'));ENC.encode881.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*5+[C.c_void_p]*2
 ints=lambda x:(C.c_int*len(x))(*x)
 out=(C.c_int*len(pt))();guards=C.c_int();rotate=int(key.get('irreg',key.get('kind')=='IRREG'));read=key['read'];spare=key.get('spare',next(x for x in range(83)if x not in read))
 rc=ENC.encode881(ints(pt),len(pt),ints(key['deck']),ints(read),ints(sum(key['actions'],[])),ints(key['S']),len(read),key.get('d',0),rotate,int(key.get('guard',True)),spare,out,C.byref(guards));assert rc==0,('encode',rc)
 return list(out),guards.value
''' + s[b:];p.write_text(s)
p=D/'inverse881.py';s=p.read_text();a=s.index('  if last is not None');b=s.index('  shift=',a)
s=s[:a]+'''  physical=loc[face]
  if key.get('guard',True) and last is not None and loc[last]in names:
   spare=key.get('spare',next(p for p in range(83)if p not in names))
   if physical==spare:physical=loc[last]
''' + s[b:];s=s.replace("if key.get('irreg')else 0","if key.get('irreg',key.get('kind')=='IRREG')else 0").replace('names[loc[face]]','names[physical]');p.write_text(s)
write(D/'PRECOMPARISON.json',dict(first_output=read(D/'FIRST_OUTPUT.json')['utc'],Q_output_checkpoint=read(D/'A_Q_FIRST_OUTPUT_CHECKPOINT.json')['utc'],read_before_first=['AGENTS.md','notes/K0_ARC_BRIDGE_20261102.md','results/k0_arc_bridge_20261102/THEORY.md','results/k0_arc_bridge_20261102/LAW.json (first displayed rows only)','notes/K0_LAWFUL_SUPPORT_PARITY_20261102.md','results/k0_lawful_support_parity_20261102/THEORY.md','notes/MARATHON51_20261102.md','results/k0_acceptance_reference_20261101/SPEC.md','notes/K0_ACCEPTANCE_REFERENCE_20261101.md','notes/K0_SUPPORT_CRITERION_20261101.md','notes/K0_CANONICAL_FACTORY_PYTHON_REDTEAM_20261030.md','notes/MARATHON31_DELAYED_COMMIT_20261030.md','notes/READER_SPLIT_20261102.md','notes/ALIGNED_ANCESTRY_20261102.md','results/grammar_map_20261102/{anchors_sb871,sb871,common871}.py','results/aligned_ancestry_20261102/{sites878,plan_native878,counter878,common878,sb878,codec878,metrics878}.py/cpp','results/k0_arc_bridge_20261102/{PROTOCOL,INPUT_PINS}.json and REPRODUCE.md','results/key_selected_return_20261031/boot754.py'],disclosure='Part B code/counter recipes were read during preparation; one author, not blind. No old K0 key sampler, machine740, law870 or native K0 codec opened until both first outputs saved.',repairs=[dict(kind='value',detail='Opening cuts added to detector after producer comparison; fresh draw epoch required'),dict(kind='value',detail='Virtual guard redirects read, does not mutate deck; fresh draw epoch required'),dict(kind='bookkeeping',detail='Isolated bootstrap needs task-local entry module path'),dict(kind='pre-output',detail='Pathological periodic first synthetic source interrupted in own session; replaced by iid source before FIRST_OUTPUT')]))
