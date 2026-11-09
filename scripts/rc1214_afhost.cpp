// Derived from preserved pm1196_afhost.cpp; storage enlarged for A30.
// Exact finite puzzle schedule enumeration with incremental Hall matching.
// One numerical thread; no language objective or corpus enters this program.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
using Bits=__uint128_t; using Dom=array<Bits,83>;
const Bits ALL83=(Bits(1)<<83)-1;
int pop(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int low(Bits x){uint64_t a=(uint64_t)x;return a?__builtin_ctzll(a):64+__builtin_ctzll((uint64_t)(x>>64));}
int mod(int a,int p){return (a%p+p)%p;}
int power(int a,int e,int p){int z=1;for(;e;e>>=1,a=a*a%p)if(e&1)z=z*a%p;return z;}
int rcVariant=0;
int rcChart(int b,int x){
 if(!b)return x;
 if(rcVariant==0){int e=2*b+1;while(gcd(e,82)!=1)e++;return(power((x+3*b)%83,e,83)+b*b)%83;}
 if(rcVariant==6)return x;
 if(rcVariant==1)return(b+1)*x%83;
 if(rcVariant==2)return(b+1)*(b+1)*x%83;
 if(rcVariant==5)return mod(power((x+b)%83,81,83)-power(b,81,83),83);
 int e=2*b+1;while(gcd(e,82)!=1)e++;return(rcVariant==3?1:b+1)*power(x,e,83)%83;
}
struct Key{int P=13,k=0,u=1,e=5,c=0;array<int,9> o{};};
struct Answer{int status=0;Key key;array<int,83> q{};vector<vector<int>> pt;long nodes=0,globals=0;};
struct Engine{
 int name=3;vector<int> periods,ks,us,es,cs;array<vector<int>,9> offsets;vector<vector<int>> ct,crib;vector<int> sigma;
 bool supplied=false;Key held,key;chrono::steady_clock::time_point deadline;long nodes=0,globals=0;
 array<array<int,83>,400> ranks{};array<array<int,83>,9> charts{};array<array<int,30>,82> powers{};
 array<array<int,30>,24> pre{};array<Bits,24> preMask{};array<bool,24> preSeen{};
 array<array<array<int,30>,24>,9> post{};array<array<Bits,24>,9> postMask{};array<array<bool,24>,9> postSeen{};
 array<int,9> align={54,57,60,50,52,54,56,58,60};
 void check(){if(chrono::steady_clock::now()>deadline)throw runtime_error("TIME");}
 void init(){
  for(int h=0;h<400;h++){
   vector<int> order(83);iota(order.begin(),order.end(),0);vector<array<int,4>> scores(83);
   for(int x=0;x<83;x++){
    if(name==0)scores[x]={((2*x+1)*(1+(13*h+29)%166))%167,x,0,0};
    else if(name==1)scores[x]={power(3,(x+(7*h+3)%88)%88,89),x,0,0};
    else if(name==2){int a=1,b=1;int high=31-__builtin_clz(x+1);for(int bit=high-1;bit>=0;bit--){if((x+1)>>bit&1)a+=b;else b+=a;}scores[x]={(a+(1+(11*h+7)%96)*b)%97,b,a,x};}
    else {int z=(x+(7*h+5)%83)%83;scores[x]={__builtin_popcount((unsigned)z)%(1+h%6),z,0,0};}
   }
   sort(order.begin(),order.end(),[&](int a,int b){return scores[a]<scores[b];});for(int r=0;r<83;r++)ranks[h][order[r]]=r;
  }
  for(int b=0;b<9;b++)for(int z=0;z<83;z++){int e=2*b+1;while(gcd(e,82)!=1)e++;charts[b][z]=rcChart(b,z);}
  for(int e=1;e<82;e++)for(int a=0;a<30;a++)powers[e][a]=power(a+1,e,83);
 }

 bool match(const Dom& d,array<int,83>& q){
  array<int,83> own;own.fill(-1);q.fill(-1);Bits used=0;array<int,84> count{},start{};array<int,83> order{},size{};
  for(int g=0;g<83;g++){int n=pop(d[g]);if(!n)return false;size[g]=n;if(n==1){int x=low(d[g]);if(own[x]>=0)return false;own[x]=g;q[g]=x;used|=Bits(1)<<x;}else if(n<83)count[n]++;}
  int m=0;for(int n=2;n<83;n++){start[n]=m;m+=count[n];}auto cursor=start;
  for(int g=0;g<83;g++)if(size[g]>1&&size[g]<83)order[cursor[size[g]]++]=g;
  function<bool(int,Bits&)> aug=[&](int g,Bits& seen){Bits bits=d[g]&~seen;while(bits){int x=low(bits);bits&=bits-1;seen|=Bits(1)<<x;if(own[x]>=0&&size[own[x]]==1)continue;if(own[x]<0||aug(own[x],seen)){own[x]=g;q[g]=x;return true;}}return false;};
  for(int i=0;i<m;i++){int g=order[i];Bits free=d[g]&~used;if(free){int x=low(free);used|=Bits(1)<<x;own[x]=g;q[g]=x;}else{Bits seen=0;if(!aug(g,seen))return false;used=0;for(int x=0;x<83;x++)if(own[x]>=0)used|=Bits(1)<<x;}}
  Bits free=ALL83&~used;for(int g=0;g<83;g++)if(size[g]==83){if(!free)return false;int x=low(free);free&=free-1;own[x]=g;q[g]=x;}return true;
 }
 const array<int,30>& table(int b,int t){
  int j=mod(t<49?t:t-align[b]+key.o[b],key.P);
  if(!preSeen[j]){Bits m=0;for(int a=0;a<30;a++){int z=ranks[j+key.P*key.k][(key.u*powers[key.e][a]+key.c)%83];pre[j][a]=z;m|=Bits(1)<<z;}preMask[j]=m;preSeen[j]=true;}
  if(t<49)return pre[j];
  if(!postSeen[b][j]){Bits m=0;for(int a=0;a<30;a++){int z=charts[b][pre[j][a]];post[b][j][a]=z;m|=Bits(1)<<z;}postMask[b][j]=m;postSeen[b][j]=true;}
  return post[b][j];
 }
 bool apply(Dom& d,int b,int lo,int hi){
  for(int t=lo;t<hi;t++){const auto& tt=table(b,t);int j=mod(t<49?t:t-align[b]+key.o[b],key.P);int a=b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;Bits allow=a>=0?Bits(1)<<tt[a]:(t<49?preMask[j]:postMask[b][j]);d[ct[b][t]]&=allow;if(!d[ct[b][t]])return false;}return true;
 }
 bool visit(int b,const Dom& d,Answer& out){
  if((++nodes&130)==0)check();
  if(b==(int)ct.size()){if(!match(d,out.q))return false;out.key=key;return true;}
  if(ct[b].size()<=49)return visit(b+1,d,out);
  vector<int> choices=supplied?vector<int>{held.o[b]}:offsets[b];
  for(int o:choices){key.o[b]=o;Dom dd=d;array<int,83> q;if(apply(dd,b,49,(int)ct[b].size())&&match(dd,q)&&visit(b+1,dd,out))return true;}
  return false;
 }
 Answer decode(const vector<vector<int>>& data,const vector<vector<int>>& cr){
  ct=data;crib=cr;nodes=globals=0;Answer out;Dom initial;initial.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)initial[sigma[x]]=Bits(1)<<x;
  auto pp=supplied?vector<int>{held.P}:periods,uu=supplied?vector<int>{held.u}:us,ee=supplied?vector<int>{held.e}:es;
  try{
   for(int P:pp)for(int k:(supplied?vector<int>{held.k}:ks))for(int u:uu)for(int e:ee)for(int c:(supplied?vector<int>{held.c}:cs)){
    if((++globals&130)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;preSeen.fill(false);for(auto& s:postSeen)s.fill(false);Dom dom=initial;bool ok=true;
    for(int b=0;b<(int)ct.size();b++)if(!apply(dom,b,0,min(49,(int)ct[b].size()))){ok=false;break;}
    array<int,83> q;if(!ok||!match(dom,q))continue;
    if(visit(0,dom,out)){out.status=1;out.pt=ct;key=out.key;for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++){const auto& T=table(b,t);int site=out.q[ct[b][t]];auto it=find(T.begin(),T.end(),site);if(it==T.end())throw logic_error("Missing source site");out.pt[b][t]=(int)(it-T.begin());}out.nodes=nodes;out.globals=globals;return out;}
   }
  }catch(const runtime_error&){out.status=2;}
  out.nodes=nodes;out.globals=globals;return out;
 }

 Answer frontier(const vector<vector<int>>& data,const vector<vector<int>>& cr,int& best,Answer& witness){
  auto slice=[](const vector<vector<int>>& v,int n){vector<vector<int>> out;for(auto& row:v){if(n<=0)break;int z=min(n,(int)row.size());out.emplace_back(row.begin(),row.begin()+z);n-=z;}return out;};
  auto trial=[&](int h){
   ct=slice(data,h);crib=slice(cr,h);key.o.fill(0);Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
   Answer a;for(int b=0;b<(int)ct.size();b++)if(!apply(d,b,0,min(49,(int)ct[b].size())))return a;
   array<int,83> q;if(!match(d,q))return a;if(!visit(0,d,a))return a;
   a.status=1;a.pt=ct;key=a.key;for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++){const auto& T=table(b,t);int x=a.q[ct[b][t]];a.pt[b][t]=find(T.begin(),T.end(),x)-T.begin();}return a;
  };
  int n=0;for(auto& row:data)n+=row.size();Answer result;nodes=globals=0;
  try{
   for(int P:periods)for(int k:ks)for(int u:us)for(int e:es)for(int c:cs){
    if((++globals&130)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;preSeen.fill(false);for(auto& v:postSeen)v.fill(false);
    auto a=trial(best+1);if(a.status!=1)continue;best++;witness=a;
    int lo=best,hi=n+1;while(hi-lo>1){int h=(lo+hi)/2;auto b=trial(h);if(b.status==1){lo=h;best=h;witness=b;}else hi=h;}
    if(best==n){result=witness;result.nodes=nodes;result.globals=globals;return result;}
   }
  }catch(runtime_error&){result.status=2;}result.nodes=nodes;result.globals=globals;return result;
 }
};
vector<int> readvec(istream& in){int n;in>>n;vector<int> v(n);for(int& x:v)in>>x;return v;}
vector<vector<int>> readrows(istream& in){int n;in>>n;vector<vector<int>> v(n);for(auto& row:v)row=readvec(in);return v;}
vector<vector<int>> cut(const vector<vector<int>>& v,int h){vector<vector<int>> out;for(const auto& r:v){if(h<=0)break;int n=min(h,(int)r.size());out.emplace_back(r.begin(),r.begin()+n);h-=n;}return out;}
template<class T>void arrayjson(ostream& o,const T& v){o<<'[';bool first=true;for(auto x:v){if(!first)o<<',';first=false;o<<x;}o<<']';}
void witnessjson(ostream& o,const Answer& a){
 o<<"\"key\":{\"period\":"<<a.key.P<<",\"rank\":"<<a.key.k<<",\"multiplier\":"<<a.key.u<<",\"power\":"<<a.key.e<<",\"shift\":"<<a.key.c<<",\"offsets\":";arrayjson(o,a.key.o);o<<"},\"sigma\":";array<int,83> sig;for(int g=0;g<83;g++)sig[a.q[g]]=g;arrayjson(o,sig);o<<",\"plaintext\":[";bool first=true;for(auto& r:a.pt){if(!first)o<<',';first=false;arrayjson(o,r);}o<<']';
}
int selftest(const char* path){
 Engine en;mt19937 rng(1176001886);ofstream out(path);out<<"{\"status\":\"PASS\",\"rows\":[";
 for(int i=0;i<48;i++){
  int n=5+i%2,A=2+i%2;int T[2][3][2][3][3]{};for(int k=0;k<2;k++)for(int b=0;b<3;b++)for(int o=0;o<2;o++)for(int t=0;t<3;t++){vector<int> pp(n);iota(pp.begin(),pp.end(),0);shuffle(pp.begin(),pp.end(),rng);for(int a=0;a<A;a++)T[k][b][o][t][a]=pp[a];}
  vector<int> sig(n);iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);int ct[3][3],cr[3][3];int kk=rng()%2;for(int b=0;b<3;b++){int oo=rng()%2;for(int t=0;t<3;t++){int a=rng()%A;ct[b][t]=sig[T[kk][b][oo][t][a]];cr[b][t]=rng()%4==0?a:-1;}}
  long count=0,checks=0,pruned=0;
  for(int k=0;k<2;k++)for(int os=0;os<8;os++){
   Dom dom;for(int g=0;g<83;g++)dom[g]=g<n?(Bits(1)<<n)-1:Bits(1)<<g;bool early=false;
   for(int b=0;b<3;b++){int oo=(os>>b)&1;for(int t=0;t<3;t++){Bits allow=0;for(int a=0;a<A;a++)if(cr[b][t]<0||cr[b][t]==a)allow|=Bits(1)<<T[k][b][oo][t][a];dom[ct[b][t]]&=allow;}array<int,83> q;if(!en.match(dom,q)){early=true;pruned++;}}
   vector<int> ss(n);iota(ss.begin(),ss.end(),0);bool possible=false;
   do{bool direct=true;for(int b=0;b<3;b++)for(int t=0;t<3;t++){bool cell=false;for(int a=0;a<A;a++)if((cr[b][t]<0||cr[b][t]==a)&&ss[T[k][b][(os>>b)&1][t][a]]==ct[b][t])cell=true;direct&=cell;}
    bool domains=true;for(int g=0;g<n;g++){int x=(int)(find(ss.begin(),ss.end(),g)-ss.begin());domains&=(bool)(dom[g]&(Bits(1)<<x));}if(direct!=domains)return 10;possible|=direct;count+=direct;checks++;
   }while(next_permutation(ss.begin(),ss.end()));
   array<int,83> q;if(en.match(dom,q)!=possible||(early&&possible))return 11;
  }
  if(i)out<<',';out<<"{\"case\":"<<i<<",\"complete_keyset_size\":"<<count<<",\"all_paid_keys\":"<<checks<<",\"pruned_partial_domains\":"<<pruned<<",\"same_complete_keyset\":true}";
 }
 Dom bad;for(int g=0;g<83;g++)bad[g]=Bits(1)<<g;bad[1]=1;array<int,83> q;if(en.match(bad,q))return 12;out<<"],\"no_injectivity_mutant_caught\":true}\n";return 0;
}

