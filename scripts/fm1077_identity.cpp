// Step1077 independent invocation of pinned1075 identity equations.
// Exhaustive finite Noita puzzle recipes. Source names and reset ranks are fixed.
// Exact legality only: no prose scores, supplied cribs, or fitted naming tables.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Perm=array<int,83>;
uint64_t fac[84];int addt[81][81],mult[81][81],pows[81][81],primitive;
int gfadd(int x,int y){int z=0,t=1;for(int i=0;i<4;i++,t*=3){z+=((x%3+y%3)%3)*t;x/=3;y/=3;}return z;}
int gfmul(int x,int y){int p[7]={};for(int i=0,t=1;i<4;i++,t*=3)for(int j=0,s=1;j<4;j++,s*=3)p[i+j]=(p[i+j]+(x/t%3)*(y/s%3))%3;for(int i=6;i>=4;i--){p[i-4]=(p[i-4]+3-2*p[i]%3)%3;p[i-3]=(p[i-3]+3-p[i])%3;}int z=0;for(int i=0,t=1;i<4;i++,t*=3)z+=p[i]*t;return z;}
void init(){fac[0]=1;for(int i=1;i<=83;i++)fac[i]=fac[i-1]>UINT64_MAX/i?UINT64_MAX:fac[i-1]*i;for(int x=0;x<81;x++)for(int y=0;y<81;y++){addt[x][y]=gfadd(x,y);mult[x][y]=gfmul(x,y);}for(int x=0;x<81;x++){pows[x][0]=1;for(int e=1;e<=80;e++)pows[x][e]=mult[pows[x][e-1]][x];}for(int x=2;x<81;x++){bool ok=true;for(int e=1;e<80;e++)if(pows[x][e]==1)ok=false;if(ok){primitive=x;break;}}}
Perm ident(){Perm p;iota(p.begin(),p.end(),0);return p;}
// Leading zero factoradic digits fix their initial positions. Skip their pool moves.
vector<int> unrank(int n,uint64_t r,bool even=false){if(even)r*=2;vector<int>p(n);iota(p.begin(),p.end(),0);int start=0;while(start<n && fac[n-start-1]>r)start++;vector<int>pool;for(int i=start;i<n;i++)pool.push_back(i);for(int i=start;i<n;i++){uint64_t f=fac[n-i-1];int d=r/f;r%=f;p[i]=pool[d];pool.erase(pool.begin()+d);}if(even){int parity=0;for(int i=start;i<n;i++)for(int j=i+1;j<n;j++)parity^=p[i]>p[j];if(parity)swap(p[n-2],p[n-1]);}return p;}
struct Model{string name;int n=83,b=0,k=0;vector<Perm>gen;vector<int>bank;};
Model model(string name){Model m;m.name=name;Perm p=ident();
 if(name=="RAILPAIR"||name=="WALL9"){m.b=name=="RAILPAIR"?2:9;m.k=name=="RAILPAIR"?41:9;m.n=m.b*m.k;for(int g=0;g<4;g++){p=ident();if(g==0)for(int i=0;i<m.b;i++)p[i]=(i+1)%m.b;else if(g==1)swap(p[0],p[1]);else if(g==2)for(int j=0;j<m.k;j++)for(int i=0;i<m.b;i++)p[m.b*j+i]=m.b*((j+1)%m.k)+i;else for(int i=0;i<m.b;i++)swap(p[i],p[m.b+i]);m.gen.push_back(p);}}
 else if(name=="WALL81"||name=="WALL82"||name=="FOLDA81"){m.n=name=="WALL82"?82:81;p=ident();for(int i=0;i<m.n;i++)p[i]=(i+1)%m.n;m.gen.push_back(p);p=ident();if(name=="FOLDA81"){p[0]=1;p[1]=2;p[2]=0;}else swap(p[0],p[1]);m.gen.push_back(p);if(name=="WALL82"){p=ident();vector<int>z;for(int i=0;i<82;i+=2)z.push_back(i);for(int i=1;i<82;i+=2)z.push_back(i);reverse(z.begin(),z.end());copy(z.begin(),z.end(),p.begin());m.gen.push_back(p);}}
 else if(name=="RAILRING"){m.n=82;p=ident();for(int i=0;i<82;i++)p[i]=(i+1)%82;m.gen.push_back(p);p=ident();for(int i=0;i<82;i++)p[i]=(82-i)%82;m.gen.push_back(p);}
 else if(name=="SD_TRIT"||name=="FOLDMOB"){m.n=name=="SD_TRIT"?81:82;p=ident();for(int i=0;i<81;i++)p[i]=mult[primitive][i];Perm q=ident();for(int i=0;i<81;i++)q[i]=addt[i][1];if(name=="SD_TRIT")m.gen={p,q,ident()};else{Perm inv=ident();for(int i=0;i<82;i++)inv[i]=i==0?81:i==81?0:pows[i][79];m.gen={q,p,inv};}}
 if(m.n==81){for(int i=0;i<25;i++)m.bank.push_back(i);m.bank.push_back(81);m.bank.push_back(82);}else{for(int i=0;i<26;i++)m.bank.push_back(i);m.bank.push_back(82);}return m;}
