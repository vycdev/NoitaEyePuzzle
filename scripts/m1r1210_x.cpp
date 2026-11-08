// Independent global finite-domain puzzle encoder. No chronological deck/DFS
// code, old engine headers, CP-SAT or language/source constraints are used.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Bits { uint64_t lo=~0ULL,hi=(1ULL<<19)-1;
 bool has(int a)const{return a<64?(lo>>a)&1:(hi>>(a-64))&1;}
 void put(int a){if(a<64)lo|=1ULL<<a;else hi|=1ULL<<(a-64);}
 bool empty()const{return !(lo|hi);} int count()const{return __builtin_popcountll(lo)+__builtin_popcountll(hi);}
 int first()const{return lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi);}
 bool meet(Bits v){auto a=lo,b=hi;lo&=v.lo;hi&=v.hi;return lo!=a||hi!=b;}
};
Bits zero(){return {0,0};} Bits one(int a){Bits b=zero();b.put(a);return b;}
Bits join(Bits a,Bits b){return {a.lo|b.lo,a.hi|b.hi};}
int pc(unsigned x){return __builtin_popcount(x);} int first(unsigned x){return __builtin_ctz(x);}
int mod(int x,int p){x%=p;return x<0?x+p:x;}
int power(int a,int e,int p){int z=1;for(;e;e>>=1,a=a*a%p)if(e&1)z=z*a%p;return z;}
vector<int> vec(istream&f){int n;f>>n;vector<int>v(n);for(int&x:v)f>>x;return v;}
struct Cell{int b,t,g,prev;};
struct State {array<Bits,83> r;array<unsigned,27> tau;array<unsigned,9> off;vector<unsigned>a,z;};
struct Engine {
 int base=0,rtl=0,enumerate=0,limit=1;double cap;Clock::time_point start;
 vector<int> periods,ranks,us,es,cs,alphabet,sigma,taufix,keyfix;array<vector<int>,9> offsets,ct;
 vector<Cell> cells;vector<int>observed;array<bool,83>seen{};array<array<int,83>,9>chart;
 int P,K,U,E,C;array<array<int,83>,400>rank;array<array<array<int,27>,23>,9>f;
 uint64_t outer=0,nodes=0,propagations=0,filtered=0;bool timed=false;vector<State>answers;
 Engine(istream&in){
  in>>cap>>base>>rtl>>enumerate>>limit;periods=vec(in);ranks=vec(in);us=vec(in);es=vec(in);cs=vec(in);
  for(auto&v:offsets)v=vec(in);for(auto&v:ct)v=vec(in);alphabet=vec(in);sigma=vec(in);taufix=vec(in);keyfix=vec(in);
  for(int b=0;b<9;b++){int e=2*b+1;while(gcd(e,82)!=1)e++;
   for(int x=0;x<83;x++)chart[b][x]=b?(power((x+3*b)%83,e,83)+b*b)%83:x;
   if(rtl)reverse(ct[b].begin(),ct[b].end());
   int last=-1;for(int t=0;t<(int)ct[b].size();t++){int i=cells.size();cells.push_back({b,t,ct[b][t],last});last=i;seen[ct[b][t]]=true;}
  }
  for(int g=0;g<83;g++)if(seen[g])observed.push_back(g);
  for(int h=0;h<400;h++){
   vector<int>v(83);iota(v.begin(),v.end(),0);
   auto score=[&](int x){
    if(base==1)return array<int,4>{((2*x+1)*(1+(13*h+29)%166))%167,x,0,0};
    if(base==2){int a=1,b=1;int n=x+1;for(int j=30-__builtin_clz((unsigned)n);j>=0;j--)if((n>>j)&1)a+=b;else b+=a;return array<int,4>{(a+(1+(11*h+7)%96)*b)%97,b,a,x};}
    int z=(x+7*h+5)%83;return array<int,4>{pc(z)%(1+h%6),z,0,0};
   };
   sort(v.begin(),v.end(),[&](int x,int y){return score(x)<score(y);});for(int j=0;j<83;j++)rank[h][v[j]]=j;
  }
 }
 bool expired(){if(chrono::duration<double>(Clock::now()-start).count()>=cap){timed=true;return true;}return false;}
 int glyph(int b,int t,int o,int v,int a){static int align[9]={54,57,60,50,52,54,56,58,60};int j=mod((t<49?t:t-align[b]+o)+v,P);return f[t<49?0:b][j][a];}
 void tables(){for(int b=0;b<9;b++)for(int j=0;j<P;j++)for(int a=0;a<27;a++){int x=(U*power(a+1,E,83)+C)%83;f[b][j][a]=chart[b][rank[j+P*K][x]];}}
 bool initialize(State&s){
  for(auto&r:s.r)r=Bits();if(sigma.size())for(int q=0;q<83;q++)s.r[sigma[q]]=one(q);
  for(int a=0;a<27;a++)s.tau[a]=taufix.size()&&taufix[a]>=0?1u<<taufix[a]:7;
  for(int b=0;b<9;b++){s.off[b]=0;for(int o:offsets[b])s.off[b]|=1u<<o;}
  unsigned am=0;for(int a:alphabet)am|=1u<<a;s.a.assign(cells.size(),am);s.z.assign(cells.size(),7);
  // Necessary global inverse-glyph support intersections. Offset and previous
  // state are initially unioned; subsequent propagation enforces their sharing.
  array<array<Bits,23>,9> masks;for(int b=0;b<9;b++)for(int j=0;j<P;j++){masks[b][j]=zero();for(int a:alphabet)masks[b][j].put(f[b][j][a]);}
  array<array<Bits,23>,9> post;
  for(int b=0;b<9;b++)for(int j=0;j<P;j++){post[b][j]=zero();for(int o:offsets[b])for(int v=0;v<3;v++)post[b][j]=join(post[b][j],masks[b][(j+o+v)%P]);}
  static int align[9]={54,57,60,50,52,54,56,58,60};
  for(auto&c:cells){Bits m=zero();if(c.t==0)m=masks[0][0];else if(c.t<49)for(int v=0;v<3;v++)m=join(m,masks[0][(c.t+v)%P]);else m=post[c.b][mod(c.t-align[c.b],P)];s.r[c.g].meet(m);if(s.r[c.g].empty())return false;}
  return true;
 }
 bool propagate(State&s){
  bool change=true;while(change){change=false;propagations++;if((propagations&255)==0&&expired())return false;
   Bits used=zero();for(int g:observed)if(s.r[g].count()==1){int x=s.r[g].first();if(used.has(x))return false;used.put(x);}
   for(int g:observed)if(s.r[g].count()>1){change|=s.r[g].meet({~used.lo,~used.hi});if(s.r[g].empty())return false;}
   for(int i=0;i<(int)cells.size();i++){
    auto c=cells[i];unsigned aa=0,zz=0;
    for(unsigned a=s.a[i];a;a&=a-1){int x=first(a);if(s.tau[x]&s.z[i]){aa|=1u<<x;zz|=s.tau[x]&s.z[i];}}
    if(!aa||!zz)return false;
    change|=aa!=s.a[i]||zz!=s.z[i];s.a[i]=aa;s.z[i]=zz;
    if(pc(aa)==1){int a=first(aa);unsigned v=s.tau[a]&zz;if(!v)return false;change|=v!=s.tau[a];s.tau[a]=v;}
    unsigned pv=c.prev<0?1:s.z[c.prev],oo=c.t<49?1:s.off[c.b],as=0,ps=0,os=0;Bits rs=zero();
    for(unsigned o=oo;o;o&=o-1)for(unsigned v=pv;v;v&=v-1)for(unsigned a=s.a[i];a;a&=a-1){int g=glyph(c.b,c.t,first(o),first(v),first(a));if(s.r[c.g].has(g)){rs.put(g);as|=a&-a;ps|=v&-v;os|=o&-o;}}
    if(!as||!ps||!os)return false;
    change|=s.r[c.g].meet(rs);change|=as!=s.a[i];s.a[i]=as;
    if(c.prev>=0){change|=ps!=s.z[c.prev];s.z[c.prev]=ps;}
    if(c.t>=49){change|=os!=s.off[c.b];s.off[c.b]=os;}
   }
  }
  return true;
 }
 void search(State s){
  if(timed||(!enumerate&&!answers.empty())||(int)answers.size()>=limit)return;
  nodes++;if((nodes&63)==0&&expired())return;if(!propagate(s))return;
  int best=100,kind=-1,index=-1;auto pick=[&](int n,int k,int i){if(n>1&&n<best){best=n;kind=k;index=i;}};
  for(int g:observed)pick(s.r[g].count(),0,g);
  for(int b=0;b<9;b++)pick(pc(s.off[b]),1,b);
  for(int i=0;i<(int)cells.size();i++)pick(pc(s.a[i]),2,i);
  array<bool,27>active{};if(!enumerate)for(int i=0;i<(int)cells.size();i++)if(cells[i].t+1<(int)ct[cells[i].b].size())for(unsigned a=s.a[i];a;a&=a-1)active[first(a)]=true;
  for(int a=0;a<27;a++)if(enumerate||active[a])pick(pc(s.tau[a]),3,a);
  if(kind<0){answers.push_back(s);return;}
  if(kind==0){Bits m=s.r[index];for(int a=0;a<83;a++)if(m.has(a)){State q=s;q.r[index]=one(a);search(move(q));if(timed||(!enumerate&&!answers.empty())||(int)answers.size()>=limit)return;}}
  else {unsigned m=kind==1?s.off[index]:kind==2?s.a[index]:s.tau[index];for(;m;m&=m-1){State q=s;unsigned v=m&-m;if(kind==1)q.off[index]=v;else if(kind==2)q.a[index]=v;else q.tau[index]=v;search(move(q));if(timed||(!enumerate&&!answers.empty())||(int)answers.size()>=limit)return;}}
 }
 void arrayjson(ostream&o,const vector<int>&v){o<<'[';for(int i=0;i<(int)v.size();i++){if(i)o<<',';o<<v[i];}o<<']';}
 void answerjson(ostream&o,const State&s){
  o<<"{\"key\":{\"period\":"<<P<<",\"rank\":"<<K<<",\"multiplier\":"<<U<<",\"power\":"<<E<<",\"shift\":"<<C<<",\"offsets\":";vector<int>v;for(auto x:s.off)v.push_back(first(x));arrayjson(o,v);o<<"},\"tau\":";v.clear();for(auto x:s.tau)v.push_back(first(x));arrayjson(o,v);
  vector<int>sig(83,-1);array<bool,83>taken{};for(int g:observed){int r=s.r[g].first();sig[r]=g;taken[g]=true;}int next=0;for(auto&g:sig)if(g<0){while(taken[next])next++;g=next;taken[next]=true;}
  // Supplied complete naming includes unobserved glyphs as well.
  if(sigma.size())sig=sigma;o<<",\"sigma\":";arrayjson(o,sig);o<<",\"plaintext\":[";int i=0;for(int b=0;b<9;b++){if(b)o<<',';v.clear();for(int t=0;t<(int)ct[b].size();t++)v.push_back(first(s.a[i++]));if(rtl)reverse(v.begin(),v.end());arrayjson(o,v);}o<<"]}";
 }
 void run(ostream&out){start=Clock::now();bool complete=true;
  for(int p:periods)for(int k:ranks)for(int u:us)for(int e:es)for(int c:cs){
   P=p;K=k;U=u;E=e;C=c;outer++;if(expired()){complete=false;goto done;}tables();State s;if(!initialize(s)){filtered++;continue;}search(move(s));
   if(timed){complete=false;goto done;}if(!answers.empty())goto done;
  }
 done:out<<"{\"status\":\""<<(!answers.empty()?"SAT":timed?"CAPPED":"UNSAT")<<"\",\"complete\":"<<(complete?"true":"false")<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"outer_entered\":"<<outer<<",\"filtered\":"<<filtered<<",\"nodes\":"<<nodes<<",\"propagations\":"<<propagations;
  if(answers.size()){out<<",\"solutions\":[";for(int i=0;i<(int)answers.size();i++){if(i)out<<',';answerjson(out,answers[i]);}out<<']';}out<<"}\n";
 }
};
int main(int argc,char**argv){if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);Engine e(in);if(!in)return 3;e.run(out);return 0;}
