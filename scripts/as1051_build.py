"""Port cn1047 arm A to P1's A4 legality; preserve the P1 search policy."""
from as1051_common import *
RX=r'''
uint64_t exchange_trials=0,exchange_accepts=0;
void replica_exchange(State root){
 if(!propagate(root))return;
 if(chosenbody(root)<0){search(root);return;}
 // Reduced complete-set controls use exact enumeration, as in1047. This
 // fallback is not enabled on any full-size study packet.
 if(N<=7){int save=arm;arm=0;search(root);arm=save;return;}
 vector<int>labels,sites;for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 struct Replica{array<int,NN>q;Evaluation value;double temperature;uint64_t evaluations=0;};
 vector<Replica>rep(12);uniform_real_distribution<double>unit(0,1);
 auto remember=[&](const Evaluation&v,const array<int,NN>&q){if(v.fitness>best_fitness){best_fitness=v.fitness;best_logp=v.lp;best_depth=v.depth;best_q=q;copy(keyword,keyword+4,best_keyword);}};
 auto complete=[&](const Replica&r){if(!r.value.full)return;State final=root;final.q=r.q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[r.q[l]]=l;int save=arm;arm=0;search(final);arm=save;};
 for(int r=0;r<12;r++){
  rep[r].q=root.q;shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)rep[r].q[labels[j]]=sites[j];
  rep[r].temperature=.4*pow(30.,double(r)/11);rep[r].value=evaluate(root,rep[r].q);rep[r].evaluations++;remember(rep[r].value,rep[r].q);complete(rep[r]);if(limited)return;
 }
 for(uint64_t sweep=0;!expired()&&!limited;sweep++){
  if(labels.size()<2)break;
  for(auto&r:rep){
   if(limited||expired())break;
   int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
   swap(r.q[x],r.q[y]);auto proposal=evaluate(root,r.q);r.evaluations++;
   if(proposal.fitness>=r.value.fitness||log(max(unit(rng),1e-300))<(proposal.fitness-r.value.fitness)/r.temperature){r.value=proposal;accepted++;}else swap(r.q[x],r.q[y]);
   remember(r.value,r.q);complete(r);
   if(r.evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)r.q[labels[j]]=sites[j];r.value=evaluate(root,r.q);r.evaluations++;restarts++;remember(r.value,r.q);complete(r);}
  }
  if(sweep%32==31)for(int r=(sweep/32)%2;r+1<12;r+=2){exchange_trials++;double logratio=(1/rep[r].temperature-1/rep[r+1].temperature)*(rep[r+1].value.fitness-rep[r].value.fitness);if(log(max(unit(rng),1e-300))<min(0.,logratio)){swap(rep[r].q,rep[r+1].q);swap(rep[r].value,rep[r+1].value);exchange_accepts++;}}
 }
 cout<<"{\"type\":\"anneal_best\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\"q\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;
 capped=expired();
}
'''
def main():
 clock('stage1_build_start')
 src=(ROOT/'scripts/hy1019_engine.cpp').read_text()
 def replace(old,new,count=1):
  nonlocal src
  assert src.count(old)==count,(old,src.count(old));src=src.replace(old,new)
 replace('array<int,NN> best_q,preferred_q;','array<int,NN> best_q,preferred_q; int best_keyword[4]{};vector<int> prior_ids;')
 replace('best_q=s.q;','best_q=s.q;copy(keyword,keyword+4,best_keyword);')
 # keepbest precedes the keyword definition, so a declaration is needed.
 replace('void keepbest(const State&s)','extern int keyword[4];\nvoid keepbest(const State&s)')
 replace('best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;','best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;copy(keyword,keyword+4,best_keyword);')
 replace('int main(int argc,char**argv){',RX+'\nint main(int argc,char**argv){')
 replace('if(argc!=3)return 8;','if(argc<3||argc>4)return 8;\n if(argc==4){ifstream pf(argv[3]);int id;while(pf>>id)prior_ids.push_back(id);}')
 replace('emitted.clear();best_fitness','exchange_trials=exchange_accepts=0;fill(best_keyword,best_keyword+4,-1);\n  emitted.clear();best_fitness')
 old='for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){'
 new='vector<array<int,4>> visits;for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3])visits.push_back({w0,w1,w2,w3});\n  if(!prior_ids.empty())stable_sort(visits.begin(),visits.end(),[&](auto&u,auto&v){auto rank=[&](auto&w){auto it=find(prior_ids.begin(),prior_ids.end(),w[0]*A+w[1]);return it-prior_ids.begin();};return rank(u)<rank(v);});\n  for(auto word:visits){int w0=word[0],w1=word[1],w2=word[2],w3=word[3];'
 replace(old,new)
 replace('if(arm==1||arm==5){for(int d=0;d<=N;d++)','State audit=initial;bool root_legal=propagate(audit);int forced=0,rootdepth=0;for(int l=0;l<N;l++)forced+=audit.q[l]>=0;for(int b=0;b<B;b++)rootdepth+=audit.body[b].pos;cout<<"{\\\"type\\\":\\\"root\\\",\\\"keyword\\\":["<<w0<<","<<w1<<",0,0],\\\"legal\\\":"<<(root_legal?"true":"false")<<",\\\"forced\\\":"<<forced<<",\\\"depth\\\":"<<rootdepth<<"}"<<endl;\n   if(arm==1||arm==5){for(int d=0;d<=N;d++)')
 replace('else if(arm==2)anneal(initial);else search(initial);','else if(arm==2)anneal(initial);else if(arm==6)replica_exchange(initial);else search(initial);')
 replace('<<",\\\"evaluations\\\":"<<evaluations','<<",\\\"exchange_trials\\\":"<<exchange_trials<<",\\\"exchange_accepts\\\":"<<exchange_accepts<<",\\\"best_keyword\\\":["<<best_keyword[0]<<","<<best_keyword[1]<<",0,0]"\n     <<",\\\"evaluations\\\":"<<evaluations')
 p=ROOT/'scripts/as1051_engine.cpp';p.write_text(src)
 subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'engine')],check=True)
 for A,N in [(27,83),(2,7)]:
  old=locate(f'results/language_naming_1013_20261104/generated/A{A}_N{N}.actions');shutil.copyfile(old,G/f'tables/A{A}_N{N}.actions')
 shutil.copyfile(locate('results/language_naming_1013_20261104/generated/models/A27_order5.bin'),G/'tables/A27_order5.bin')
 shutil.copyfile(locate('results/root_prior_1048_20261105/generated/tables/A4_A27.logs'),G/'tables/A4_A27.logs')
 write(R/'BUILD1051.json',dict(source=pin(p),binary=pin(G/'engine'),base=pin(ROOT/'scripts/hy1019_engine.cpp'),replica_parent=pin(ROOT/'scripts/cn1047_algorithms.inc'),assets=[pin(p)for p in sorted((G/'tables').iterdir())],workers=1,threads=1,changes=['P1 algorithm preserved; output-only root/best-keyword instrumentation','arm6 ports1047 replica exchange to A4 evaluate/propagate/search','optional supplied root order, no root excluded','tinyN<=7 exact enumeration fallback, no full-size use'],objective='unchanged6*depth+logP; complete legal physical witness only'))
 clock('stage1_build_complete')
if __name__=='__main__':main()