Perm reset(const Model&m,uint64_t r){Perm p=ident();string name=m.name;if(m.b){int j=0;while(r && j<m.k){uint64_t digit=r%fac[m.b];r/=fac[m.b];if(digit){auto inner=unrank(m.b,digit);for(int i=0;i<m.b;i++)p[m.b*j+i]=m.b*j+inner[i];}j++;}if(r){auto blocks=unrank(m.k,r);for(int h=0;h<m.k;h++)for(int i=0;i<m.b;i++)p[m.b*h+i]=m.b*blocks[h]+p[m.b*h+i]%m.b;}}
 else if(name=="WALL81"||name=="WALL82"||name=="FOLDA81"){auto z=unrank(m.n,r,name=="FOLDA81");copy(z.begin(),z.end(),p.begin());}
 else if(name=="RAILRING"){int rot=r/2,sign=r%2?-1:1;for(int i=0;i<82;i++)p[i]=(rot+sign*i+82)%82;}
 else if(name=="SD_TRIT"){int b=r/81+1,c=r%81;for(int i=0;i<81;i++)p[i]=addt[mult[b][i]][c];}
 else if(name=="FOLDMOB"){int a,b,c,d;if(r<81*81*80){int bc=r/80,e=r%80;b=bc/81;c=bc%81;a=1;d=addt[mult[b][c]][e+1];}else{r-=81*81*80;a=0;b=1;c=r/81+1;d=r%81;}for(int x=0;x<82;x++){int top=x==81?a:addt[mult[a][x]][b],bot=x==81?c:addt[mult[c][x]][d];p[x]=bot?mult[top][pows[bot][79]]:81;}}
 return p;}
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int primePow[82];
Perm na_update(string name,int k,int u,int v,int a,int b){Perm p;int e=0,h=0;
 if(name=="AQ82"){e=u*(a+1)+v*b*b;h=u*b+v*b*b;}
 else if(name=="AT82"){e=u*(a+1)+v*b*(b+1)/2;h=u*b*(b+1)/2+v*(b%3);}
 else if(name=="ABIT82"){e=b%2?v:u;h=(b%2?u:v)*b;}
 else if(name=="AQ41"){e=2*(u*(a+1)+v*b*b);h=u*b+v*b*b;}
 else if(name=="DTRI"){e=41*((a+b+u)%2);h=u*b*(b+1)/2+v*(b%3);}
 else {int blocks=name=="S3C7C41"?7:13,n=6*blocks,tail=83-n,shift=(k*(a+1)+u*b)%blocks,r=(v*(a+1)+u*b*b)%3,s=(a+b+v)%2,active=(a+b+u)%blocks;for(int x=0;x<83;x++){if(x>=n){p[x]=n+(x-n+k*(a+1)+v*b)%tail;continue;}int block=x/6,i=x%6/2,j=x%2,rr=(name=="S3C7C41"||block==active)?r:0,ss=(name=="S3C7C41"||block==active)?s:0;p[x]=6*((block+shift)%blocks)+2*mod(i+(j?-rr:rr),3)+(j+ss)%2;}return p;}
 int m=primePow[e%82],t=k*(1+(a+h)%82)%83;for(int x=0;x<83;x++)p[x]=(m*x+t)%83;return p;}
