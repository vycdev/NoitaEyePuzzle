// Numeric seed enumeration only. Source-derived RNGs: see accompanying report.
// Noita seed routines: derived from scripts/noita_native_rng.py (MIT attribution there).
// LuaJIT Tausworthe routines: Copyright (C) 2005-2026 Mike Pall, MIT.
#include <algorithm>
#include <array>
#include <atomic>
#include <bit>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <mutex>
#include <numeric>
#include <random>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>
using u8=uint8_t; using u32=uint32_t; using u64=uint64_t;
constexpr int N=83, MAXA=30;
using P=std::array<u8,N>;
u32 pmstep(u32 s){u32 r=u64(s)*16807%2147483647;return r?r:2147483647;}
u32 mix(u32 a,u32 b,u32 c){a=(a-b-c)^(c>>13);b=(b-a-c)^(a<<8);c=(c-a-b)^(b>>13);a=(a-b-c)^(c>>12);b=(b-a-c)^(a<<16);c=(c-a-b)^(b>>5);a=(a-b-c)^(c>>3);b=(b-a-c)^(a<<10);return (c-a-b)^(b>>15);}
u32 seedmap(u32 g){static const u32 dd[32]={0,4,6,25,12,39,52,9,21,64,78,92,104,118,18,32,44};u32 t=g+(g<0x80000000u)+(g==0),i=g/252645135,r=g%252645135;t-=i;t+=(r<dd[i] && u32(g-0xc3c3c3c7u)>=58);t+=(g>0x80000000u);return (t>>1)+(g==0xffffffffu);}
u32 nseed(u32 s,int x,int y){u32 z=s^0x93262e6f;double ax=x+int(z&4095),ay=y+int((z>>12)&4095);u32 e=u32(int64_t(ax*134217727.0));double f=(std::abs(ay)<102400 && std::abs(ax)>1)?(ay*3483.328+double(e))*ay:ay*134217727.0;u32 v=seedmap(mix(e,u32(int64_t(f)),s));for(int i=0;i<1+int(s&3);++i)v=pmstep(v);return v;}
struct MT{
 u32 s[624]; int i=624;
 void seed(u32 z){s[0]=z;for(int j=1;j<624;++j)s[j]=1812433253u*(s[j-1]^(s[j-1]>>30))+j;i=624;}
 void arrayseed(const u32*key,int len){seed(19650218);int j=0,k=1;for(int c=std::max(624,len);c;--c){s[k]=(s[k]^((s[k-1]^(s[k-1]>>30))*1664525u))+key[j]+j;if(++k>=624){s[0]=s[623];k=1;}if(++j>=len)j=0;}for(int c=623;c;--c){s[k]=(s[k]^((s[k-1]^(s[k-1]>>30))*1566083941u))-k;if(++k>=624){s[0]=s[623];k=1;}}s[0]=0x80000000u;i=624;}
 u32 next(){if(i>=624){for(int j=0;j<624;++j){u32 y=(s[j]&0x80000000u)|(s[(j+1)%624]&0x7fffffffu);s[j]=s[(j+397)%624]^(y>>1)^((y&1)?0x9908b0dfu:0);}i=0;}u32 y=s[i++];y^=y>>11;y^=(y<<7)&0x9d2c5680u;y^=(y<<15)&0xefc60000u;y^=y>>18;return y;}
};
// K=0 MSVC rand modulo;1 Lua5.1 Windows;2 MT/MSVC modulo-rejection;
// 3 CPython int seed + high-bit rejection;4 LuaJIT numeric seed;5 Noita native.
template<int K>struct RNG{
 u32 state;MT mt;u64 lj[4];int x,y;
 RNG(u32 seed,int xx=0,int yy=0):x(xx),y(yy){
  if constexpr(K==0 || K==1)state=seed;
  if constexpr(K==2 || K==6)mt.seed(seed);
  if constexpr(K==3)mt.arrayseed(&seed,1);
  if constexpr(K==4){double d=seed;u32 r=0x11090601;for(int j=0;j<4;++j){u64 bits;d=d*3.14159265358979323846+2.7182818284590452354;std::memcpy(&bits,&d,8);u32 m=1u<<(r&255);r>>=8;if(bits<m)bits+=m;lj[j]=bits;}for(int j=0;j<10;++j)ljnext();}
  if constexpr(K==5)state=nseed(seed,x,y);
 }
 u64 ljnext(){u64 r=0,z;z=lj[0];z=((z<<31)^z)>>(63-18)^((z&(~u64(0)<<(64-63)))<<18);r^=z;lj[0]=z;z=lj[1];z=((z<<19)^z)>>(58-28)^((z&(~u64(0)<<(64-58)))<<28);r^=z;lj[1]=z;z=lj[2];z=((z<<24)^z)>>(55-7)^((z&(~u64(0)<<(64-55)))<<7);r^=z;lj[2]=z;z=lj[3];z=((z<<21)^z)>>(47-8)^((z&(~u64(0)<<(64-47)))<<8);r^=z;lj[3]=z;return r;}
 u32 raw(){if constexpr(K==0 || K==1){state=state*214013+2531011;return (state>>16)&32767;}if constexpr(K==2 || K==3 || K==6)return mt.next();if constexpr(K==5){state=pmstep(state);return state;}return u32(ljnext());}
 int below(int n){
  if constexpr(K==0)return raw()%n;
  if constexpr(K==1)return int(double(raw()%32767)/32767.0*n);
  if constexpr(K==2){if(n==1)return 0;for(;;){u32 r=raw();if(r/u32(n)<0xffffffffu/u32(n)||0xffffffffu%u32(n)==u32(n-1))return r%n;}}
  if constexpr(K==3){int bits=32-std::countl_zero(u32(n));u32 r;do{r=raw()>>(32-bits);}while(r>=u32(n));return int(r);}
  if constexpr(K==4)return int(double(ljnext()&0x000fffffffffffffull)*0x1p-52*n);
  if constexpr(K==5)return -int(double(n)*(double(raw())*-4.656612875e-10));
  if constexpr(K==6){u64 prod=u64(raw())*n;u32 rem=u32(prod);if(rem<u32(n)){u32 threshold=u32(0-u32(n))%u32(n);while(rem<threshold){prod=u64(raw())*n;rem=u32(prod);}}return int(prod>>32);}
 }
};
// 0 normal: MT forward MSVC std::shuffle, others descending FY.
// 1 descending FY (MT uniform_int_distribution equivalent), 2 Sattolo,
// 3 skip final i=1 swap, 4 naive full-range swap, 5 removal sampler.
template<int K>void shuffle(u8*p,int n,RNG<K>&r,int variant){
 if(variant==5){u8 out[N];int m=n;for(int i=0;i<n;++i){int j=r.below(m);out[i]=p[j];std::memmove(p+j,p+j+1,m-j-1);--m;}std::memcpy(p,out,n);return;}
 if(variant==4){for(int i=n-1;i>=0;--i)std::swap(p[i],p[r.below(n)]);return;}
 if(variant==0 && K==2){for(int i=1;i<n;++i)std::swap(p[i],p[r.below(i+1)]);return;}
 for(int i=n-1;i>=(variant==3?2:1);--i)std::swap(p[i],p[r.below(variant==2?i:i+1)]);
}
P ident(){P p;std::iota(p.begin(),p.end(),0);return p;}
P inv(const P&p){P q;for(int j=0;j<N;++j)q[p[j]]=j;return q;}
struct Action{P q,iv;u32 letters=0;};
struct Bank{int id=0,alphabet=27,fam=0;std::vector<Action> actions;std::array<u32,N> mask{};std::array<int,N> direct{};bool injective=false;};
void finish(Bank&b){b.mask.fill(0);b.direct.fill(-1);for(int a=0;a<(int)b.actions.size();++a){auto&q=b.actions[a];q.iv=inv(q.q);b.mask[q.q[0]]|=1u<<a;}b.injective=true;for(int p=0;p<N;++p){u32 m=b.mask[p];if(m && (m&(m-1)))b.injective=false;else if(m)b.direct[p]=std::countr_zero(m);}}
void add(Bank&b,const P&q,int a){for(auto&v:b.actions)if(v.q==q){v.letters|=1u<<a;return;}b.actions.push_back({q,{},1u<<a});}
struct Key{P deck;Bank bank;std::array<int,MAXA> read{},cls{};P classq[3],classiv[3];int fam=0,A=27;};
template<int K>Key makekey(RNG<K>&r,int variant,int fam,int A,int partition=0){
 Key k;k.deck=ident();shuffle(k.deck.data(),N,r,variant);k.fam=fam;k.A=A;k.bank.alphabet=A;k.bank.fam=fam;
 if(fam==0 || fam==4){ // constrained/unconstrained XGAK
  P sites=ident();if(fam==0)shuffle(sites.data()+1,N-1,r,variant);
  for(int a=0;a<A;++a){P q=ident();shuffle(q.data(),N,r,variant);if(fam==0){int p=std::find(q.begin(),q.end(),sites[a+1])-q.begin();std::swap(q[0],q[p]);}add(k.bank,q,a);}finish(k.bank);
 }else if(fam==1){ // three shuffles, then unique read positions
  for(int c=0;c<3;++c){k.classq[c]=ident();shuffle(k.classq[c].data(),N,r,variant);k.classiv[c]=inv(k.classq[c]);}
  P sites=ident();shuffle(sites.data(),N,r,variant);
  const std::string green="MGICRTK", blue="ABDEFHJLNOPQ";
  for(int a=0;a<A;++a){k.read[a]=sites[a];if(partition==4)k.cls[a]=r.below(3);else if(partition==0)k.cls[a]=a%3;else if(partition==1)k.cls[a]=a/(A/3);else{char ch=a<26?'A'+a:' ';k.cls[a]=green.find(ch)!=std::string::npos?0:(blue.find(ch)!=std::string::npos?1:2);if(partition==3&&ch=='Q')k.cls[a]=2;}}
 }else if(fam==2){ // in42 cut-conjugate, injective cut depths from shuffled 83 sites
  P cuts=ident();shuffle(cuts.data(),N,r,variant);P h;int j=0;for(int i=0;i<41;++i){h[j++]=42+i;h[j++]=i;}h[82]=41;
  for(int a=0;a<A;++a){P q;int d=cuts[a];for(int p=0;p<N;++p)q[p]=(h[(p+d)%N]+N-d)%N;add(k.bank,q,a);}finish(k.bank);
 }
 return k;
}
std::vector<Bank> magic;
std::vector<std::vector<uint16_t>> tripleindex;
void loadbanks(const std::string&file){std::ifstream f(file,std::ios::binary);int n;f.read((char*)&n,4);for(int i=0;i<n;++i){Bank b;int ac;f.read((char*)&b.id,4);f.read((char*)&b.alphabet,4);f.read((char*)&ac,4);for(int j=0;j<ac;++j){Action a;f.read((char*)&a.letters,4);f.read((char*)a.q.data(),N);b.actions.push_back(a);}finish(b);magic.push_back(b);}if(!f)throw std::runtime_error("bank input");}
int triple(int a,int b,int c){return a+N*b+N*N*c;}
void buildindex(const std::string&file){tripleindex.resize(N*N*N);std::vector<int>seen(N*N*N,-1);u64 entries=0;for(int bi=0;bi<(int)magic.size();++bi){const Bank&b=magic[bi];for(const auto&a:b.actions)for(const auto&bb:b.actions)for(const auto&c:b.actions){int t=triple(a.q[0],a.q[bb.q[0]],a.q[bb.q[c.q[0]]]);if(seen[t]!=bi){seen[t]=bi;tripleindex[t].push_back(uint16_t(bi));++entries;}}}std::ofstream f(file,std::ios::binary);for(const auto&list:tripleindex){u32 n=u32(list.size());f.write((char*)&n,4);f.write((char*)list.data(),2*n);}std::cout<<"triple index entries="<<entries<<std::endl;}
void readindex(const std::string&file){tripleindex.resize(N*N*N);std::ifstream f(file,std::ios::binary);for(auto&list:tripleindex){u32 n;f.read((char*)&n,4);list.resize(n);f.read((char*)list.data(),2*n);}if(!f)throw std::runtime_error("triple index input");}
struct Packet{std::vector<std::vector<u8>> wire;std::vector<int> filter;};
Packet loadpacket(const std::string&file){std::ifstream f(file);Packet p;int n;f>>n;for(int j=0;j<n;++j){int l,k;f>>l>>k;p.filter.push_back(k);std::vector<u8>w(l);for(auto&x:w){int v;f>>v;x=v;}p.wire.push_back(w);}if(!f)throw std::runtime_error("packet input");return p;}
struct Decode{int matched=0;bool cap=false;bool fallback=false;u64 paths=1;std::vector<int>text;};
struct PermHash{size_t operator()(const P&p)const{u64 h=1469598103934665603ull;for(u8 x:p)h=(h^x)*1099511628211ull;return size_t(h);}};
Decode merged_filter(const P&pos,const Bank&b,const std::vector<u8>&wire,int count,int timing){
 Decode d;d.fallback=true;int off=0;if(timing){if(pos[wire[0]]!=0)return d;off=1;d.matched=1;}
 std::vector<P>states{pos};u64 nodes=0;auto end=std::chrono::steady_clock::now()+std::chrono::seconds(2);
 for(int t=off;t<count;++t){std::vector<P>next;std::unordered_set<P,PermHash>seen;
  for(const auto&s:states){u32 m=b.mask[s[wire[t]]];while(m){int a=std::countr_zero(m);m&=m-1;P q;for(int j=0;j<N;++j)q[j]=b.actions[a].iv[s[j]];if(seen.insert(q).second)next.push_back(q);if(++nodes>2000000||next.size()>100000||((nodes&1023)==0&&std::chrono::steady_clock::now()>end)){d.cap=true;return d;}}}
  if(next.empty())return d;states.swap(next);d.matched=t+1;
 }return d;
}
Decode filterbank(const P&pos,const Bank&b,const std::vector<u8>&wire,int count,int timing){
 Decode d;int off=0;if(timing){if(pos[wire[0]]!=0)return d;off=1;d.matched=1;}
 u8 history[512];int nodes=0;bool cap=false;
 auto search=[&](auto&&self,int t)->bool{
  if(t==count)return true;
  int p=pos[wire[t]];for(int j=off;j<t;++j)p=b.actions[history[j]].iv[p];
  u32 m=b.mask[p];if(!m)return false;d.matched=std::max(d.matched,t+1);
  while(m){int a=std::countr_zero(m);m&=m-1;if(++nodes>4096){cap=true;return false;}history[t]=a;if(self(self,t+1))return true;if(cap)return false;}return false;
 };
 bool ok=search(search,off);d.cap=cap;if(ok)d.matched=count;
#ifdef RESOLVE_AMBIGUITY
 if(cap)return merged_filter(pos,b,wire,count,timing);
#endif
 return d;
}
// Equivalent gather histories act on original label positions. Unique stepping
// needs only the queried card, not 83-card updates. Ambiguous distinct actions
// retain a frontier; aliases of an identical action share one state.
Decode decodebank(const P&deck,const Bank&b,const std::vector<u8>&wire,int count,int timing=0,int cap=256){
 P pos=inv(deck);Decode out;int off=0;if(timing){if(wire.empty()||deck[0]!=wire[0])return out;off=1;out.matched=1;}
 struct Path{std::vector<u8>acts;u64 ways=1;};std::vector<Path> paths(1);
 for(int t=off;t<count;++t){std::vector<Path> next;
  for(const auto&s:paths){int p=pos[wire[t]];for(u8 a:s.acts)p=b.actions[a].iv[p];u32 m=b.mask[p];while(m){int a=std::countr_zero(m);m&=m-1;Path v=s;v.acts.push_back(a);u64 factor=std::popcount(b.actions[a].letters);v.ways=v.ways>UINT64_MAX/factor?UINT64_MAX:v.ways*factor;next.push_back(std::move(v));if((int)next.size()>cap){out.cap=true;return out;}}}
  if(next.empty())break;paths.swap(next);out.matched=t+1;
 }
 if(!paths.empty()){out.paths=0;for(auto&s:paths){out.paths=UINT64_MAX-out.paths<s.ways?UINT64_MAX:out.paths+s.ways;}for(u8 a:paths[0].acts)out.text.push_back(std::countr_zero(b.actions[a].letters));}
 return out;
}
Decode decodeclass(const Key&k,const std::vector<u8>&w,int count){P pos=inv(k.deck);Decode d;std::vector<int>history;std::array<int,N>letter;letter.fill(-1);for(int a=0;a<k.A;++a)letter[k.read[a]]=a;
 for(int t=0;t<count;++t){int p=pos[w[t]];for(int c:history)p=k.classiv[c][p];int a=letter[p];if(a<0)break;d.text.push_back(a);history.push_back(k.cls[a]);++d.matched;}return d;}
