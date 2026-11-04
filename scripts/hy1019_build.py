import sys;sys.dont_write_bytecode=True
from hy1019_common import *
def main():
 clock('stage1_build_begin');s=(ROOT/'scripts/lg1013_batch_engine.cpp').read_text()
 s=s.replace('#include <set>','#include <set>\n#include <map>')
 s=s.replace('array<int,NN> best_q;','array<int,NN> best_q,preferred_q;\nmap<pair<int,int>,array<int,NN>> seed_names; bool prefer=false;')
 s=s.replace('if(arm!=1||used>=lower_budget)','if((arm!=1&&arm!=5)||used>=lower_budget)').replace('arm==1||arm==3','arm==1||arm==3||arm==5').replace('(arm==1&&i>0)','((arm==1||arm==5)&&i>0)').replace('if(arm==1&&used+cost','if((arm==1||arm==5)&&used+cost').replace('if(arm==1){for','if(arm==1||arm==5){for')
 s=s.replace(' return out;\n}', ''' if(arm==5&&prefer){auto it=find_if(out.begin(),out.end(),[&](auto&c){return c.site==preferred_q[label];});if(it!=out.end())rotate(out.begin(),it,it+1);}
 return out;
}''',1)
 s=s.replace('<<evaluations<<",\\"keyword\\":["','<<evaluations<<",\\"seconds_at_emit\\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\\"keyword\\":["')
 # Record each eligible keyword's best complete naming without exposing plaintext.
 needle='best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;'
 s=s.replace(needle,needle+'''\n cout<<"{\\"type\\":\\"anneal_best\\",\\"keyword\\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\\"q\\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<bestq[l];cout<<"]}"<<endl;''')
 s=s.replace('if(!cin)return 4;began=Clock::now();','''seed_names.clear();prefer=false;
  if(arm==5){int count;cin>>count;for(int i=0;i<count;i++){int x,k;cin>>x>>k;array<int,NN> q;q.fill(-1);for(int l=0;l<N;l++)cin>>q[l];seed_names[{x,k}]=q;}}
  if(!cin)return 4;began=Clock::now();''')
 s=s.replace('keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;','''keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
   prefer=seed_names.count({w0,w1});if(prefer)preferred_q=seed_names[{w0,w1}];''')
 target=ROOT/'scripts/hy1019_engine.cpp';target.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'batch_engine')],check=True)
 write(R/'BUILD1019.json',dict(source_sha256=sha(target),binary_sha256=sha(G/'batch_engine'),base_sha256=sha(ROOT/'scripts/lg1013_batch_engine.cpp'),changes='Arm5 keeps every candidate, stable-moves anneal preferred site first then unchanged language order; same exact discrepancy bands. Adds witness time and per-keyword best-naming receipt. Arms0/1/2 unchanged except output fields.'))
 clock('stage1_build_complete')
if __name__=='__main__':main()