Perm na_reset(string name,int q){Perm p;if(name=="S3C7C41"||name=="W13C5"){int blocks=name=="S3C7C41"?7:13,n=6*blocks;for(int x=0;x<83;x++){if(x>=n){p[x]=n+(x-n+q)%(83-n);continue;}int block=x/6,i=x%6/2,j=x%2;p[x]=6*((block+q)%blocks)+2*mod(i+(j?-(q%3):q%3),3)+(j+q)%2;}}else for(int x=0;x<83;x++)p[x]=(x+q)%83;return p;}
bool na_legal(string name,int k,int u,int v){for(int a=0;a<27;a++)for(int b=0;b<27;b++){auto p=na_update(name,k,u,v,a,b);int r=83*a/27;for(int c=0;c<27;c++)if(p[83*c/27]==r)return false;}return true;}
// Sparse physical actions and lexicographic reset advancement preserve each paid key.
struct FastState{Perm deck,inv;array<int,41>order,invo;int head=0;};
FastState fastInitial(Perm p){FastState s;s.deck=p;for(int i=0;i<83;i++)s.inv[p[i]]=i;iota(s.order.begin(),s.order.end(),0);iota(s.invo.begin(),s.invo.end(),0);return s;}
int fastRead(const Model&m,const FastState&s,int a){int site=m.bank[a];if(site>=m.n)return site;if(m.b)return s.deck[m.b*s.order[(s.head+site/m.b)%m.k]+site%m.b];return s.deck[(s.head+site)%m.n];}
int fastDecode(const Model&m,const FastState&s,int y){if(y>=m.n){if(m.n==81)return y==81?25:y==82?26:-1;return y==82?26:-1;}int pos=s.inv[y],site;if(m.b){int block=pos/m.b;site=((s.invo[block]-s.head+m.k)%m.k)*m.b+pos%m.b;}else site=(pos-s.head+m.n)%m.n;int limit=m.n==81?25:26;return site<limit?site:-1;}
void fastMove(const Model&m,FastState&s,int a){int g=a%m.gen.size();if(m.b){int off=m.b*s.order[s.head];if(g==0){int t=s.deck[off];for(int x=0;x<m.b-1;x++)s.deck[off+x]=s.deck[off+x+1];s.deck[off+m.b-1]=t;for(int x=0;x<m.b;x++)s.inv[s.deck[off+x]]=off+x;}else if(g==1){swap(s.deck[off],s.deck[off+1]);s.inv[s.deck[off]]=off;s.inv[s.deck[off+1]]=off+1;}else if(g==2)s.head=(s.head+1)%m.k;else{int j=(s.head+1)%m.k;swap(s.order[s.head],s.order[j]);s.invo[s.order[s.head]]=s.head;s.invo[s.order[j]]=j;}return;}
 if(g==0)s.head=(s.head+1)%m.n;
 else if(g==1){int i=s.head,j=(s.head+1)%m.n;if(m.name=="FOLDA81"){int k=(s.head+2)%m.n,t=s.deck[i];s.deck[i]=s.deck[j];s.deck[j]=s.deck[k];s.deck[k]=t;s.inv[s.deck[k]]=k;}else swap(s.deck[i],s.deck[j]);s.inv[s.deck[i]]=i;s.inv[s.deck[j]]=j;}
 else {Perm p=s.deck;for(int i=0;i<m.n;i++)s.deck[i]=p[(s.head+m.gen[g][i])%m.n];for(int i=0;i<m.n;i++)s.inv[s.deck[i]]=i;s.head=0;}}
