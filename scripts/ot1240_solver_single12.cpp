// ACTDEC: shared-naming Noita puzzle beam, early copy transports and restarts.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <memory>
#include <numeric>
#include <string>
#include <set>
#include <vector>
using namespace std;using Clock=chrono::steady_clock;using U=uint8_t;
struct Bits {uint64_t lo=~0ull,hi=(1ull<<19)-1;bool operator==(const Bits&b)const{return lo==b.lo&&hi==b.hi;}int count()const{return __builtin_popcountll(lo)+__builtin_popcountll(hi);}bool has(int x)const{return x<64?(lo>>x&1):(hi>>(x-64)&1);}void set(int x){if(x<64)lo|=1ull<<x;else hi|=1ull<<(x-64);}void del(int x){if(x<64)lo&=~(1ull<<x);else hi&=~(1ull<<(x-64));}int one()const{return lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi);}Bits intersect(Bits b)const{return{lo&b.lo,hi&b.hi};}};
Bits single(int x){Bits b{0,0};b.set(x);return b;}
struct Window {int a,s,b,t,n,ia,ib;vector<pair<int,int>> pairs;};
struct Factor {vector<int>c;int n;};
struct State {array<U,9>pos{};array<array<U,83>,9>h;array<U,1027>val;array<Bits,83>d;array<array<U,83>,48>snap;uint64_t captured=0;double score=0,rank=0,noise=0;int known=0;};
struct Engine {
 int body_priority[9]={6,7,8,5,2,0,3,1,4};
 int lens[9],cid[9][140],ct[9][140],initial[1027],supplied[83],perm[27][83],site[27],nvar,mode,variant;double cap;
 int total=0,maxdepth=0,restarts=0,perturb_restart=0;uint64_t nodes=0,leaves=0,transport_checks=0,hall_checks=0,pruned=0,domain_cuts=0;bool solved=false,stopped=false,root_bad=false;
 vector<pair<int,int>>boundaries;int at[9][141],bi[2];vector<Window>windows;vector<Factor>factors;vector<vector<int>>contexts;vector<double>lm;int offsets[5]={0,27,756,20439,551880};State solution;array<int,83>solution_sig;Clock::time_point start,lastreport;string outpath;double restart_end=0;
 bool timed(){auto now=Clock::now();double sec=chrono::duration<double>(now-start).count();if(chrono::duration<double>(now-lastreport).count()>25){ofstream p(outpath+".progress.tmp");p<<nodes<<' '<<maxdepth<<' '<<sec<<' '<<restarts<<' '<<transport_checks<<' '<<hall_checks<<'\n';p.close();rename((outpath+".progress.tmp").c_str(),(outpath+".progress").c_str());lastreport=now;}if(sec>=cap)stopped=true;return stopped||sec>=restart_end;}
 bool restrictd(State&s,int g,Bits b,bool&change){Bits v=s.d[g].intersect(b);if(v.count()==0)return false;if(!(v==s.d[g])){s.d[g]=v;change=true;++domain_cuts;}return true;}
 bool bind(State&s,int g,int x,bool&change){return restrictd(s,g,single(x),change);}
 bool capture(State&s,int ix,const array<U,83>&h){if(ix<0)return true;if(s.captured>>ix&1)return s.snap[ix]==h;s.snap[ix]=h;s.captured|=1ull<<ix;return true;}
 bool matching(const State&s,array<int,83>*result=nullptr){++hall_checks;array<int,83>owner;owner.fill(-1);array<int,83>order;iota(order.begin(),order.end(),0);stable_sort(order.begin(),order.end(),[&](int a,int b){return s.d[a].count()<s.d[b].count();});auto aug=[&](auto&&self,int g,array<bool,83>&seen)->bool{for(int x=0;x<83;++x)if(s.d[g].has(x)&&!seen[x]){seen[x]=true;if(owner[x]<0||self(self,owner[x],seen)){owner[x]=g;return true;}}return false;};for(int g:order){array<bool,83>seen{};if(!aug(aug,g,seen))return false;}if(result)*result=owner;return true;}
 bool regin(State&s,bool&changed){
  array<int,83>owner;if(!matching(s,&owner))return false;
  array<int,83>index,low,component;array<bool,83>on{};index.fill(-1);vector<int>stack;int tick=0,ncomp=0;
  auto visit=[&](auto&&self,int g)->void{index[g]=low[g]=tick++;stack.push_back(g);on[g]=true;for(int x=0;x<83;++x)if(s.d[g].has(x)){int q=owner[x];if(index[q]<0){self(self,q);low[g]=min(low[g],low[q]);}else if(on[q])low[g]=min(low[g],index[q]);}if(low[g]==index[g]){while(true){int q=stack.back();stack.pop_back();on[q]=false;component[q]=ncomp;if(q==g)break;}++ncomp;}};
  for(int g=0;g<83;++g)if(index[g]<0)visit(visit,g);
  for(int g=0;g<83;++g)for(int x=0;x<83;++x)if(s.d[g].has(x)&&component[g]!=component[owner[x]]){s.d[g].del(x);changed=true;++domain_cuts;}
  return true;
 }
 bool propagate(State&s,bool strong){
  bool change=true;int passes=0;
  while(change){change=false;++passes;
   // Incremental all-different naming: singleton and identical-domain Hall sets.
   array<int,83>bound;bound.fill(-1);Bits taken{0,0};
   for(int g=0;g<83;++g)if(s.d[g].count()==1){int x=s.d[g].one();if(bound[x]>=0&&bound[x]!=g)return false;bound[x]=g;taken.set(x);}
   for(int g=0;g<83;++g)if(s.d[g].count()>1){Bits b{s.d[g].lo&~taken.lo,s.d[g].hi&~taken.hi};if(!restrictd(s,g,b,change))return false;}
   if(strong&&passes==1)for(int g=0;g<83;++g){int n=s.d[g].count();if(n<2||n>9)continue;vector<int>same;for(int q=0;q<83;++q)if(s.d[q]==s.d[g])same.push_back(q);if((int)same.size()>n)return false;if((int)same.size()==n)for(int q=0;q<83;++q)if(!(s.d[q]==s.d[g])){Bits b{s.d[q].lo&~s.d[g].lo,s.d[q].hi&~s.d[g].hi};if(!restrictd(s,q,b,change))return false;}}
   // Every body frontier constrains the same glyph-to-card bijection now.
   for(int b=0;b<9;++b)if(s.pos[b]<lens[b]){int t=s.pos[b],cl=cid[b][t],v=s.val[cl];Bits support{0,0};for(int z=0;z<27;++z)if(v==255||v==z)support.set(s.h[b][site[z]]);if(!restrictd(s,ct[b][t],support,change))return false;}
   // No full prefix-product transfer is legal in this source prior.
   // Single-card bridge: retain separate prefix decks; the shared anchor
   // read and injective naming enforce only the selected matching card.
   // A captured boundary propagates known words both forward and backward.
   if(strong||passes==1)for(int ix=0;ix<(int)boundaries.size();++ix)if(s.captured>>ix&1){auto[b,t]=boundaries[ix];auto h=s.snap[ix];for(int u=t;u<lens[b];++u){int z=s.val[cid[b][u]];if(z==255)break;if(!bind(s,ct[b][u],h[site[z]],change))return false;array<U,83>hh;for(int x=0;x<83;++x)hh[x]=h[perm[z][x]];h=hh;}h=s.snap[ix];for(int u=t-1;u>=0;--u){int z=s.val[cid[b][u]];if(z==255)break;array<U,83>hh;for(int x=0;x<83;++x)hh[x]=h[perm[z][x]];h=hh;if(!bind(s,ct[b][u],h[site[z]],change))return false;}}
   // H_target o H_source^-1 is forced at each copied word, not guessed.
   for(const auto&w:windows)if((s.captured>>w.ia&1)&&(s.captured>>w.ib&1)){array<int,83> inv,trans;for(int x=0;x<83;++x)inv[s.snap[w.ia][x]]=x;for(int x=0;x<83;++x)trans[x]=s.snap[w.ib][inv[x]];for(auto[g,k]:w.pairs){++transport_checks;Bits a{0,0},b{0,0};for(int x=0;x<83;++x)if(s.d[g].has(x)&&s.d[k].has(trans[x])&&((g==k)==(x==trans[x]))){a.set(x);b.set(trans[x]);}if(!restrictd(s,g,a,change)||!restrictd(s,k,b,change))return false;}}
   // Domains shrink monotonically; run to a fixed point without a pass cutoff.
  }
  if(strong){bool gac=false;if(!regin(s,gac))return false;if(gac)return propagate(s,false);}return true;
 }
 double factor(const State&s,const Factor&f){int ix=0,sub=0;for(int c:f.c){if(s.val[c]==255)return 0;ix=ix*27+s.val[c];}double v=lm[offsets[f.n-1]+ix];if(f.n>1){for(int j=1;j<f.n;++j)sub=sub*27+s.val[f.c[j]];v-=lm[offsets[f.n-2]+sub];}return v;}
 double perturb(int cl,int z){uint64_t v=uint64_t(cl+1)*0x9e3779b97f4a7c15ULL+uint64_t(z+1)*0xbf58476d1ce4e5b9ULL+uint64_t(perturb_restart+1)*0x94d049bb133111ebULL;v=(v^(v>>30))*0xbf58476d1ce4e5b9ULL;v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;double u=((v>>11)+0.5)/9007199254740992.0;return 0.2*(-log(-log(u))-0.5772156649015329);}
 void score_assign(State&s,int cl,int z){s.val[cl]=z;s.noise+=perturb(cl,z);for(int fi:contexts[cl]){const auto&f=factors[fi];bool known=true;for(int c:f.c)if(s.val[c]==255){known=false;break;}if(known){s.score+=factor(s,f);if(f.n==1)++s.known;}}s.rank=s.score+s.noise+(variant==0?2.8:variant==1?3.1:2.5)*s.known;}
 vector<int> candidates(const State&s,int b){vector<int>out;int t=s.pos[b],cl=cid[b][t],v=s.val[cl];for(int z=0;z<27;++z)if((v==255||v==z)&&s.d[ct[b][t]].has(s.h[b][site[z]])){bool ok=true;for(int a=0;a<9;++a)if(s.pos[a]<lens[a]&&cid[a][s.pos[a]]==cl&&!s.d[ct[a][s.pos[a]]].has(s.h[a][site[z]])){ok=false;break;}if(ok)out.push_back(z);}return out;}
 bool advance(State&s,int b,int z){int t=s.pos[b],cl=cid[b][t];bool fresh=s.val[cl]==255;bool change=false;if(s.val[cl]==255)score_assign(s,cl,z);if(!bind(s,ct[b][t],s.h[b][site[z]],change))return false;auto old=s.h[b];for(int x=0;x<83;++x)s.h[b][x]=old[perm[z][x]];++s.pos[b];if(!capture(s,at[b][s.pos[b]],s.h[b]))return false;return propagate(s,fresh||at[b][s.pos[b]]>=0||(nodes%64==0));}
 State initial_state(){State s;s.val.fill(255);for(int j=0;j<nvar;++j)if(initial[j]>=0)s.val[j]=initial[j];for(auto&h:s.h)for(int x=0;x<83;++x)h[x]=x;
  vector<Bits>reach(141);reach[0]={0,0};for(int z=0;z<27;++z)reach[0].set(site[z]);for(int t=1;t<141;++t){reach[t]={0,0};for(int z=0;z<27;++z)for(int x=0;x<83;++x)if(reach[t-1].has(x))reach[t].set(perm[z][x]);}
  for(int b=0;b<9;++b)for(int t=0;t<lens[b];++t)s.d[ct[b][t]]=s.d[ct[b][t]].intersect(reach[t]);if(mode)for(int x=0;x<83;++x)s.d[supplied[x]]=single(x);
  for(int b=0;b<9;++b)capture(s,at[b][0],s.h[b]);for(const auto&f:factors){bool known=true;for(int c:f.c)if(s.val[c]==255)known=false;if(known){s.score+=factor(s,f);if(f.n==1)++s.known;}}s.rank=s.score+2.8*s.known;return s;
 }
 void run(){start=Clock::now();lastreport=start;int widths[3]={512,2048,8192};if(variant==1){widths[0]=256;widths[1]=768;widths[2]=1536;}if(variant==2){widths[0]=32;widths[1]=128;widths[2]=384;}
  for(int restart=0;restart<100&&!stopped;++restart){++restarts;perturb_restart=restart;restart_end=cap*(restart==0?.15:restart==1?.45:1.0);auto init=make_unique<State>(initial_state());if(!propagate(*init,true)){root_bad=true;return;}vector<unique_ptr<State>>cur;cur.push_back(move(init));int width=widths[min(restart,2)];
   for(int done=0;done<=total&&!cur.empty();++done){maxdepth=max(maxdepth,done);vector<unique_ptr<State>>next;next.reserve(width+1);auto cmp=[](const auto&a,const auto&b){return a->rank>b->rank;};
    for(auto&sp:cur){++nodes;if(timed())break;auto&s=*sp;bool forced_bad=false;while(true){int fb=-1,fz=-1;for(int b=0;b<9;++b)if(s.pos[b]<lens[b]){auto cc=candidates(s,b);if(cc.empty()){forced_bad=true;break;}if(cc.size()==1){fb=b;fz=cc[0];break;}}if(forced_bad||fb<0)break;if(!advance(s,fb,fz)){forced_bad=true;break;}if(timed())break;}if(forced_bad||stopped)continue;int completed=0;for(int b=0;b<9;++b)completed+=s.pos[b];maxdepth=max(maxdepth,completed);if(completed==total){++leaves;array<int,83>sig;if(matching(s,&sig)&&(!solved||s.score>solution.score)){solution=s;solution_sig=sig;solved=true;}continue;}
     int chosen=-1,best=28;vector<int>cand;for(int off=0;off<9;++off){int b=(off+restart*3)%9;if(s.pos[b]>=lens[b])continue;auto c=candidates(s,b);if(c.empty()){chosen=-2;break;}if((int)c.size()<best||((int)c.size()==best&&(chosen<0||body_priority[b]<body_priority[chosen]))){chosen=b;best=c.size();cand=move(c);}}
     if(chosen<0)continue;for(int z:cand){auto q=make_unique<State>(s);if(!advance(*q,chosen,z))continue;q->rank+=1e-8*((z*17+restart*13)%27);if((int)next.size()==width&&q->rank<=next.front()->rank){++pruned;continue;}if((int)next.size()==width){pop_heap(next.begin(),next.end(),cmp);next.pop_back();++pruned;}next.push_back(move(q));push_heap(next.begin(),next.end(),cmp);}
    }
    if(solved)return;cur=move(next);if(stopped||chrono::duration<double>(Clock::now()-start).count()>=restart_end)break;
   }
   if(mode&&!pruned&&!stopped&&!solved)return;
  }
 }
};
int selftest(){uint32_t rng=1238;for(int trial=0;trial<200;++trial){Engine e;State s;array<Bits,6>allowed;for(int g=0;g<83;++g)s.d[g]=single(g);for(int g=0;g<6;++g){s.d[g]={0,0};for(int x=0;x<6;++x){rng=1664525u*rng+1013904223u;if((rng>>27)%3)s.d[g].set(x);}allowed[g]=s.d[g];}array<int,6>p{0,1,2,3,4,5};array<Bits,6>support;for(auto&b:support)b={0,0};int count=0;do{bool ok=true;for(int g=0;g<6;++g)if(!allowed[g].has(p[g]))ok=false;if(ok){++count;for(int g=0;g<6;++g)support[g].set(p[g]);}}while(next_permutation(p.begin(),p.end()));bool changed=false;bool sat=e.regin(s,changed);if(sat!=(count>0))return 10;if(sat)for(int g=0;g<6;++g)if(!(s.d[g]==support[g]))return 11;}cout<<"REGIN_EXHAUSTIVE_200_PASS\n";return 0;}
int main(int argc,char**argv){if(argc==2&&string(argv[1])=="selftest")return selftest();if(argc!=4)return 2;ifstream in(argv[1]);Engine e;int version,nw;in>>version;if(version!=1238)return 3;for(int&n:e.lens){in>>n;e.total+=n;}in>>e.nvar>>e.cap>>e.mode>>e.variant;for(int&x:e.supplied)in>>x;for(int j=0;j<e.nvar;++j)in>>e.initial[j];for(int b=0;b<9;++b)for(int t=0;t<e.lens[b];++t)in>>e.cid[b][t];for(int b=0;b<9;++b)for(int t=0;t<e.lens[b];++t)in>>e.ct[b][t];for(int z=0;z<27;++z){in>>e.site[z];for(int&x:e.perm[z])in>>x;}in>>nw;fill(&e.at[0][0],&e.at[0][0]+9*141,-1);auto boundary=[&](int b,int t){if(e.at[b][t]<0){e.at[b][t]=e.boundaries.size();e.boundaries.push_back({b,t});}return e.at[b][t];};for(int j=0;j<nw;++j){Window w;in>>w.a>>w.s>>w.b>>w.t>>w.n;w.ia=boundary(w.a,w.s);w.ib=boundary(w.b,w.t);for(int k=0;k<w.n;++k)w.pairs.push_back({e.ct[w.a][w.s+k],e.ct[w.b][w.t+k]});sort(w.pairs.begin(),w.pairs.end());w.pairs.erase(unique(w.pairs.begin(),w.pairs.end()),w.pairs.end());e.windows.push_back(w);}e.bi[0]=boundary(5,54);e.bi[1]=boundary(7,58);if(e.boundaries.size()>48||!in)return 4;
 set<vector<int>>seen_factors;e.contexts.resize(e.nvar);for(int b=0;b<9;++b)for(int t=0;t<e.lens[b];++t)for(int n=1;n<=5&&n<=t+1;++n){Factor f;f.n=n;if(t-n+1<12&&t>=12)continue;for(int j=t-n+1;j<=t;++j)f.c.push_back(e.cid[b][j]);if(!seen_factors.insert(f.c).second)continue;int fi=e.factors.size();e.factors.push_back(f);auto cc=f.c;sort(cc.begin(),cc.end());cc.erase(unique(cc.begin(),cc.end()),cc.end());for(int c:cc)e.contexts[c].push_back(fi);}e.lm.resize(27+729+19683+531441+14348907);ifstream lm(string(argv[3])+".5",ios::binary);lm.read(reinterpret_cast<char*>(e.lm.data()),e.lm.size()*8);if(!lm)return 5;e.outpath=argv[2];e.run();ofstream out(argv[2]);out<<(e.solved?"SAT":e.root_bad||(!e.pruned&&!e.stopped)?"UNSAT":e.stopped?"CAPPED":"BEAM_EXHAUSTED")<<' '<<e.nodes<<' '<<e.leaves<<' '<<chrono::duration<double>(Clock::now()-e.start).count()<<' '<<e.maxdepth<<' '<<e.restarts<<' '<<e.transport_checks<<' '<<e.hall_checks<<' '<<e.pruned<<' '<<e.domain_cuts<<'\n';if(e.solved){for(int x:e.solution_sig)out<<x<<' ';out<<'\n';for(int j=0;j<e.nvar;++j)out<<int(e.solution.val[j])<<' ';out<<'\n';}return 0;}
