// Step939 generalized owned copy of936: exact enumeration, all six short rules.
// No language or EQ bookkeeping. Exact fixed body-order rejection only.
// B2 ciphertext-only exact legality filter and finite reduced-word enumeration.
// Single-threaded. No raw-input loading, language generation or answer access.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <chrono>
#include <cstring>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;
static const int lens[9]={98,102,117,101,136,123,118,119,113};
static int offs[9],col[720][6],route[720][83],iroute[720][83],invs[83];
static int bank[83],reads[30],alpha=0;
static vector<unsigned char> motion;
static double limit898=1e100;
static inline int mod83(int x){x%=83;return x<0?x+83:x;}
static const unsigned char* moves(int a,int x,int y){return &motion[((a*alpha+x)*alpha+y)*83];}
extern "C" void init898(int A){
 alpha=A;offs[0]=0;for(int b=1;b<9;b++)offs[b]=offs[b-1]+lens[b-1];
 fill(bank,bank+83,-1);for(int a=0;a<A;a++)bank[reads[a]=83*a/A]=a;
 vector<int> outside;for(int p=0;p<83;p++)if(bank[p]<0)outside.push_back(p);
 array<int,6> cs={0,1,2,3,4,5};int r=0;
 do{copy(cs.begin(),cs.end(),col[r]);int t=0;for(int c:cs)for(int x=c;x<83;x+=6){route[r][t]=x;iroute[r][x]=t;t++;}r++;}while(next_permutation(cs.begin(),cs.end()));
 for(int x=1;x<83;x++)for(int y=1;y<83;y++)if(x*y%83==1)invs[x]=y;
 motion.resize(A*A*A*83);
 for(int a=0;a<A;a++)for(int x=0;x<A;x++)for(int y=0;y<A;y++){
  int T[83];iota(T,T+83,0);
  for(int n:{14,13}){
   bool used[14]={};int pairs=0;
   for(int j=0;j<n&&pairs<3;j++){int u=(y+j)%n,v=mod83(0);v=(a+x-u)%n;if(v<0)v+=n;if(u==v||used[u]||used[v])continue;
    int p=n==14?reads[u]:outside[u],q=n==14?reads[v]:outside[v];swap(T[p],T[q]);used[u]=used[v]=true;pairs++;
   }
  }
  auto ptr=&motion[((a*A+x)*A+y)*83];for(int p=0;p<83;p++)ptr[p]=T[(p+82)%83];
 }
}

static int rule923=2, selected932=0;
static vector<int> order923(int n,int a,const int*w){
 vector<int> v(n);iota(v.begin(),v.end(),0);int z=a+w[a%6];
 if(rule923==0)sort(v.begin(),v.end(),[&](int i,int j){return array<int,3>{gcd(i+1,z+1),(i+w[(a+1)%6])%n,i}<array<int,3>{gcd(j+1,z+1),(j+w[(a+1)%6])%n,j};});
 if(rule923==1){for(int rep=0;rep<1+z%12;rep++){vector<int> u;int h=(n+1)/2;for(int j=0;j<h;j++){u.push_back(v[j]);if(j+h<n)u.push_back(v[j+h]);}v=u;}}
 if(rule923==2){for(int k=0;k<3;k++){
  for(auto md:{pair<int,int>{n-2,1+(a+w[k])%3},pair<int,int>{n-1,1+(a+w[k+3])%4}}){int at=find(v.begin(),v.end(),md.first)-v.begin();v.erase(v.begin()+at);int p=(at+md.second)%(n-1);v.insert(v.begin()+p,md.first);}
  int x=find(v.begin(),v.end(),n-2)-v.begin(),y=find(v.begin(),v.end(),n-1)-v.begin();if(x>y)swap(x,y);vector<int>u(v.begin()+y+1,v.end());u.insert(u.end(),v.begin()+x,v.begin()+y+1);u.insert(u.end(),v.begin(),v.begin()+x);v=u;
 }}
 if(rule923==3){int m=n+n%2,s=z%(m-1);vector<int>seq={0};for(int j=0;j<m-1;j++)seq.push_back(1+(s+j)%(m-1));v.clear();for(int j=0;j<m/2;j++){int x=seq[j],y=seq[m-1-j];if(x<n&&y<n){v.push_back(x);v.push_back(y);}}for(int x=0;x<n;x++)if(find(v.begin(),v.end(),x)==v.end())v.push_back(x);}
 if(rule923==4){auto rev=[](int x){int v=0;for(int j=0;j<4;j++)v=(v<<1)|((x>>j)&1);return v;};sort(v.begin(),v.end(),[&](int i,int j){return rev(i^((z+w[0])%16))<rev(j^((z+w[0])%16));});}
 return v;
}
static void make923(int a,const int*w,unsigned char*out){
 int T[83];iota(T,T+83,0);vector<int> outside;for(int p=0;p<83;p++)if(bank[p]<0)outside.push_back(p);
 for(int n:{14,13}){auto v=order923(n,a,w);for(int j=0;j<6;j+=2){int x=n==14?reads[v[j]]:outside[v[j]],y=n==14?reads[v[j+1]]:outside[v[j+1]];swap(T[x],T[y]);}}
 for(int p=0;p<83;p++)out[p]=T[(p+82)%83];
}
static int code923(const int*w){int c=0;for(int j=0;j<6;j++)c=c*(j<3?3:4)+w[j]%(j<3?3:4);return c;}

