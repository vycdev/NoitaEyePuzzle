// One-worker crib-free complete seed-domain legality census for puzzle decks.
#include "m69c_989_rng.cpp"
#include <chrono>
#include <cstring>
#include <cmath>
#include <array>
using namespace std;
static constexpr int A=27,N=83;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static int mod(int x,int n){x%=n;return x<0?x+n:x;}
static vector<int> order986(int rule,int n,int a,const int*w){
 vector<int>v(n);iota(v.begin(),v.end(),0);int z=a+w[a%6];
 if(rule==0){vector<int>u;bool seen[14]={};for(int j=0;j<n;j++){int x=(w[(a+1)%6]+j)%n,y=mod(z-x,n);if(x!=y&&!seen[x]&&!seen[y]){u.push_back(x);u.push_back(y);seen[x]=seen[y]=true;}}for(int x=0;x<n;x++)if(!seen[x])u.push_back(x);v=u;}
 if(rule==1)for(int k=0;k<3;k++){
  for(auto m:{pair<int,int>{n-2,1+(a+w[k])%3},pair<int,int>{n-1,1+(a+w[k+3])%4}}){int at=find(v.begin(),v.end(),m.first)-v.begin();v.erase(v.begin()+at);v.insert(v.begin()+(at+m.second)%(n-1),m.first);}
  int x=find(v.begin(),v.end(),n-2)-v.begin(),y=find(v.begin(),v.end(),n-1)-v.begin();if(x>y)swap(x,y);vector<int>u(v.begin()+y+1,v.end());u.insert(u.end(),v.begin()+x,v.begin()+y+1);u.insert(u.end(),v.begin(),v.begin()+x);v=u;
 }
 if(rule==2)sort(v.begin(),v.end(),[&](int x,int y){return array<int,3>{gcd(x+1,z+1),(x+w[(a+1)%6])%n,x}<array<int,3>{gcd(y+1,z+1),(y+w[(a+1)%6])%n,y};});
 if(rule==3)for(int k=0;k<1+z%12;k++){int h=(n+1)/2;vector<int>u;for(int j=0;j<h;j++){u.push_back(v[j]);if(j+h<n)u.push_back(v[j+h]);}v=u;}
 if(rule==4){int m=n+n%2;vector<int>s={0};for(int j=0;j<m-1;j++)s.push_back(1+(z+j)%(m-1));v.clear();for(int i=0;i<m/2;i++){int x=s[i],y=s[m-1-i];if(x<n&&y<n){v.push_back(x);v.push_back(y);}}for(int x=0;x<n;x++)if(find(v.begin(),v.end(),x)==v.end())v.push_back(x);}
 if(rule==5){auto rev=[](int x){int y=0;for(int k=0;k<4;k++)y=(y<<1)|((x>>k)&1);return y;};sort(v.begin(),v.end(),[&](int x,int y){return rev(x^((z+w[0])%16))<rev(y^((z+w[0])%16));});}
 return v;
}
struct Key986 {
 int id,kind;bool rejected=false;bool leading,ready=false,done[27]={};int deck[83],pos[83],read[27],bank[83],outside[56],w[6],pull[27][83],inv[27][83];uint32_t seeds[27];RNG parent;
 Key986(int ID,uint32_t seed,const int* check=nullptr,const RNG* supplied=nullptr):id(ID),kind(ID%6),leading(ID<6),parent(supplied?*supplied:RNG(kind,seed)){
  fill(bank,bank+83,-1);for(int a=0;a<27;a++)bank[read[a]=83*a/27]=a;
  iota(deck,deck+83,0);
  for(int i=82;i>0;i--){int j=parent.below(i+1);swap(deck[i],deck[j]);if(check){for(int t=0;t<(leading?1:4);t++)if(deck[i]==check[t]&&bank[(i-t+83)%83]<0){rejected=true;return;}}}
  if(check)for(int t=0;t<(leading?1:4);t++)if(deck[0]==check[t]&&bank[(83-t)%83]<0){rejected=true;return;}
  int k=0;for(int p=0;p<83;p++){pos[deck[p]]=p;if(bank[p]<0)outside[k++]=p;}
 }
 void init(){if(ready)return;ready=true;if(leading)for(auto&s:seeds)s=parent.next();else for(int&i:w)i=parent.below(27);}
 const int* action(int a){
  if(done[a])return inv[a];init();done[a]=true;int T[83];iota(T,T+83,0);
  if(leading){RNG r(kind,seeds[a]);int x[27],y[56];copy(read,read+27,x);copy(outside,outside+56,y);r.shuffle(x,27);r.shuffle(y,56);for(int i=0;i<27;i++)T[read[i]]=x[i];for(int i=0;i<56;i++)T[outside[i]]=y[i];for(int p=0;p<83;p++)pull[a][p]=T[(p+1)%83];}
  else{for(int group=0;group<2;group++){int n=group?13:14;const int*s=group?outside:read;auto v=order986(kind,n,a,w);for(int i=0;i<6;i+=2)swap(T[s[v[i]]],T[s[v[i+1]]]);}for(int p=0;p<83;p++)pull[a][p]=(T[p]+1)%83;}
  for(int p=0;p<83;p++)inv[a][pull[a][p]]=p;return inv[a];
 }
 int codec(const int*input,int*output,bool decoding){
  int offset=0,depth=0;
  for(int b=0;b<9;b++){
   int d[83],location[83],text[136];copy(deck,deck+83,d);copy(pos,pos+83,location);
   for(int t=0;t<lengths[b];t++){
    int shift=0;if(!leading)for(int j=max(0,t-3);j<t;j++)shift+=text[j]+1;
    int a=input[offset+t];
    if(decoding){int v=bank[location[a]];if(v<0)return depth;a=mod(v-shift,27);output[offset+t]=a;}
    else{int q=read[(a+shift)%27];output[offset+t]=d[q];}
    text[t]=a;depth++;
    if(!leading&&t<3){if(decoding)for(int&v:location)v=(v+82)%83;else rotate(d,d+1,d+83);}
    else{int aa=leading?a:text[t-3];const int* motion=action(aa);if(decoding)for(int&v:location)v=motion[v];else{int nd[83];for(int p=0;p<83;p++)nd[p]=d[pull[aa][p]];copy(nd,nd+83,d);}}
   }offset+=lengths[b];
  }return depth;
 }
};
extern "C" int codec986(int id,uint32_t seed,const int*input,int*out,int decode){Key986 k(id,seed);return k.codec(input,out,decode);}
extern "C" void tables986(int id,uint32_t seed,int*deck,int*actions){Key986 k(id,seed);copy(k.deck,k.deck+83,deck);for(int a=0;a<27;a++){k.action(a);copy(k.pull[a],k.pull[a]+83,actions+a*83);}}
extern "C" uint64_t sweep986(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);
 uint64_t s=begin;
 for(;s<end;s++){
  Key986 k(id,uint32_t(s),input);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}

