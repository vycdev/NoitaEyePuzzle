"""Build reader-driven exact assignment inside original complete rank subtrees."""
from a30_speed942_common import *
import shutil

def build():
 archive=G/'v1';archive.mkdir(exist_ok=True)
 for name in ['engine.dylib']:
  shutil.copyfile(G/name,archive/name)
 for name in ['ENGINE_SELECTION.json','ENGINE_EQUIVALENCE.json','FINITE_CONTROLS.json','PILOT_REPLAYS.json','SHARDS.json','FORECAST.json','QUEUE_R2.json','QUEUE_R2.md']:
  shutil.copyfile(R/name,R/('V1_'+name))
 shutil.copyfile(ROOT/'scripts/a30_speed942_engine.cpp',ROOT/'scripts/a30_speed942_engine_v1.cpp')
 s=(ROOT/'scripts/a30_speed942_engine.cpp').read_text().replace('extern "C" void search932(','static void search_signature942(')
 s+=r'''
// V2: reader-driven binding inside an exact disjoint cover of original ranks.
extern "C" void search932(const int*ct,const int*labels,int nl,const int*fixed,int domain,const int*cls,int mode,
 uint64_t lo,uint64_t hi,double cap,emit932_t emit,uint64_t*out){
 if(selected932==2){search_signature942(ct,labels,nl,fixed,domain,cls,mode,lo,hi,cap,emit,out);return;}
 fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);prepare942(ct);counts942(labels,nl,fixed,domain);
 auto start=chrono::steady_clock::now();bool capped=false;uint64_t nodes=0;int word[6],plain[1027];unsigned fixedmask=0;
 for(int j=0;j<6;j++)if(fixed[j]>=0)fixedmask|=1u<<j;
 int firstlabel=int(upper_bound(prefix942.begin(),prefix942.end(),lo)-prefix942.begin())-1;
 for(int li=max(0,firstlabel);li<nl;li++){
  uint64_t offset=prefix942[li];if(offset>=hi)break;uint64_t total=prefix942[li+1]-offset;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];start936(r,mul,aff);
  for(int j=0;j<6;j++)word[j]=fixed[j]>=0?fixed[j]:0;
  int position[6],descent[6]={0};for(int d=0;d<6;d++){position[col[r][d]]=d;if(d)descent[d]=descent[d-1]+(col[r][d-1]>col[r][d]);}
  auto bounds=[&](int j,unsigned mask){
   int d=position[j],lower=descent[d],upper=domain-1-(descent[5]-descent[d]);
   for(int k=0;k<6;k++)if(mask&(1u<<k)){
    int p=position[k];if(p<d)lower=max(lower,word[k]+descent[d]-descent[p]);
    if(p>d)upper=min(upper,word[k]-(descent[p]-descent[d]));
   }return pair<int,int>{lower,upper};
  };
  function<void(unsigned)>solve=[&](unsigned mask){
   if(capped)return;
   if((nodes++&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
   stats932[6]++;int matched;unsigned used;int result=partial942(ct,word,mask,plain,true,matched,used);
   depths936[matched]++;stats932[5]+=matched;
   if(result==0){stats932[2]++;return;}
   if(mask==63){stats932[3]++;stats932[4]++;emit(word,mul,aff,plain,1);return;}
   unsigned candidates=(result<0?used:63)&~mask;
   if(!candidates)candidates=63&~mask;
   int chosen=-1,lower=0,upper=-1,width=100;
   for(int j=0;j<6;j++)if(candidates&(1u<<j)){
    auto b=bounds(j,mask);int size=b.second-b.first+1;
    if(size<width){chosen=j;lower=b.first;upper=b.second;width=size;}
   }
   for(int x=lower;x<=upper&&!capped;x++){word[chosen]=x;solve(mask|(1u<<chosen));}
  };
  // Cover a rank interval using complete nodes of the ORIGINAL stable trie.
  function<void(int,int,uint64_t,uint64_t,unsigned)>cover=[&](int depth,int low,uint64_t first,uint64_t last,unsigned mask){
   if(capped||first>=last)return;
   uint64_t all=count942(r,depth,low);
   if(first==0&&last==all){solve(mask);if(!capped)stats932[0]+=all;return;}
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);uint64_t seen=0;
   int from=fixed[j]>=0?fixed[j]:lower,to=fixed[j]>=0?fixed[j]+1:domain;
   for(int x=from;x<to;x++)if(x>=lower&&x<domain){
    uint64_t n=count942(r,depth+1,x);
    if(seen+n>first&&seen<last){word[j]=x;cover(depth+1,x,first>seen?first-seen:0,min(n,last-seen),mask|(1u<<j));}
    seen+=n;if(capped||seen>=last)break;
   }
  };
  uint64_t begin=lo>offset?lo-offset:0,end=min(total,hi-offset);cover(0,0,begin,end,fixedmask);if(capped)break;
 }
 stats932[1]=stats932[0]>=stats932[3]?stats932[0]-stats932[3]:0;stats932[7]=capped;stats932[8]=nodes;
 copy(stats932,stats932+10,out);
}
'''
 p=ROOT/'scripts/a30_speed942_engine.cpp';p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'engine.dylib')],check=True)
 # No prior replay is credited to this changed source; the complete suite repeats.
 for name in ['PILOT_REPLAYS.json']:(R/name).unlink()
 write(R/'ENGINE_SELECTION.json',dict(chosen='reader_driven_exact_rank_subtrees+H3_signature_memo',source_sha256=sha(p),binary_sha256=sha(G/'engine.dylib'),plan_sha256=sha(R/'SPEED_PLAN.md'),before_stage2=True,v1_preserved=True))
def prototype():
 old=Engine(G/'baseline939.dylib');e=Engine();plan=[p for p in read(OLD939/'SHARD_PLAN.json')['shards']if p['rule']=='B3'and p['kind']=='PLANT'];rows=[]
 for p in [plan[0],plan[3]]:
  inp=read(OLD939/'generated'/p['input']);e.init(30,'B3');old.init(30,'B3');e.prepare_packet(inp);old.prepare_packet(inp);a=old.search(inp,'B3',[-1]*6,p['lo'],p['hi']);b=e.search(inp,'B3',[-1]*6,p['lo'],p['hi']);assert signature(a['hits'])==signature(b['hits']);rows.append(dict(plan=p,baseline_seconds=a['seconds'],new_seconds=b['seconds'],new_stats=b['stats'],same_hits=True))
 ratio=sum(x['baseline_seconds']for x in rows)/sum(x['new_seconds']for x in rows);assert ratio>=1.5
 write(R/'PROTOTYPES_V2.json',dict(rows=rows,paired_aggregate_speedup=ratio,passes_1_5=True,plan_sha256=sha(R/'SPEED_PLAN.md')));print('V2 B3 paired speedup',ratio)
if __name__=='__main__':
 from a30_speed942_native import *
 stage('v2_'+sys.argv[1],{'build':build,'prototype':prototype}[sys.argv[1]])