// Every body emits its first FOUR outputs before any keyword action can affect
// an emitted face. Thus these bank tests are sound for every six-symbol word.
extern "C" int labels898(const int* cipher,const int* known,int* out,uint64_t* stats){
 vector<array<int,3>> tests;
 for(int t=0;t<4;t++)for(int b=0;b<9;b++){
  int want=-1;if(known){int s=0;for(int j=max(0,t-3);j<t;j++)s+=known[offs[b]+j]+1;want=(known[offs[b]+t]+s)%alpha;}
  array<int,3> q={cipher[offs[b]+t],t,want};if(find(tests.begin(),tests.end(),q)==tests.end())tests.push_back(q);
 }
 uint64_t checks=0,probes=0;int found=0;
 for(int r=0;r<720;r++)for(int m=1;m<83;m++)for(int off=0;off<83;off++){
  checks++;bool ok=true;int inv=invs[m];
  for(auto q:tests){probes++;int p=mod83(iroute[r][mod83(inv*(q[0]-off))]-q[1]);if(bank[p]<0||(q[2]>=0&&bank[p]!=q[2])){ok=false;break;}}
  if(ok){out[3*found]=r;out[3*found+1]=m;out[3*found+2]=off;found++;}
 }
 stats[0]=checks;stats[1]=probes;stats[2]=tests.size();return found;
}
extern "C" void init932(int A,int rule){
 init898(A);selected932=rule;rule923=rule;
 if(rule==2){
  motion.resize(12*1728*83);
  for(int a=0;a<12;a++)for(int c=0;c<1728;c++){
   int word[6],v=c;for(int j=5;j>=0;j--){int d=j<3?3:4;word[j]=v%d;v/=d;}
   make923(a,word,&motion[(a*1728+c)*83]);
  }
 }else if(rule==1||rule==3){
  int period=rule==1?12:13;motion.resize(period*83);
  for(int z=0;z<period;z++){int w[6]={z,0,0,0,0,0};make923(0,w,&motion[z*83]);}
 }else if(rule!=5){
  for(int a=0;a<A;a++)for(int x=0;x<A;x++)for(int y=0;y<A;y++){
   int w[6]={};w[a%6]=x;
   if(rule==4){if(a%6==0&&x!=y)continue;w[0]=y;}else w[(a+1)%6]=y;
   make923(a,w,&motion[((a*A+x)*A+y)*83]);
  }
 }
}
static void ptr932(const int* word,const unsigned char** p){
 if(selected932==2){int c=code923(word);for(int a=0;a<alpha;a++)p[a]=&motion[((a%12)*1728+c)*83];}
 else if(selected932==1){for(int a=0;a<alpha;a++)p[a]=&motion[((a+word[a%6])%12)*83];}
 else if(selected932==3){for(int a=0;a<alpha;a++)p[a]=&motion[((a+word[a%6])%13)*83];}
 else for(int a=0;a<alpha;a++)p[a]=moves(a,word[a%6],word[selected932==4?0:(a+1)%6]);
}
extern "C" void expand932(const int* word,int mul,int offset,int* deck,int* actions){
 int columns[6]={0,1,2,3,4,5};sort(columns,columns+6,[&](int a,int b){return pair<int,int>{word[a],a}<pair<int,int>{word[b],b};});
 int n=0;for(int j:columns)for(int x=j;x<83;x+=6)deck[n++]=(mul*x+offset)%83;
 const unsigned char* p[30];ptr932(word,p);
 for(int a=0;a<alpha;a++)for(int x=0;x<83;x++)actions[a*83+p[a][x]]=x;
}
static uint64_t stats932[10],depths936[1028];
// Exact body order fixed before timing: longest first, then ascending body ID.
static const int bodyorder936[9]={4,0,1,2,3,5,6,7,8};
static int initial936[83];
static void start936(int r,int mul,int offset){for(int f=0;f<83;f++)initial936[f]=iroute[r][mod83(invs[mul]*(f-offset))];}
static bool decode932(const int* ct,int r,int mul,int offset,const int* word,const int*,int,int* plain,bool& equal){
 const unsigned char* actions[30]={};int code=selected932==2?code923(word):0;equal=true;int matched=0;
 for(int b:bodyorder936){
  signed short last[83];unsigned char pos[83];fill(last,last+83,-1);
  int o=offs[b],shift=0;
  for(int t=0;t<lens[b];t++){
   int face=ct[o+t],site=last[face]<0?initial936[face]:pos[face];
   for(int s=last[face]<0?0:last[face];s<t;s++){
    if(s<3)site=(site+82)%83;
    else{int a=plain[o+s-3];if(!actions[a]){
      if(selected932==2)actions[a]=&motion[((a%12)*1728+code)*83];
      else if(selected932==1)actions[a]=&motion[((a+word[a%6])%12)*83];
      else if(selected932==3)actions[a]=&motion[((a+word[a%6])%13)*83];
      else actions[a]=moves(a,word[a%6],word[selected932==4?0:(a+1)%6]);
     }site=actions[a][site];}
   }
   last[face]=t;pos[face]=site;
   int idx=bank[site];if(idx<0){stats932[1]++;depths936[matched]++;stats932[5]+=matched;return false;}
   int a=idx-shift%alpha;if(a<0)a+=alpha;plain[o+t]=a;matched++;
   shift+=a+1;if(t>=3)shift-=plain[o+t-3]+1;
  }
 }
 stats932[5]+=matched;depths936[matched]++;stats932[3]++;stats932[4]++;return true;
}
extern "C" int eval932(const int* ct,const int* word,int mul,int offset,const int*,int,int* plain){
 int sorted[6]={0,1,2,3,4,5};sort(sorted,sorted+6,[&](int a,int b){return pair<int,int>{word[a],a}<pair<int,int>{word[b],b};});int r=0;while(!std::equal(sorted,sorted+6,col[r]))r++;
 bool equal;fill(stats932,stats932+10,0);start936(r,mul,offset);return decode932(ct,r,mul,offset,word,nullptr,0,plain,equal);
}
extern "C" void depths936_get(uint64_t*out){copy(depths936,depths936+1028,out);}
typedef void(*emit932_t)(const int*,int,int,const int*,int);
extern "C" void search932(const int* ct,const int* labels,int nl,const int* fixed,int domain,const int* cls,int mode,uint64_t lo,uint64_t hi,double cap,emit932_t emit,uint64_t* out){
 fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);auto start=chrono::steady_clock::now();int word[6],plain[1027];bool capped=false;uint64_t offset=0;
 // Small dynamic program counts every stable-order keyword, including ties.
 vector<uint64_t> memoall(720*7*32,UINT64_MAX);
 for(int li=0;li<nl;li++){
  if(offset>=hi)break;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];auto memo=reinterpret_cast<uint64_t(*)[32]>(&memoall[r*7*32]);
  function<uint64_t(int,int)> count=[&](int depth,int low){
   if(depth==6)return uint64_t(1);if(low>domain)return uint64_t(0);
   auto& ans=memo[depth][low];if(ans!=UINT64_MAX)return ans;ans=0;
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);
   if(fixed[j]>=0){int x=fixed[j];if(x>=lower&&x<domain)ans=count(depth+1,x);}
   else for(int x=lower;x<domain;x++)ans+=count(depth+1,x);return ans;
  };
  uint64_t total=count(0,0);if(offset+total<=lo){offset+=total;continue;}if(offset>=hi)break;
  start936(r,mul,aff);uint64_t begin=lo>offset?lo-offset:0,end=min(total,hi-offset);
  function<void(int,int,uint64_t,uint64_t)> visit=[&](int depth,int low,uint64_t first,uint64_t last){
   if(capped)return;
   if(depth==6){
    if((stats932[0]&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
    stats932[0]++;bool eq;if(decode932(ct,r,mul,aff,word,cls,mode,plain,eq))emit(word,mul,aff,plain,eq);return;
   }
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);uint64_t seen=0;
   int from=fixed[j]>=0?fixed[j]:lower,to=fixed[j]>=0?fixed[j]+1:domain;
   for(int x=from;x<to;x++)if(x>=lower&&x<domain){
    uint64_t n=count(depth+1,x);if(seen+n>first&&seen<last){word[j]=x;visit(depth+1,x,first>seen?first-seen:0,min(n,last-seen));}
    seen+=n;if(capped||seen>=last)break;
   }
  };visit(0,0,begin,end);offset+=total;if(capped)break;
 }
 stats932[7]=capped;copy(stats932,stats932+10,out);
}