// Native string-seed adapters. The986 child seeds and complete codec stay unchanged.
struct MenuSeed989 {uint32_t n; uint32_t limbs[64]; int64_t java;};
static const MenuSeed989* menu989=nullptr;
extern "C" void setmenu989(const MenuSeed989* x){menu989=x;}
static RNG parent989(int kind,uint64_t index){
 const auto &m=menu989[index];RNG r(kind,0);
 if(kind==3){
  r.mtinit(19650218U);int i=1,j=0;
  for(int k=0;k<max(624,int(m.n));k++){
   r.mt[i]=(r.mt[i]^((r.mt[i-1]^(r.mt[i-1]>>30))*1664525U))+m.limbs[j]+j;
   if(++i==624){r.mt[0]=r.mt[623];i=1;}if(++j==int(m.n))j=0;
  }
  for(int k=0;k<623;k++){r.mt[i]=(r.mt[i]^((r.mt[i-1]^(r.mt[i-1]>>30))*1566083941U))-i;if(++i==624){r.mt[0]=r.mt[623];i=1;}}
  r.mt[0]=0x80000000U;r.at=624;
 }else r.s=(uint64_t(m.java)^0x5deece66dULL)&((1ULL<<48)-1);
 return r;
}
extern "C" void rngmenu989(int kind,uint64_t index,int n,uint32_t*out){RNG r=parent989(kind,index);for(int i=0;i<n;i++)out[i]=r.next();}
extern "C" void shufflemenu989(int kind,uint64_t index,int*out){RNG r=parent989(kind,index);iota(out,out+83,0);r.shuffle(out,83);}
extern "C" int codecmenu989(int id,uint64_t index,const int* input,int*out,int decode){RNG r=parent989(id%6,index);Key986 k(id,0,nullptr,&r);return k.codec(input,out,decode);}
extern "C" void tablesmenu989(int id,uint64_t index,int*deck,int*actions){RNG r=parent989(id%6,index);Key986 k(id,0,nullptr,&r);copy(k.deck,k.deck+83,deck);for(int a=0;a<27;a++){k.action(a);copy(k.pull[a],k.pull[a]+83,actions+a*83);}}
extern "C" uint64_t sweepmenu989(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);uint64_t s=begin;
 for(;s<end;s++){
  RNG r=parent989(id%6,s);Key986 k(id,0,input,&r);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%4096==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
