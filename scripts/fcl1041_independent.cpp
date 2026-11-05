// Independent CL puzzle portfolio, implemented from SPEC1037; no prior sources.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using Timer=chrono::steady_clock;
constexpr int MAXN=83, MAXB=9;
using Deck=array<uint8_t,MAXN>;
using Names=array<int,MAXN>;
struct Frame { Deck at{}; int t=0; uint32_t history=0; };
struct Partial { Names name,used; array<Frame,MAXB> frames; int depth=0; double language=0; };
struct Root { int id; array<int,4> word; Partial fixed; int forced; };
int N,A,B,mode,fault; double cap; uint64_t seed;
vector<int> dom[4],ct[MAXB],known[MAXB]; Names inputnames;
Deck tables[30][30]; const Deck* active[30];
int reader_site[30],site_letter[MAXN];
vector<float> lm; size_t offsets[6]{}; uint32_t powers[6]{};
uint64_t visits=0,evaluations=0,witnesses=0,nodes=0;
bool capped=false,stop=false; Timer::time_point began;
double elapsed(){ return chrono::duration<double>(Timer::now()-began).count(); }
bool expired(){ if(elapsed()>=cap)capped=true; return capped; }

void make_tables(){
 for(int a=0;a<A;++a)for(int w=0;w<A;++w){
  Deck routepull; iota(routepull.begin(),routepull.begin()+N,0);
  for(bool reader:{false,true}){
   vector<int> sites;
   for(int s=0;s<N;++s)if((site_letter[s]>=0)==reader)sites.push_back(s);
   int m=sites.size(); if(!m)continue;
   vector<int> order(m); iota(order.begin(),order.end(),0);
   stable_sort(order.begin(),order.end(),[&](int r,int s){
    int r0=(r+a+3*w)%5,s0=(s+a+3*w)%5;
    return r0!=s0?r0<s0:(r+2*w+a/3)%m<(s+2*w+a/3)%m;
   });
   for(int i=0;i<m;++i)routepull[sites[order[i]]]=sites[order[(i+1+a%3)%m]];
  }
  for(int s=0;s<N;++s)tables[a][w][s]=routepull[(s+1)%N];
 }
 // Fault 3 is a deliberately legal but incorrect per-letter pull.
 if(fault==3)swap(tables[0][0][0],tables[0][0][1]);
}
void activate(const array<int,4>&w){for(int a=0;a<A;++a)active[a]=&tables[a][w[a%4]];}
double logp(int t,uint32_t h,int a){
 if(lm.empty())return 0;
 int order=min(5,t+1);
 return lm[offsets[order]+(h*A+a)%powers[order]];
}
void step(Frame& f,int a){
 Deck next;
 const Deck& p=*active[a];
 for(int s=0;s<N;++s)next[s]=f.at[p[s]];
 f.at=next; f.history=(f.history*A+a)%powers[4]; ++f.t;
}
bool bind_card(Partial& p,int glyph,int origin){
 if(p.name[glyph]>=0)return p.name[glyph]==origin;
 if(p.used[origin]>=0)return false;
 p.name[glyph]=origin; p.used[origin]=glyph; return true;
}
bool propagate(Partial& p){
 bool changed=true;
 while(changed){
  changed=false;
  for(int b=0;b<B;++b){
   Frame& f=p.frames[b];
   if(fault==4&&b>0&&f.t==0)f.at=p.frames[b-1].at;
   while(f.t<(int)ct[b].size()){
    int glyph=ct[b][f.t],a=-1;
    if(f.t<(int)known[b].size()){
     a=known[b][f.t];
     if(!bind_card(p,glyph,f.at[reader_site[a]]))return false;
    }else{
     if(p.name[glyph]<0)break;
     for(int j=0;j<A;++j)if(f.at[reader_site[j]]==p.name[glyph]){a=j;break;}
     if(a<0)return false;
    }
    p.language+=logp(f.t,f.history,a); ++p.depth;
    step(f,a); changed=true;
   }
  }
 }
 return true;
}
// Intersection of unused reader origins at every simultaneous frontier glyph.
int frontier(const Partial&p,vector<int>&values){
 int selected=-1,best=N+1,bestocc=-1;
 for(int label=0;label<N;++label){
  array<bool,MAXN> allowed; allowed.fill(true); int occ=0;
  for(int b=0;b<B;++b){const Frame& f=p.frames[b];
   if(f.t==(int)ct[b].size()||ct[b][f.t]!=label)continue;
   ++occ; array<bool,MAXN> local{};
   for(int a=0;a<A;++a)if(p.used[f.at[reader_site[a]]]<0)local[f.at[reader_site[a]]]=true;
   for(int s=0;s<N;++s)allowed[s]=allowed[s]&&local[s];
  }
  if(!occ)continue;
  vector<int> v;
  for(int s=0;s<N;++s)if(allowed[s])v.push_back(s);
  if(v.empty()){values.clear();return label;}
  if((int)v.size()<best||((int)v.size()==best&&occ>bestocc)){
   selected=label;best=v.size();bestocc=occ;values=move(v);
  }
 }
 return selected;
}
void emit(const array<int,4>&w,const Names&q){
 cout<<"{\"type\":\"witness\",\"keyword\":[";
 for(int i=0;i<4;++i)cout<<(i?",":"")<<w[i];
 cout<<"],\"q\":[";for(int l=0;l<N;++l)cout<<(l?",":"")<<q[l];
 cout<<"]}"<<endl;++witnesses;
}
void complete(const Root&r,const Partial&p){
 vector<int> labels,origins;
 for(int i=0;i<N;++i){if(p.name[i]<0)labels.push_back(i);if(p.used[i]<0)origins.push_back(i);}
 do{ Names q=p.name;for(size_t i=0;i<labels.size();++i)q[labels[i]]=origins[i];
  emit(r.word,q);
 }while(next_permutation(origins.begin(),origins.end()));
}
void exact(const Root&r,Partial p){
 ++nodes;if((nodes&1023)==0&&expired())return;
 if(!propagate(p))return;
 vector<int> v;int label=frontier(p,v);
 if(label<0){complete(r,p);return;}
 for(int s:v){Partial child=p;bind_card(child,label,s);exact(r,child);if(capped)return;}
}
struct Candidate { double score; int depth; bool valid; };
Candidate evaluate(const Root&r,const Names&q){
 ++evaluations;double language=r.fixed.language;int depth=r.fixed.depth; bool valid=true;
 for(int b=0;b<B;++b){Frame f=r.fixed.frames[b];
  while(f.t<(int)ct[b].size()){
   int a=-1,origin=q[ct[b][f.t]];
   for(int j=0;j<A;++j)if(f.at[reader_site[j]]==origin){a=j;break;}
   if(a<0){valid=false;break;}
   language+=logp(f.t,f.history,a);++depth;step(f,a);
  }
  // Decode every reset body to its first invalid reader. All decoded
  // characters contribute; no projected or repaired characters are scored.
 }
 return {6*depth+language,depth,valid};
}
struct Chain {
 Names q,best; vector<int> free,sites; mt19937_64 random;
 Candidate cur{},top{}; uint64_t count=0,slices=0; bool initialized=false;
 Chain(uint64_t s):random(s){}
};
bool initialize(const Root&r,Chain&c){
 c.q=r.fixed.name;
 for(int i=0;i<N;++i){if(c.q[i]<0)c.free.push_back(i);if(r.fixed.used[i]<0)c.sites.push_back(i);}
 shuffle(c.sites.begin(),c.sites.end(),c.random);
 for(size_t j=0;j<c.free.size();++j)c.q[c.free[j]]=c.sites[j];
 c.cur=evaluate(r,c.q);c.top=c.cur;c.best=c.q;c.initialized=true;
 if(c.cur.valid){emit(r.word,c.q);return true;}
 return false;
}
bool slice(const Root&r,Chain&c,double seconds){
 activate(r.word);++c.slices;
 if(!c.initialized&&initialize(r,c))return true;
 double end=min(cap,elapsed()+seconds);
 if(c.free.size()<2)return false;
 uniform_int_distribution<size_t> index(0,c.free.size()-1);
 uniform_real_distribution<double> uniform(0,1);
 while(elapsed()<end){
  if(c.count&&c.count%100000==0){
   shuffle(c.sites.begin(),c.sites.end(),c.random);
   for(size_t j=0;j<c.free.size();++j)c.q[c.free[j]]=c.sites[j];
   c.cur=evaluate(r,c.q);
   if(c.cur.valid){emit(r.word,c.q);return true;}
  }
  size_t i=index(c.random),j=index(c.random);if(i==j)j=(j+1)%c.free.size();
  swap(c.q[c.free[i]],c.q[c.free[j]]);
  Candidate proposed=evaluate(r,c.q);++c.count;
  if(proposed.valid){emit(r.word,c.q);return true;}
  double temperature=8*pow(.05,double(c.count%20000)/20000.0);
  double delta=proposed.score-c.cur.score;
  if(delta>=0||uniform(c.random)<exp(delta/temperature))c.cur=proposed;
  else swap(c.q[c.free[i]],c.q[c.free[j]]);
  if(c.cur.score>c.top.score){c.top=c.cur;c.best=c.q;}
 }
 return false;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);began=Timer::now();
 cin>>N>>A>>B>>mode>>cap>>seed>>fault;
 if(N>MAXN||B>MAXB||A>30||A>N)return 2;
 fill(site_letter,site_letter+N,-1);for(int a=0;a<A;a++){reader_site[a]=A<=27?3*a:N*a/A;if(reader_site[a]>=N)return 2;site_letter[reader_site[a]]=a;}
 for(int k=0;k<4;++k){int n;cin>>n;dom[k].resize(n);for(int&x:dom[k])cin>>x;}
 for(int i=0;i<N;++i)cin>>inputnames[i];
 for(int b=0;b<B;++b){int n,k;cin>>n>>k;ct[b].resize(n);known[b].resize(k);for(int&x:ct[b])cin>>x;for(int&x:known[b])cin>>x;}
 if(!cin)return 3;
 powers[0]=1;for(int k=1;k<=5;++k){powers[k]=powers[k-1]*A;offsets[k]=offsets[k-1]+(k>1?powers[k-1]:0);}
 if(mode==1&&argc>1&&string(argv[1])!="-"){
  ifstream f(argv[1],ios::binary);lm.resize(offsets[5]+powers[5]);
  if(!f.read(reinterpret_cast<char*>(lm.data()),lm.size()*sizeof(float)))return 4;
 }
 make_tables();vector<Root> roots;
 for(int a:dom[0])for(int b:dom[1])for(int c:dom[2])for(int d:dom[3]){
  if((visits&255)==0&&expired())goto census_done;
  ++visits;int id=((a*A+b)*A+c)*A+d;
  if(fault==1&&id==0)continue;
  Root r;r.id=id;r.word={a,b,c,d};r.fixed.name.fill(-1);r.fixed.used.fill(-1);
  activate(r.word);bool okay=true;
  for(int l=0;l<N;++l)if(inputnames[l]>=0&&!bind_card(r.fixed,l,inputnames[l]))okay=false;
  for(int j=0;j<B;++j)iota(r.fixed.frames[j].at.begin(),r.fixed.frames[j].at.begin()+N,0);
  if(!okay||!propagate(r.fixed))continue;
  vector<int> v;int label=frontier(r.fixed,v);if(label>=0&&v.empty())continue;
  r.forced=count_if(r.fixed.name.begin(),r.fixed.name.begin()+N,[](int x){return x>=0;});
  roots.push_back(r);
 }
 census_done:
 sort(roots.begin(),roots.end(),[](const Root&x,const Root&y){return x.forced!=y.forced?x.forced>y.forced:x.id<y.id;});
 cout<<"{\"type\":\"roots\",\"count\":"<<roots.size()<<",\"visits\":"<<visits<<",\"seconds\":"<<elapsed()<<",\"rows\":[";
 for(size_t i=0;i<roots.size();++i)cout<<(i?",":"")<<"["<<roots[i].id<<","<<roots[i].forced<<"]";
 cout<<"]}"<<endl;
 if(!capped&&mode==2){for(const Root&r:roots){activate(r.word);exact(r,r.fixed);if(capped)break;}}
 if(!capped&&mode==1&&!roots.empty()){
  vector<Chain> chains;for(const Root&r:roots)chains.emplace_back(seed^(uint64_t(r.id+1)*0x9e3779b97f4a7c15ULL));
  for(int round=0;!expired()&&!stop;++round){
   double amount=round<7?.05*(1<<round):5;
   for(size_t i=0;i<roots.size();++i){
    if(expired())break;
    if(fault==2&&i>0)continue;
    if(slice(roots[i],chains[i],roots.size()==1?cap-elapsed():amount)){stop=true;break;}
   }
  }
  cout<<"{\"type\":\"allocation\",\"rows\":[";
  for(size_t i=0;i<roots.size();++i)cout<<(i?",":"")<<"["<<roots[i].id<<","<<chains[i].slices<<","<<chains[i].count<<","<<chains[i].top.depth<<"]";
  cout<<"]}"<<endl;
 }
 cout<<"{\"type\":\"summary\",\"status\":\""<<(witnesses?"KEY":capped?"UNRESOLVED":mode==0?"CENSUS_COMPLETE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"roots\":"<<roots.size()<<",\"keyword_visits\":"<<visits
     <<",\"evaluations\":"<<evaluations<<",\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed()<<"}"<<endl;
}