int main(int argc,char** argv){
 if(argc!=3)return 2;if(string(argv[1])=="--selftest")return selftest(argv[2]);ifstream in(argv[1]);Engine en;double seconds;int fd;in>>en.name>>seconds>>fd;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto& o:en.offsets)o=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int& o:en.held.o)in>>o;}if(!in)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();Answer a,last;int n=0;for(auto& r:data)n+=(int)r.size();int lo=0,hi=n;vector<tuple<int,int>> trace;long pn=0;
 if(fd&&!en.supplied){a=en.frontier(data,crib,lo,last);if(a.status==0)hi=lo+1;}
 else {a=en.decode(data,crib);if(a.status==0&&fd)while(hi-lo>1){int h=(hi+lo)/2;Answer r=en.decode(cut(data,h),cut(crib,h));pn+=r.nodes;trace.emplace_back(h,r.status);if(r.status==1){lo=h;last=r;}else if(r.status==0)hi=h;else break;}}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\",\"complete\":"<<(a.status==2?"false":"true")<<",\"seconds\":"<<elapsed<<",\"nodes\":"<<a.nodes<<",\"prefix_nodes\":"<<pn<<",\"global_settings\":"<<a.globals<<",\"solved_horizon\":"<<(a.status==1?n:lo);
 if(a.status==1){out<<",\"exact_reencryption\":true,";witnessjson(out,a);}
 if(a.status==0&&fd){out<<",\"first_death_cell\":";if(hi-lo==1)out<<hi;else out<<"null";out<<",\"first_death_bracket\":["<<lo+1<<','<<hi<<"],\"first_death_trace\":[";bool first=true;for(auto [h,s]:trace){if(!first)out<<',';first=false;out<<"{\"horizon\":"<<h<<",\"status\":\""<<(s==1?"SAT":s==0?"UNSAT":"CAPPED")<<"\"}";}out<<']';if(last.status==1){out<<",\"prefix_witness\":{";witnessjson(out,last);out<<'}';}}
 out<<"}\n";return 0;
}
