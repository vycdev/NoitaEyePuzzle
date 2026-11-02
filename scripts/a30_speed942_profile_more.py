"""Complete the frozen FAST_LEAF prototype and diagnose enumeration-only cost.
These diagnostics never replace the selected engine or accepted-set controls.
"""
from a30_speed942_native import *
from a30_speed942_equivalence import Old936

def build():
 base=(ROOT/'scripts/a30_speed942_baseline939.cpp').read_text();old='if(decode932(ct,r,mul,aff,word,cls,mode,plain,eq))emit(word,mul,aff,plain,eq);';assert old in base
 p=ROOT/'scripts/a30_speed942_enumprofile.cpp';p.write_text('// DIAGNOSTIC ONLY: enumeration cost; not a legal decoder.\n'+base.replace(old,'(void)eq;'))
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'enumprofile.dylib')],check=True)
 s=(ROOT/'scripts/a30_speed942_engine.cpp').read_text().replace('#define MODE942 2','#define MODE942 4')
 s=s.replace('static bool support942[83];','static bool support942[83];\nstatic const int* packet942;static int warmplain942[9][4],warmsite942[9][4],warmshift942[9];static bool warmok942[9];')
 s=s.replace('static void prepare942(const int*ct){','static void prepare942(const int*ct){\n packet942=ct;')
 anchor='static inline unsigned need942'
 a=s.index('static void start936(');b=s.index(anchor,a)
 s=s[:a]+r'''static void start936(int r,int mul,int offset){
 for(int f=0;f<83;f++)initial936[f]=iroute[r][mod83(invs[mul]*(f-offset))];
 for(int b=0;b<9;b++){int shift=0;warmok942[b]=true;
  for(int t=0;t<4;t++){int site=mod83(initial936[packet942[offs[b]+t]]-t),idx=bank[site];warmsite942[b][t]=site;
   if(idx<0){warmok942[b]=false;break;}int a=idx-shift%alpha;if(a<0)a+=alpha;warmplain942[b][t]=a;shift+=a+1;if(t>=3)shift-=warmplain942[b][t-3]+1;
  }warmshift942[b]=shift;
 }
}
'''+s[b:]
 s=s.replace('unsigned char sites[136];int shift=0,o=offs[b];bool blocked=false;\n  for(int t=0;t<lens[b];t++){',r'''unsigned char sites[136];int shift=0,o=offs[b];bool blocked=false;int begin=0;
  if(bound==63){if(!warmok942[b])return 0;for(int t=0;t<4;t++){sites[t]=warmsite942[b][t];plain[o+t]=warmplain942[b][t];}shift=warmshift942[b];begin=4;matched+=4;}
  for(int t=begin;t<lens[b];t++){''')
 p=ROOT/'scripts/a30_speed942_fastleaf.cpp';p.write_text('// Frozen FAST_LEAF prototype, not the selected production engine.\n'+s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'fastleaf.dylib')],check=True)
def measure():
 e=Engine(G/'fastleaf.dylib');old=Engine(G/'baseline939.dylib');rr=[];plans=[p for p in read(OLD939/'SHARD_PLAN.json')['shards']if p['rule']=='B3'and p['kind']=='PLANT'];plans=[plans[0],plans[3]]
 for p in plans:
  inp=read(OLD939/'generated'/p['input']);e.init(30,'B3');old.init(30,'B3');e.prepare_packet(inp);old.prepare_packet(inp);a=old.search(inp,'B3',[-1]*6,p['lo'],p['hi']);b=e.search(inp,'B3',[-1]*6,p['lo'],p['hi']);assert signature(a['hits'])==signature(b['hits']);rr.append(dict(plan=p,baseline_seconds=a['seconds'],fastleaf_seconds=b['seconds'],same_hits=True))
 write(R/'FAST_LEAF_PROTOTYPE.json',dict(rows=rr,paired_aggregate_speedup=sum(x['baseline_seconds']for x in rr)/sum(x['fastleaf_seconds']for x in rr),comment='Initial mode4 in PROTOTYPES omitted the planned first-four cache; this completes that candidate explicitly, never replacing the passing chosen combination.'))
 rows=[]
 for rule in RULES:
  root=oldroot(rule);p=next(p for p in read(root/'SHARD_PLAN.json')['shards']if p['rule']==rule);inp=read(root/'generated'/p['input']);t=time.monotonic();e=Old936(G/'baseline936.dylib')if rule in ('B2','H3')else Engine(G/'baseline939.dylib');e.init(30,rule);init=time.monotonic()-t;labels,lab=e.labels(inp['ciphertext'],30,rule);assert labels==inp['labels'];e.prepare_packet(inp)
  enum=Engine(G/'enumprofile.dylib');enum.init(30,rule);enum.prepare_packet(inp);a=enum.search(inp,rule,[-1]*6,p['lo'],p['hi']);b=e.search(inp,rule,[-1]*6,p['lo'],p['hi']);rows.append(dict(rule=rule,setup_init_seconds=init,label_enumeration_seconds=lab['seconds'],keyword_enumeration_only_seconds=a['seconds'],enumeration_plus_body_decoding_seconds=b['seconds'],diagnostic_decode_difference_seconds=b['seconds']-a['seconds'],body_decode_histogram=b['depths'],rank=[p['lo'],p['hi']],not_sampling_profiler_attribution=True))
 write(R/'PROFILE_MEASURED.json',dict(rows=rows,profile_frozen_before_new_timings=sha(R/'PROFILE.json'),diagnostic_only=True))
 (R/'PROFILE_SUPPLEMENT.md').write_text('# Measured diagnostic supplement\n\nPROFILE_MEASURED.json measures initialization, label enumeration, enumeration-only and combined decoding on the first original shard/rule. Subtraction is diagnostic wall time, not exact CPU attribution; detailed depth/work fractions remain in frozen PROFILE.json. FAST_LEAF_PROTOTYPE.json completes the first-four cache that the first mode4 prototype omitted. This limitation is preserved explicitly; the selected production source is unchanged.\n')
if __name__=='__main__':stage('diagnostic_'+sys.argv[1],{'build':build,'measure':measure}[sys.argv[1]])