void nextLex(Perm&p,int n,int&parity){int i=n-2;while(i>=0&&p[i]>=p[i+1])i--;if(i<0){reverse(p.begin(),p.begin()+n);parity^=(n/2)%2;return;}int j=n-1;while(p[j]<=p[i])j--;swap(p[i],p[j]);parity^=1;reverse(p.begin()+i+1,p.begin()+n);parity^=((n-i-1)/2)%2;}
void emitText(const vector<vector<int>>&p){cout<<'[';for(size_t b=0;b<p.size();b++){if(b)cout<<',';cout<<'[';for(size_t i=0;i<p[b].size();i++){if(i)cout<<',';cout<<p[b][i];}cout<<']';}cout<<']';}
int main(int argc,char**argv){init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;string name=argv[1];uint64_t lo=stoull(argv[2]),hi=stoull(argv[3]);int fault=atoi(argv[4]);bool enforce=argc<=5||atoi(argv[5]);bool NA=name=="AQ82"||name=="AT82"||name=="ABIT82"||name=="AQ41"||name=="DTRI"||name=="S3C7C41"||name=="W13C5";bool lawOnly=argc>6&&string(argv[6])=="laws";Model m;if(!NA)m=model(name);
 bool fast=!NA&&(m.b||name=="WALL81"||name=="WALL82"||name=="FOLDA81");Perm resetBase=ident();int resetParity=0;if(fast){if(name=="FOLDA81"){auto z=unrank(m.n,2*lo);copy(z.begin(),z.end(),resetBase.begin());for(int i=0;i<m.n;i++)for(int j=i+1;j<m.n;j++)resetParity^=resetBase[i]>resetBase[j];}else resetBase=reset(m,lo);}
 vector<vector<int>>ct;int B;cin>>B;ct.resize(B);for(auto&row:ct){int n;cin>>n;row.resize(n);for(int&y:row)cin>>y;if(fault==3&&!row.empty())row.pop_back();}
 vector<uint64_t> admissibleCoreKeys;vector<vector<int>>pt=ct;uint64_t legal=0,admissible=0,coreCount=0,firstkey=0;bool unique=true;vector<vector<int>>first;vector<pair<uint64_t,vector<vector<int>>>>witnesses;int lastcore=-1;bool coreok=true;vector<int>bank=NA?vector<int>(27):m.bank;if(NA)for(int a=0;a<27;a++)bank[a]=83*a/27;
 for(uint64_t key=lo;key<hi;key++){int k=0,u=0,v=0,q=0;if(NA){uint64_t z=key;q=z%83;z/=83;v=z%82;z/=82;u=z%82;k=z/82+1;int core=key/83;if(core!=lastcore){lastcore=core;coreok=!enforce||na_legal(name,k,u,v);if(coreok){coreCount++;if(lawOnly)admissibleCoreKeys.push_back(key-key%83);}}if(!coreok){uint64_t end=min(hi,(key/83+1)*83);key=end-1;continue;}}admissible++;if(lawOnly)continue;
  auto ini=fast?resetBase:NA?na_reset(name,q):reset(m,key);if(fast&&name=="FOLDA81"&&resetParity)swap(ini[m.n-2],ini[m.n-1]);auto deck=ini;auto fs=fastInitial(ini),fis=fs;bool ok=true;
  for(size_t b=0;b<ct.size()&&ok;b++){if(fault!=2||b==0){deck=ini;fs=fis;}int prev=0,written=0;
   for(int y:ct[b]){int a=-1;Perm action;
    if(fast){if(fault==1){for(int x=0;x<27;x++){auto next=fs;fastMove(m,next,x);if(fastRead(m,next,x)==y){a=x;fs=next;break;}}}else{a=fastDecode(m,fs,y);if(a>=0)fastMove(m,fs,a);}}
    else if(fault==1){for(int x=0;x<27;x++){auto act=NA?na_update(name,k,u,v,x,prev):m.gen[x%m.gen.size()];if(deck[act[bank[x]]]==y){a=x;action=act;break;}}}
    else{for(int x=0;x<27;x++)if(deck[bank[x]]==y){a=x;break;}if(a>=0)action=NA?na_update(name,k,u,v,a,prev):m.gen[a%m.gen.size()];}
    if(a<0){ok=false;break;}pt[b][written++]=a;if(!fast){Perm next;for(int x=0;x<83;x++)next[x]=deck[action[x]];deck=next;}prev=a;
   }
  }
  if(ok){if(!legal){firstkey=key;first=pt;}else if(pt!=first)unique=false;legal++;witnesses.push_back({key,pt});}
  if(fast){if(m.b){for(int j=0;j<m.k;j++)if(next_permutation(resetBase.begin()+m.b*j,resetBase.begin()+m.b*(j+1)))break;}else{nextLex(resetBase,m.n,resetParity);if(name=="FOLDA81")nextLex(resetBase,m.n,resetParity);}}
 }
 cout<<"{\"status\":\"COMPLETE\",\"nominal_keys_covered\":"<<hi-lo<<",\"admissible_keys\":"<<admissible<<",\"admissible_cores\":"<<coreCount<<",\"legal_keys\":"<<legal<<",\"unique_plaintext\":"<<(unique?"true":"false")<<",\"first_key\":"<<firstkey<<",\"text\":";emitText(first);cout<<",\"admissible_core_keys\":[";for(size_t i=0;i<admissibleCoreKeys.size();i++){if(i)cout<<',';cout<<admissibleCoreKeys[i];}cout<<"],\"witnesses\":[";for(size_t i=0;i<witnesses.size();i++){if(i)cout<<',';cout<<"{\"key\":"<<witnesses[i].first<<",\"text\":";emitText(witnesses[i].second);cout<<'}';}cout<<"]}\n";
}
