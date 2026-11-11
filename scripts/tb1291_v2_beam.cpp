// Exact-prefix beam for the synthetic reset-deck puzzle. No projected letters.
// Each node has an injective partial reset naming and legal whole-move choices
// for the letters already used. Other moves retain their entire legal domain.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
constexpr int NN=83,AA=27,BB=9,LL=136;
struct Hyp {
 array<signed char,NN> q,qi;
 array<int,AA> move;
 array<array<unsigned char,NN>,BB> deck;
 array<string,BB> text;
 double lm=0,aux=0;
 Hyp(){q.fill(-1);qi.fill(-1);move.fill(-1);for(auto&d:deck)iota(d.begin(),d.end(),0);}
};
struct Event {int t;vector<int> bs;int forced=-1;};
struct Stats {long long branches=0,rejected=0,pruned=0,forced_names=0;int events=0;};
int n,a,m;vector<int> rs,lookup;vector<vector<int>> ct,crib;
vector<vector<vector<int>>> domains;
vector<vector<double>> mw,qw;vector<double> lp;
vector<int> fixedq;
Clock::time_point began;double cap;bool timedout=false;
double elapsed(){return chrono::duration<double>(Clock::now()-began).count();}
bool rowlegal(const vector<int>&p,int j){
 for(int r:rs)if((p[r]+1)%n==rs[j])return false;
 return true;
}
vector<vector<int>> actions(int j){
 vector<vector<int>> out;vector<int> id(n);iota(id.begin(),id.end(),0);
 auto offer=[&](vector<int> p){if(rowlegal(p,j))out.push_back(std::move(p));};
 offer(id);if(!j)return out;
 for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
  auto p=id;p[x]=y;p[y]=z;p[z]=x;offer(p);p=id;p[x]=z;p[z]=y;p[y]=x;offer(p);
  for(int w=z+1;w<n;++w){
   p=id;p[x]=y;p[y]=x;p[z]=w;p[w]=z;offer(p);
   p=id;p[x]=z;p[z]=x;p[y]=w;p[w]=y;offer(p);
   p=id;p[x]=w;p[w]=x;p[y]=z;p[z]=y;offer(p);
  }
 }
 return out;
}
double letterlp(const string&s,int x){
 if(lp.empty())return 0;
 int k=min(4,int(s.size())+1),off=0,z=27,ix=0;
 for(int i=1;i<k;++i){off+=z;z*=27;}
 for(int i=int(s.size())-k+1;i<int(s.size());++i)ix=ix*27+(unsigned char)s[i];
 return lp[off+ix*27+x];
}
bool bind_name(Hyp&h,int origin,int glyph){
 if(h.q[origin]>=0)return h.q[origin]==glyph;
 if(h.qi[glyph]>=0)return false;
 h.q[origin]=glyph;h.qi[glyph]=origin;h.aux+=qw[glyph][origin];return true;
}
bool propagate(Hyp&h){
 // Replay every authorized known prefix as far as the chosen actions permit.
 // This only adds forced names; unknown actions/letters are never filled in.
 for(int b=0;b<m;++b){
  array<int,NN>d,nd;iota(d.begin(),d.end(),0);
  for(int t=0;t<int(ct[b].size())&&crib[b][t]>=0;++t){
   int x=crib[b][t];if(!bind_name(h,d[rs[x]],ct[b][t]))return false;
   if(h.move[x]<0)break;
   const auto&u=domains[x][h.move[x]];
   for(int r=0;r<n;++r)nd[r]=d[(u[r]+1)%n];d=nd;
  }
 }
 int count=0,origin=-1,glyph=-1;
 for(int r=0;r<n;++r)if(h.q[r]<0){++count;origin=r;}
 if(count==1){for(int g=0;g<n;++g)if(h.qi[g]<0)glyph=g;return bind_name(h,origin,glyph);}
 return true;
}
vector<Event> events(){
 vector<Event> out;int longest=0;for(auto&r:ct)longest=max(longest,int(r.size()));
 for(int t=0;t<longest;++t){
  map<vector<int>,vector<int>> groups;
  for(int b=0;b<m;++b)if(t<int(ct[b].size()))groups[vector<int>(ct[b].begin(),ct[b].begin()+t+1)].push_back(b);
  for(auto&kv:groups){Event e;e.t=t;e.bs=kv.second;
   for(int b:e.bs)if(crib[b][t]>=0){if(e.forced>=0&&e.forced!=crib[b][t])throw runtime_error("SHARED_PREFIX_CRIB_CONFLICT");e.forced=crib[b][t];}
   out.push_back(e);
  }
 }
 return out;
}
bool better(const Hyp&x,const Hyp&y){if(x.lm!=y.lm)return x.lm>y.lm;return x.aux>y.aux;}
string suffix(const Hyp&h){string s;for(int b=0;b<m;++b){auto&z=h.text[b];s.append(z.substr(z.size()>3?z.size()-3:0));s.push_back(char(255));}return s;}
struct Choice {int parent,x,mi;double lm,aux;};
bool cb(const Choice&x,const Choice&y){if(x.lm!=y.lm)return x.lm>y.lm;return x.aux>y.aux;}
struct Better {bool operator()(const Choice&x,const Choice&y)const{return cb(x,y);}};
vector<Hyp> runbeam(int width,int diversity,Stats&stats,const string&progress=""){
 Hyp root;for(int j=0;j<a;++j)if(domains[j].size()==1)root.move[j]=0;
 for(int r=0;r<int(fixedq.size());++r)if(!bind_name(root,r,fixedq[r]))return {};
 if(!propagate(root))return {};
 vector<Hyp> beam{root};auto evs=events();
 for(auto&e:evs){
  if(elapsed()>=cap){timedout=true;break;}
  vector<Hyp> next;vector<Choice> choices;
  priority_queue<Choice,vector<Choice>,Better> heap;
  int pool=width?width*(e.forced<0?4:1):0;
  for(int pi=0;pi<int(beam.size());++pi){
   if((pi&127)==0&&elapsed()>=cap){timedout=true;break;}
   const auto&parent=beam[pi];int b=e.bs[0],glyph=ct[b][e.t];
   vector<int> letters;if(e.forced>=0)letters={e.forced};
   else if(parent.qi[glyph]>=0){for(int x=0;x<a;++x)if(parent.deck[b][rs[x]]==parent.qi[glyph])letters.push_back(x);}
   else {letters.resize(a);iota(letters.begin(),letters.end(),0);}
   for(int x:letters){
    Hyp h=parent;bool good=true;
    for(int bb:e.bs){
     if(crib[bb][e.t]>=0&&crib[bb][e.t]!=x){good=false;break;}
     if(!bind_name(h,h.deck[bb][rs[x]],glyph)){good=false;break;}
     h.lm+=letterlp(h.text[bb],x);h.text[bb].push_back(char(x));
    }
    if(!good){++stats.rejected;continue;}
    int lo=h.move[x]<0?0:h.move[x],hi=h.move[x]<0?int(domains[x].size()):lo+1;
    for(int mi=lo;mi<hi;++mi){
     ++stats.branches;Hyp z=h;
     if(z.move[x]<0){z.move[x]=mi;z.aux+=mw[x][mi];}
     if(!propagate(z)){++stats.rejected;continue;}
     if(!width){
      const auto&u=domains[x][mi];for(int bb:e.bs){auto d=z.deck[bb];for(int r=0;r<n;++r)z.deck[bb][r]=d[(u[r]+1)%n];}
      next.push_back(std::move(z));
     }else{
      Choice c{pi,x,mi,z.lm,z.aux};
      if(int(heap.size())<pool)heap.push(c);
      else if(cb(c,heap.top())){heap.pop();heap.push(c);++stats.pruned;}else ++stats.pruned;
     }
    }
   }
  }
  // An interrupted expansion is discarded: only a finished beam layer counts.
  if(timedout)break;
  if(width){
   while(!heap.empty()){choices.push_back(heap.top());heap.pop();}
   stable_sort(choices.begin(),choices.end(),cb);map<string,int> counts;
   for(auto&c:choices){
    Hyp z=beam[c.parent];int glyph=ct[e.bs[0]][e.t];
    for(int bb:e.bs){bool ok=bind_name(z,z.deck[bb][rs[c.x]],glyph);if(!ok)throw runtime_error("RETAIN_BIND");z.lm+=letterlp(z.text[bb],c.x);z.text[bb].push_back(char(c.x));}
    if(z.move[c.x]<0){z.move[c.x]=c.mi;z.aux+=mw[c.x][c.mi];}
    if(!propagate(z))throw runtime_error("RETAIN_PROPAGATION");
    const auto&u=domains[c.x][c.mi];for(int bb:e.bs){auto d=z.deck[bb];for(int r=0;r<n;++r)z.deck[bb][r]=d[(u[r]+1)%n];}
    if(e.forced<0&&diversity&&counts[suffix(z)]++>=diversity)continue;
    next.push_back(std::move(z));if(int(next.size())>=width)break;
   }
  }
  if(next.empty()){beam.clear();break;}
  beam=std::move(next);++stats.events;
  if(!progress.empty()){
   ofstream f(progress);f<<"{\"events\":"<<stats.events<<",\"position\":"<<e.t<<",\"beam\":"<<beam.size()<<",\"branches\":"<<stats.branches<<",\"rejected\":"<<stats.rejected<<",\"seconds\":"<<elapsed()<<"}\n";
  }
 }
 stable_sort(beam.begin(),beam.end(),better);return beam;
}
string signature(const Hyp&h,const vector<int>&q,const vector<int>&moves){
 string s;for(int x:q)s.push_back(char(x));for(int x:moves){s.push_back(char(x&255));s.push_back(char(x>>8));}for(int b=0;b<m;++b){s.push_back(char(h.text[b].size()));s+=h.text[b];}return s;
}
set<string> complete_set(const vector<Hyp>&beam){
 set<string> out;
 for(auto&h:beam){
  vector<int> q(n),free,sites,ms(a);for(int i=0;i<n;++i){q[i]=h.q[i];if(q[i]<0)sites.push_back(i);if(h.qi[i]<0)free.push_back(i);}
  function<void(int)> moves=[&](int j){if(j==a){out.insert(signature(h,q,ms));return;}if(h.move[j]>=0){ms[j]=h.move[j];moves(j+1);}else for(int v=0;v<int(domains[j].size());++v){ms[j]=v;moves(j+1);}};
  do{for(int j=0;j<int(sites.size());++j)q[sites[j]]=free[j];moves(0);}while(next_permutation(free.begin(),free.end()));
 }
 return out;
}
vector<int> emit(const vector<int>&text,const vector<int>&q,const vector<int>&ms){
 vector<int>d=q,nd(n),out;for(int x:text){out.push_back(d[rs[x]]);auto&u=domains[x][ms[x]];for(int r=0;r<n;++r)nd[r]=d[(u[r]+1)%n];d=nd;}return out;
}
int selftest(){
 n=7;a=4;m=1;rs={0,1,3,5};qw.assign(n,vector<double>(n));domains.clear();
 for(int j=0;j<a;++j){domains.push_back(actions(j));if(j!=1)domains[j]={vector<int>(n)};if(j!=1)iota(domains[j][0].begin(),domains[j][0].end(),0);}
 // Independent full-permutation domain oracle, rather than the sparse generator.
 vector<int> perm(n);iota(perm.begin(),perm.end(),0);set<vector<int>> independent;
 do{vector<bool>seen(n);int cycles=0;for(int r=0;r<n;++r)if(!seen[r]){++cycles;int v=r;while(!seen[v]){seen[v]=true;v=perm[v];}}
  if((n-cycles==0||n-cycles==2)&&rowlegal(perm,1))independent.insert(perm);
 }while(next_permutation(perm.begin(),perm.end()));
 if(independent!=set<vector<int>>(domains[1].begin(),domains[1].end()))return 7;
 mw.clear();for(auto&d:domains)mw.emplace_back(d.size(),0);
 vector<int>q(n),ms(a);iota(q.begin(),q.end(),0);ct={emit({1,2,1},q,ms)};long long trials=0;array<set<string>,3> brute;
 do{for(int v=0;v<int(domains[1].size());++v){ms[1]=v;
  for(int x=0;x<a;++x)for(int y=0;y<a;++y)for(int z=0;z<a;++z){++trials;vector<int>text={x,y,z};if(emit(text,q,ms)!=ct[0])continue;Hyp h;h.text[0]=string({char(x),char(y),char(z)});auto s=signature(h,q,ms);brute[0].insert(s);if(x==1){brute[1].insert(s);if(y==2)brute[2].insert(s);}}
 }}while(next_permutation(q.begin(),q.end()));
 cout<<"{\"status\":\"PASS\",\"enumerated_key_text_pairs\":"<<trials<<",\"rows\":[";
 for(int k=0;k<3;++k){crib={{k>=1?1:-1,k>=2?2:-1,-1}};Stats stats;auto beam=runbeam(0,0,stats);auto got=complete_set(beam);if(got!=brute[k]){cerr<<"TOY_MISMATCH "<<k<<" "<<got.size()<<" "<<brute[k].size()<<endl;return 2;}if(k)cout<<',';cout<<"{\"known\":"<<k<<",\"legal_set\":"<<got.size()<<",\"sets_equal\":true}";}
 cout<<"]}"<<endl;return 0;
}
void save(const string&path,const vector<Hyp>&beam,const Stats&st,int width){
 ofstream f(path);f.precision(17);f<<"{\"status\":\""<<(timedout?"CAPPED":beam.empty()?"BEAM_EXHAUSTED":"FINISHED")<<"\",\"seconds\":"<<elapsed()<<",\"width\":"<<width<<",\"events\":"<<st.events<<",\"total_events\":"<<events().size()<<",\"branches\":"<<st.branches<<",\"rejected\":"<<st.rejected<<",\"pruned\":"<<st.pruned;
 if(!beam.empty()){
  const auto&h=beam[0];vector<int>q(n),free;for(int g=0;g<n;++g)if(h.qi[g]<0)free.push_back(g);int ix=0;for(int r=0;r<n;++r)q[r]=h.q[r]<0?free[ix++]:h.q[r];
  f<<",\"lm\":"<<h.lm<<",\"auxiliary_tiebreak\":"<<h.aux<<",\"key\":{\"q\":[";for(int r=0;r<n;++r){if(r)f<<',';f<<q[r];}f<<"],\"T\":[";
  for(int j=0;j<a;++j){if(j)f<<',';int mi=h.move[j]<0?0:h.move[j];f<<'[';for(int r=0;r<n;++r){if(r)f<<',';f<<domains[j][mi][r];}f<<']';}f<<"]},\"plaintext\":[";
  for(int b=0;b<m;++b){if(b)f<<',';f<<'[';for(int t=0;t<int(h.text[b].size());++t){if(t)f<<',';f<<int((unsigned char)h.text[b][t]);}f<<']';}f<<']';
 }
 f<<"}\n";
}
int domaincheck(){
 n=29;a=27;rs.resize(a);for(int j=0;j<a;++j)rs[j]=n*j/a;
 vector<int>counts;int maximum=0;
 for(int j=0;j<a;++j){auto dd=actions(j);counts.push_back(int(dd.size()));maximum=max(maximum,int(dd.size()));Hyp h;
  for(int k=0;k<int(dd.size());++k){h.move[j]=k;if(h.move[j]!=k)return 8;if(!rowlegal(dd[h.move[j]],j))return 9;}
 }
 if(maximum!=68356||counts[14]!=68356)return 10;
 cout<<"{\"status\":\"PASS\",\"p\":29,\"maximum_domain\":"<<maximum<<",\"all_move_indices_roundtrip\":true,\"counts\":[";
 for(int j=0;j<a;++j){if(j)cout<<',';cout<<counts[j];}cout<<"]}"<<endl;return 0;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 began=Clock::now();cap=3600;
 if(argc==2&&string(argv[1])=="--selftest")return selftest();
 if(argc==2&&string(argv[1])=="--domaincheck")return domaincheck();
 if(argc!=8)return 1;
 ifstream f(argv[1]);f>>n>>a>>m;if(n>NN||a>AA||m>BB)return 3;rs.resize(a);for(int&r:rs)f>>r;
 ct.resize(m);crib.resize(m);for(int b=0;b<m;++b){int len;f>>len;if(len>LL)return 3;ct[b].resize(len);crib[b].resize(len);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 lp.resize(27+729+19683+531441);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 4;
 qw.assign(n,vector<double>(n));vector<vector<vector<double>>> tw(a,vector<vector<double>>(n,vector<double>(n)));
 ifstream soft(argv[7]);if(soft){int sn,sa,v;soft>>sn>>sa;if(sn!=n||sa!=a)return 5;for(int j=0;j<a;++j)soft>>v;for(auto&row:qw)for(double&x:row){soft>>x;x=log(max(x,1e-250));}for(auto&M:tw)for(auto&row:M)for(double&x:row){soft>>x;x=log(max(x,1e-250));}}
 int fixed=0;f>>fixed;vector<vector<int>> fixedt;
 if(fixed){fixedq.resize(n);for(int&v:fixedq)f>>v;fixedt.assign(a,vector<int>(n));for(auto&row:fixedt)for(int&v:row)f>>v;}
 domains.clear();mw.clear();for(int j=0;j<a;++j){domains.push_back(fixed?vector<vector<int>>{fixedt[j]}:actions(j));if(domains[j].empty())return 6;mw.emplace_back();for(auto&u:domains[j]){double v=0;for(int r=0;r<n;++r)v+=tw[j][r][u[r]];mw[j].push_back(v);}}
 int width=stoi(argv[5]),diversity=stoi(argv[6]);cap=stod(argv[4]);Stats st;auto beam=runbeam(width,diversity,st,string(argv[3])+".progress.json");save(argv[3],beam,st,width);return 0;
}