std::vector<u8> encode(const Key&k,const std::vector<int>&pt,int timing){P deck=k.deck;std::vector<u8>out;for(int a:pt){if(k.fam==1){out.push_back(deck[k.read[a]]);P d;for(int j=0;j<N;++j)d[j]=deck[k.classq[k.cls[a]][j]];deck=d;}else{const Action*chosen=nullptr;for(auto&ac:k.bank.actions)if(ac.letters&(1u<<a)){chosen=&ac;break;}assert(chosen);if(timing)out.push_back(deck[0]);P d;for(int j=0;j<N;++j)d[j]=deck[chosen->q[j]];deck=d;if(!timing)out.push_back(deck[0]);}}return out;}
std::mutex output_mutex;
void printdecode(std::ostream&f,const Decode&d){f<<"{\"matched\":"<<d.matched<<",\"cap\":"<<(d.cap?"true":"false")<<",\"paths\":"<<d.paths<<",\"text\":[";for(int i=0;i<(int)d.text.size();++i){if(i)f<<',';f<<d.text[i];}f<<"]}";}
struct Options{int kind=0,variant=0,fam=0,A=30,timing=0,partition=0,threads=16,x=0,y=0,frame=0;u32 lo=0,hi=0;int seconds=600;std::string packet,banks,out,seedfile,index;};
template<int K>int calibrate(Options o){
 std::mt19937 control(20261024);u64 fixtures=0,found=0,unique=0,capfixtures=0,fullround=0;std::ofstream rows(o.out+".rows.csv");rows<<"family,bank,alphabet,variant,timing,partition,plant,survivors,plant_retained,capped\n";
 auto begin=std::chrono::steady_clock::now();auto end=begin+std::chrono::seconds(o.seconds);
 auto one=[&](int fam,const Bank*bank,int A,int variant,int timing,int partition){
  if(std::chrono::steady_clock::now()>end)throw std::runtime_error("calibration timeout");
  u32 plant=control()%64;RNG<K>r(plant,o.x,o.y);Key key;
  if(fam==3){key.fam=3;key.A=A;key.deck=ident();shuffle(key.deck.data(),N,r,variant);key.bank=*bank;}else key=makekey(r,variant,fam,A,partition);
  int lens[]={98,102,117,101,136,123,118,119,113};std::vector<std::vector<int>>plain(9);for(int j=0;j<9;++j)for(int i=0;i<lens[j]-(o.frame?0:15);++i)plain[j].push_back(control()%A);
  for(int j:{1,2})std::copy(plain[0].begin(),plain[0].begin()+(o.frame?24:9),plain[j].begin());for(int j:{7,8})std::copy(plain[6].begin(),plain[6].begin()+(o.frame?20:5),plain[j].begin());
  std::vector<std::vector<u8>>wire;for(auto&pt:plain)wire.push_back(encode(key,pt,timing));
  bool planted=false,iscap=false;int survivors=0;
  for(u32 s=0;s<64;++s){RNG<K>rr(s,o.x,o.y);Key candidate;if(fam==3){candidate.fam=3;candidate.deck=ident();shuffle(candidate.deck.data(),N,rr,variant);candidate.bank=*bank;}else candidate=makekey(rr,variant,fam,A,partition);
   P pos=inv(candidate.deck);bool ok=true;
   for(int j:{0,1,2,6,7,8}){int n=(j<3?24:20)+(o.frame?15:0);Decode d=fam==1?decodeclass(candidate,wire[j],n):filterbank(pos,candidate.bank,wire[j],n,timing);if(d.cap){iscap=true;ok=false;break;}if(d.matched<n){ok=false;break;}}
   if(ok){++survivors;if(s==plant)planted=true;}
  }
  // Physical deck encoder against the independent position-history filter on all 9 full messages.
  P pos=inv(key.deck);bool fullok=true;
  for(int j=0;j<9;++j){Decode d=fam==1?decodeclass(key,wire[j],int(wire[j].size())):filterbank(pos,key.bank,wire[j],int(wire[j].size()),timing);if(d.cap){iscap=true;fullok=false;break;}if(d.matched!=(int)wire[j].size())throw std::runtime_error("plant full decoding failed");}
  if(fullok)fullround+=9;++fixtures;found+=planted;unique+=(planted&&survivors==1);capfixtures+=iscap;
  rows<<fam<<','<<(bank?bank->id:-1)<<','<<A<<','<<variant<<','<<timing<<','<<partition<<','<<plant<<','<<survivors<<','<<planted<<','<<iscap<<'\n';
  if(!planted && !iscap)throw std::runtime_error("planted seed missing");
 };
 if(o.partition==4){for(int v=0;v<6;++v)for(int A:{27,30})one(1,nullptr,A,v,0,4);}
 else{for(int v=0;v<6;++v)for(int A:{27,30})for(int fam:{0,1,2,4})for(int timing=0;timing<(fam==1?1:2);++timing)for(int partition=0;partition<(fam==1?4:1);++partition)one(fam,nullptr,A,v,timing,partition);
 for(const Bank&b:magic)for(int t=0;t<2;++t)one(3,&b,b.alphabet,0,t,0);}
 double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();std::ofstream f(o.out+".json");f<<"{\"kind\":"<<K<<",\"fixtures\":"<<fixtures<<",\"planted_seed_recovered\":"<<found<<",\"unique_seed_recovered\":"<<unique<<",\"capped_fixtures\":"<<capfixtures<<",\"full_message_roundtrips\":"<<fullround<<",\"seed_domain\":64,\"seconds\":"<<elapsed<<",\"timeout_seconds\":"<<o.seconds<<"}\n";std::cout<<"calibration "<<K<<" fixtures="<<fixtures<<" recovered="<<found<<" unique="<<unique<<" caps="<<capfixtures<<" s="<<elapsed<<std::endl;return 0;
}
template<int K>int sweep(Options o){
 Packet packet=loadpacket(o.packet);std::vector<u32>seeds;if(!o.seedfile.empty()){std::ifstream f(o.seedfile);u64 s;while(f>>s)seeds.push_back(u32(s));}
 u64 total=seeds.empty()?u64(o.hi)-o.lo:seeds.size();std::atomic<u64>next{0},done{0},trials{0},hits{0},caps{0},complete{0},fallbacks{0};std::atomic<int>longest{0};std::ofstream hitfile(o.out+".hits.jsonl"),fallbackfile(o.out+".fallbacks.jsonl");
 auto begin=std::chrono::steady_clock::now();auto end=begin+std::chrono::seconds(o.seconds);std::atomic<bool>expired{false};
 auto worker=[&](){for(;;){u64 start=next.fetch_add(128);if(start>=total)break;if(std::chrono::steady_clock::now()>=end){expired=true;break;}u64 stop=std::min(start+128,total);for(u64 z=start;z<stop;++z){u32 seed=seeds.empty()?u32(o.lo+z):seeds[z];RNG<K>r(seed,o.x,o.y);Key key;
   if(o.fam==3){key.deck=ident();shuffle(key.deck.data(),N,r,o.variant);key.fam=3;}else key=makekey(r,o.variant,o.fam,o.A,o.partition);
   P initialpos=inv(key.deck);int banks=o.fam==3?(int)magic.size():1;trials+=banks;
   const std::vector<uint16_t>*indexed=nullptr;std::vector<uint16_t>empty;
   if(o.fam==3&&!tripleindex.empty()){int off=o.timing?1:0;if(o.timing&&initialpos[packet.wire[0][0]]!=0)indexed=&empty;else indexed=&tripleindex[triple(initialpos[packet.wire[0][off]],initialpos[packet.wire[0][off+1]],initialpos[packet.wire[0][off+2]])];}
   int candidates=indexed?int(indexed->size()):banks;
   for(int bb=0;bb<candidates;++bb){int b=indexed?(*indexed)[bb]:bb;const Bank&bank=o.fam==3?magic[b]:key.bank;int A=o.fam==3?bank.alphabet:o.A;bool ok=true,iscap=false;int m0=0;
    for(int j=0;j<(int)packet.wire.size();++j){int n=packet.filter[j];if(n==0)continue;Decode d=o.fam==1?decodeclass(key,packet.wire[j],n):filterbank(initialpos,bank,packet.wire[j],n,o.timing);if(j==0)m0=d.matched;if(d.fallback){++fallbacks;std::lock_guard<std::mutex>lock(output_mutex);fallbackfile<<"{\"seed\":"<<seed<<",\"bank\":"<<(o.fam==3?bank.id:0)<<",\"message\":"<<j<<",\"matched\":"<<d.matched<<",\"cap\":"<<(d.cap?"true":"false")<<"}"<<std::endl;}if(d.cap){iscap=true;break;}if(d.matched<n){ok=false;break;}}
    if(m0>longest){int old=longest;while(m0>old&&!longest.compare_exchange_weak(old,m0)){};}
    if(iscap){++caps;continue;}if(!ok)continue;++hits;
    std::lock_guard<std::mutex>lock(output_mutex);hitfile<<"{\"seed\":"<<seed<<",\"bank\":"<<(o.fam==3?bank.id:0)<<",\"alphabet\":"<<A<<",\"outputs\":[";bool full=true;
    for(int j=0;j<(int)packet.wire.size();++j){Decode d=o.fam==1?decodeclass(key,packet.wire[j],int(packet.wire[j].size())):decodebank(key.deck,bank,packet.wire[j],int(packet.wire[j].size()),o.timing,4096);if(j)hitfile<<',';printdecode(hitfile,d);if(d.cap||d.matched<(int)packet.wire[j].size())full=false;}
    if(full)++complete;hitfile<<"]}"<<std::endl;
   }++done;
  }};};
 std::vector<std::thread>ts;for(int t=0;t<o.threads;++t)ts.emplace_back(worker);for(auto&t:ts)t.join();double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();
 std::ofstream f(o.out+".json");f<<"{\"kind\":"<<K<<",\"variant\":"<<o.variant<<",\"family\":"<<o.fam<<",\"alphabet\":"<<o.A<<",\"timing\":"<<o.timing<<",\"partition\":"<<o.partition<<",\"x\":"<<o.x<<",\"y\":"<<o.y<<",\"lo\":"<<o.lo<<",\"hi\":"<<o.hi<<",\"requested_seeds\":"<<total<<",\"completed_seeds\":"<<done<<",\"seed_bank_trials\":"<<trials<<",\"opening_survivors\":"<<hits<<",\"opening_caps\":"<<caps<<",\"all_message_decoders\":"<<complete<<",\"longest_first_opening\":"<<longest<<",\"seconds\":"<<elapsed<<",\"seeds_per_second\":"<<done/elapsed<<",\"timeout_seconds\":"<<o.seconds<<",\"expired\":"<<(expired?"true":"false")<<",\"threads\":"<<o.threads<<",\"contiguous_coverage\":"<<(!expired?"true":"false")<<"}\n";
 std::cout<<o.out<<" seeds="<<done<<" trials="<<trials<<" hits="<<hits<<" caps="<<caps<<" s="<<elapsed<<std::endl;return 0;
}
template<int K>void vectors(u32 seed,int variant,int x=0,int y=0){RNG<K>r(seed,x,y);P d=ident();shuffle(d.data(),N,r,variant);std::cout<<"[";for(int i=0;i<N;++i){if(i)std::cout<<',';std::cout<<int(d[i]);}std::cout<<"]\n";}
template<template<int>class UNUSED>void dummy();
int dispatch(Options o,bool cal=false){
#define DO(K) case K:return cal?calibrate<K>(o):sweep<K>(o)
 switch(o.kind){DO(0);DO(1);DO(2);DO(3);DO(4);DO(5);DO(6);}return 2;
#undef DO
}
int main(int argc,char**argv){try{
 if(argc<2)return 2;std::string mode=argv[1];
 if(mode=="vectors"){int k=std::stoi(argv[2]);u32 s=std::stoul(argv[3]);int v=std::stoi(argv[4]);switch(k){case 0:vectors<0>(s,v);break;case 1:vectors<1>(s,v);break;case 2:vectors<2>(s,v);break;case 3:vectors<3>(s,v);break;case 4:vectors<4>(s,v);break;case 5:vectors<5>(s,v,argc>5?std::stoi(argv[5]):0,argc>6?std::stoi(argv[6]):0);break;case 6:vectors<6>(s,v);break;}return 0;}
 if(mode=="selftest"){
  RNG<0>m(1792);int expected[]={5890,1279,19497,1207,11420,3377,15317,29489,9716,23323};for(int e:expected)assert(m.raw()==e);
  MT mt;u32 key[]={0x123,0x234,0x345,0x456};mt.arrayseed(key,4);u32 ev[]={1067595299,955945823,477289528,4107218783,4228976476};for(u32 e:ev)assert(mt.next()==e);
  RNG<4>lj(0);u64 lv[]={0xa0d277570a345b8cull,0x764a296c5d4aa64full,0x51220704070adeaaull,0x2a2717b5a7b7b927ull};for(int j=0;j<4;++j)assert(lj.lj[j]==lv[j]);
  assert(nseed(1,0,0)==275022572);assert(nseed(12345,42,-7)==1174086813);assert(nseed(123456789,7680,14336)==526979861);
  for(u32 seed:{0u,1u,42u,1234567u,0xffffffffu}){RNG<2>r(seed);std::mt19937 oracle(seed);for(int i=0;i<2000;++i)assert(r.raw()==oracle());RNG<2>s(seed);P deck=ident();shuffle(deck.data(),N,s,0);P expected=ident();std::mt19937 oracle2(seed);std::shuffle(expected.begin(),expected.end(),oracle2);assert(deck==expected);RNG<2>r2(seed);std::mt19937 oracle3(seed);std::_Rng_from_urng<int,std::mt19937>adapt(oracle3);for(int n=2;n<1000;++n)assert(r2.below(n)==adapt(n));RNG<6>r6(seed);std::mt19937 oracle6(seed);for(int n=1;n<1000;++n)assert(r6.below(n)==std::uniform_int_distribution<int>(0,n-1)(oracle6));}
  std::cout<<"published MSVC/MT/LuaJIT states, native states, STL runtime comparisons PASS\n";return 0;
 }
 Options o;
 for(int i=2;i<argc;i+=2){
  std::string a=argv[i],v=argv[i+1];
  if(a=="--kind")o.kind=std::stoi(v);
  else if(a=="--variant")o.variant=std::stoi(v);
  else if(a=="--family")o.fam=std::stoi(v);
  else if(a=="--alphabet")o.A=std::stoi(v);
  else if(a=="--timing")o.timing=std::stoi(v);
  else if(a=="--partition")o.partition=std::stoi(v);
  else if(a=="--threads")o.threads=std::stoi(v);
  else if(a=="--lo")o.lo=std::stoul(v);
  else if(a=="--hi")o.hi=std::stoul(v);
  else if(a=="--seconds")o.seconds=std::stoi(v);
  else if(a=="--packet")o.packet=v;
  else if(a=="--banks")o.banks=v;
  else if(a=="--index")o.index=v;
  else if(a=="--out")o.out=v;
  else if(a=="--seeds")o.seedfile=v;
  else if(a=="--x")o.x=std::stoi(v);
  else if(a=="--y")o.y=std::stoi(v);
  else if(a=="--frame")o.frame=std::stoi(v);
  else throw std::runtime_error("argument "+a);
 }
 if(!o.banks.empty())loadbanks(o.banks);if(mode=="index"){buildindex(o.out);return 0;}if(!o.index.empty())readindex(o.index);return dispatch(o,mode=="calibrate");
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 3;}}
