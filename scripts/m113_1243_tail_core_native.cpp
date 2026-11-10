// Finite complete Noita reference-field puzzle decoder. No language pruning.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
U mix64(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
const int len[9]={98,102,117,101,136,123,118,119,113};
int off[10];
struct Cell{int b,t,j;};
struct Packet{
 int recipe,variant,code,limit;U first,count,h;vector<int>ct,prot;vector<Cell>cells;array<int,83>base;vector<array<bool,83>>excluded;
 void load(istream&in){
  int np,nd,nh;in>>code>>first>>count>>limit>>np>>nd>>nh;recipe=code%12;variant=code/12;ct.resize(1027);for(int &v:ct)in>>v;prot.resize(np);for(int&v:prot)in>>v;vector<int>hashprot(nh);for(int&v:hashprot)in>>v;
  vector<bool>known(1027,false);for(int j:prot)known[j]=true;
  for(int i=0;i<nd;i++){int b,t;in>>b>>t;cells.push_back({b,t,off[b]+t});}
  for(auto c:cells){array<bool,83>e{};for(int v:{c.t-1,c.t+1})if(v>=0&&v<len[c.b]&&known[off[c.b]+v])e[ct[off[c.b]+v]]=true;excluded.push_back(e);known[c.j]=true;}
  h=mix64(0x1243000000000000ULL+code);for(int j:hashprot){int b=int(upper_bound(off,off+10,j)-off)-1;int t=j-off[b];h=mix64(h^U((b*137+t)*83+ct[j]));}
  iota(base.begin(),base.end(),0);U s=h;for(int j=82;j>0;j--){s=mix64(s);swap(base[j],base[s%(j+1)]);}
 }
 array<int,27> table(U key,int i,U a,U z)const{
  auto c=cells[i];array<int,83>pool{};int n=0;
  if(i==0){for(int v:base)if(!excluded[i][v])pool[n++]=v;array<int,27>out;U rank=key;
   for(int j=0;j<27;j++){int u=rank%n;rank/=n;out[j]=pool[u];for(int k=u+1;k<n;k++)pool[k-1]=pool[k];--n;}if(rank)throw runtime_error("NONINJECTIVE_KEY_RANGE");return out;}
  U q=0;
  switch(recipe){
   case 0:q=a;break;
   case 1:q=(U(c.t/9)<<48)^(a+3*z)^(U(c.b)<<32);break;
   case 2:q=a^(z<<1);break;
   case 3:q=a+z*(i+1);break;
   case 4:q=a*a+z+U(i)*i*i;break;
   case 5:q=a^(z>>7);break;
   case 6:q=i%2?a:z;break;
   case 7:q=a+U(i+1)*(i+1)+27*z;break;
   case 8:q=(a&1)*0x123456789abcdefULL+z;break;
   case 9:q=(a&65535)^(U(c.t/9)<<32)^z;break;
   case 10:q=U(len[c.b])*0x100000001ULL+c.t*137+z;break;
   default:q=a^z^U(1027-i);
  }
  if(variant){switch(variant%6){
   case 1:{int r=(i+c.b+c.t+variant)%63+1;q^=(a<<r)|(a>>(64-r));break;}
   case 2:q+=mix64((a^z)+U(len[c.b]-c.t)*key);break;
   case 3:q^=U(__builtin_popcountll(a^z)&1)*0x7319bdf02468aceULL+c.t/3;break;
   case 4:q+=mix64(U((c.t+1)*len[c.b])^(a&65535)^U(variant*17));break;
   case 5:q^=mix64((a+z)*U(2*i+1));break;
   default:q+=((a&0xffffffffULL)*(z>>32))^key;
  }}
  U s=mix64(h^mix64(key+0x731)^mix64(i+17*c.b+131*c.t)^mix64(q));for(int v=0;v<83;v++)if(!excluded[i][v])pool[n++]=v;
  for(int j=n-1;j>0;j--){s=mix64(s);swap(pool[j],pool[s%(j+1)]);}array<int,27>out;copy(pool.begin(),pool.begin()+27,out.begin());return out;
 }
 void update(U&a,U&z,int p,int g,int i)const{
  auto c=cells[i];
  if(recipe==6){if(i%2)a=mix64(a^g^(p<<9));else z=mix64(z^g^(p<<9));if(c.t==len[c.b]-1)swap(a,z);return;}
  if(recipe==8){a=p==26;z=p!=26?z+1:0;return;}
  if(recipe==9||recipe==11){a^=p;for(int j=0;j<8;j++)a=((a>>1)^((a&1)?0xa001:0))&65535;z+=U(p)*(i+1);return;}
  a=mix64(a^U((p+1)*83+g+i));z=mix64(z+U(p+1)*(i+1)+g);
 }
 int checks()const{return(recipe==3||recipe==11)?2:(recipe==4||recipe==9)?4:0;}
 vector<int> digits(const vector<int>&p)const{
  int n=checks();vector<int>d(n);if(!n)return d;
  if(recipe==3||recipe==11){for(int i=0;i<int(p.size());i++){d[0]=(d[0]+p[i])%27;d[1]=(d[1]+(i+1)*p[i])%27;}return d;}
  if(recipe==4){for(int i=0;i<int(p.size());i++){int f=1;for(int j=0;j<4;j++){d[j]=(d[j]+f*p[i])%27;f=f*(i+1)%27;}}return d;}
  int crc=65535;for(int v:p){crc^=v;for(int j=0;j<8;j++)crc=(crc>>1)^((crc&1)?0xa001:0);}for(int j=0;j<4;j++){d[j]=crc%27;crc/=27;}return d;
 }
 vector<int> inverse(vector<int>p)const{
  auto mod=[](int v){return(v%27+27)%27;};
  if(recipe==2)for(int i=0;i+1<int(p.size());i+=2){int x=p[i],y=p[i+1];p[i]=mod(2*x-y);p[i+1]=mod(y-x);}
  if(recipe==7)for(int i=0;i+2<int(p.size());i+=3){int x=p[i],y=p[i+1],z=p[i+2];p[i]=mod(x-y+z);p[i+1]=mod(y-z);}
  if(recipe==5){int prev=0;for(int&v:p){v=(v+prev)%27;prev=v;}}
  return p;
 }
 int decode(U key,vector<int>&p)const{
  U a=h,z=mix64(h);vector<int>q;int stop=limit?min(limit,int(cells.size())):int(cells.size());
  for(int i=0;i<stop;i++){auto tab=table(key,i,a,z);int g=ct[cells[i].j];auto it=find(tab.begin(),tab.end(),g);if(it==tab.end())return i;int v=int(it-tab.begin());q.push_back(v);update(a,z,v,g,i);}
  if(limit)return -1;int n=checks();vector<int>payload(q.begin(),q.end()-n);if(n){auto d=digits(payload);if(!equal(d.begin(),d.end(),q.end()-n))return int(cells.size());}p=inverse(payload);return -1;
 }
};
int main(int argc,char**argv){
 for(int b=0;b<9;b++)off[b+1]=off[b]+len[b];if(argc<2)return 2;ifstream in(argv[1]);Packet pk;pk.load(in);if(!in)return 3;
 auto start=chrono::steady_clock::now();vector<U>hist(pk.cells.size()+1);vector<pair<U,vector<int>>>legal;vector<uint16_t>deaths;if(argc>2)deaths.reserve(pk.count);U trace=1469598103934665603ULL,visited=0;
 for(U key=pk.first;key<pk.first+pk.count;key++){vector<int>p;int d=pk.decode(key,p);if(argc>2)deaths.push_back(d<0?65535:uint16_t(d));if(d<0)legal.push_back({key,p});else hist[d]++;trace^=key;trace*=1099511628211ULL;trace^=U(d+1);trace*=1099511628211ULL;visited++;}
 if(argc>2){ofstream out(argv[2],ios::binary);out.write(reinterpret_cast<const char*>(deaths.data()),deaths.size()*sizeof(uint16_t));}
 cout<<"{\"visited\":"<<visited<<",\"trace_fnv64\":\""<<trace<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"death_histogram\":[";
 for(size_t i=0;i<hist.size();i++){if(i)cout<<',';cout<<hist[i];}cout<<"],\"legal\":[";
 for(size_t j=0;j<legal.size();j++){if(j)cout<<',';cout<<"{\"key\":"<<legal[j].first<<",\"plaintext\":[";for(size_t i=0;i<legal[j].second.size();i++){if(i)cout<<',';cout<<legal[j].second[i];}cout<<"]}";}cout<<"]}\n";
}
