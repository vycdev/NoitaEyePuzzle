// H3 ciphertext-only exact legality filter and finite reduced-word enumeration.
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
#include <string>
#include <unordered_map>
using namespace std;
static const int lens[9]={98,102,117,101,136,123,118,119,113};
static int offs[9],col[720][6],route[720][83],iroute[720][83],invs[83];
static int bank[83],reads[30],alpha=0;
static vector<unsigned char> motion;
static int rule923=2,domain_size926=27;
static void initialize_h3();
extern "C" void domain926(int n){domain_size926=n;}
static unordered_map<string,double> wordcost904;
static double unknown904=0, gamma904=0, ceiling904=1e100;
static uint64_t wordprunes904=0, tokenchecks904=0;
extern "C" void wordmodel904(const int* chars,const int* starts,const int* lengths,const double* costs,int n,double unknown,double gamma,double ceiling){
 wordcost904.clear();for(int i=0;i<n;i++){string w;for(int j=0;j<lengths[i];j++)w.push_back((char)chars[starts[i]+j]);wordcost904[w]=costs[i];}
 unknown904=unknown;gamma904=gamma;ceiling904=ceiling;
}
extern "C" void wordstats904(uint64_t* out){out[0]=wordprunes904;out[1]=tokenchecks904;}
typedef void (*receiver918_t)(const int*,int,int,const int*,double);
static receiver918_t receiver918=nullptr;
extern "C" void receiver_set918(receiver918_t f){receiver918=f;}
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
 initialize_h3();
}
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
static void initialize_h3(){
 motion.resize(12*1728*83);
 for(int a=0;a<12;a++)for(int c=0;c<1728;c++){
  int w[6],v=c;for(int j=5;j>=0;j--){int d=j<3?3:4;w[j]=v%d;v/=d;}
  make923(a,w,&motion[(a*1728+c)*83]);
 }
}
extern "C" void expand926(const int*w,int m,int off,int*deck,int*actions){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int i,int j){return pair<int,int>{w[i],i}<pair<int,int>{w[j],j};});
 int t=0;for(int j:cs)for(int x=j;x<83;x+=6)deck[t++]=(m*x+off)%83;
 int code=code923(w);for(int a=0;a<alpha;a++)for(int p=0;p<83;p++)actions[a*83+motion[((a%12)*1728+code)*83+p]]=p;
}
// Every body emits its first FOUR outputs before any keyword action can affect
// an emitted face. Thus these bank tests are sound for every six-symbol word.
extern "C" int labels898(const int* cipher,const int* known,int* out,uint64_t* stats){
 vector<array<int,3>> tests;
 for(int t=0;t<4;t++)for(int b=0;b<9;b++){
  int want=-1; // Ciphertext-only: no opening predicate exists.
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
static inline void pointers(const int* w,const unsigned char** ptr){int code=code923(w);for(int a=0;a<alpha;a++)ptr[a]=&motion[((a%12)*1728+code)*83];}
// Lazy physical card locations: advance only the face queried by this output.
// No imputed plaintext is ever projected across an illegal reader.
static bool evaluate(const int* cipher,const int* known,int r,int m,int off,const int* w,const double* lp,double bound,int* plain,double& score,int& matched){
 const unsigned char* ptr[30];pointers(w,ptr);int inv=invs[m];score=0;matched=0;
 double wordcost=0;int tokenstart[9];fill(tokenstart,tokenstart+9,-1);
 int last[9][83],pos[9][83];for(auto& row:last)fill(row,row+83,-1);
 // Interleaved body order gives a whole-prefix score over the entire packet.
 for(int t=0;t<136;t++)for(int b=0;b<9;b++)if(t<lens[b]){
  int o=offs[b],c=cipher[o+t],p;
  if(last[b][c]<0){p=iroute[r][mod83(inv*(c-off))];last[b][c]=0;}else p=pos[b][c];
  for(int s=last[b][c];s<t;s++)p=s<3?(p+82)%83:ptr[plain[o+s-3]][p];
  last[b][c]=t;pos[b][c]=p;int idx=bank[p];if(idx<0)return false;
  int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=plain[o+j]+1;
  int a=(idx-shift)%alpha;if(a<0)a+=alpha;plain[o+t]=a;
  matched++;
  if(a==alpha-1){
   if(tokenstart[b]>=0 && tokenstart[b]<t){
    string token;for(int j=tokenstart[b];j<t;j++)token.push_back((char)plain[o+j]);tokenchecks904++;
    auto it=wordcost904.find(token);wordcost+=it==wordcost904.end()?unknown904+gamma904*token.size():it->second;
    if(wordcost>ceiling904+1e-9){wordprunes904++;return false;}
   }
   tokenstart[b]=t+1;
  }
  if(lp&&t>=3){int ix=0;for(int j=t-3;j<=t;j++)ix=ix*alpha+plain[o+j];score+=lp[ix];if(score<bound)return false;}
 }
 return true;
}
extern "C" int eval898(const int* c,const int* known,const int* w,int m,int off,const double* lp,double bound,int* plain,double* score,int* matched){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int x,int y){return w[x]!=w[y]?w[x]<w[y]:x<y;});int r=0;for(;r<720;r++)if(equal(cs,cs+6,col[r]))break;
 return evaluate(c,known,r,m,off,w,lp,bound,plain,*score,*matched);
}
// fixed[j]<0 marks an unknown symbol. Label candidates are computed without
// plaintext. Generate only words whose stable order agrees with that route.
// Full-key counted checks = all nominal tuples; tested completions are separate.
extern "C" int search898(const int* cipher,const int* known,const int* fixed,const int* labels,int nl,const double* lp,double bound,int* bestkey,int* bestplain,double* bestscore,uint64_t* stats,int* minchars){
 wordprunes904=tokenchecks904=0;auto start=chrono::steady_clock::now();bool capped=false;
 uint64_t words=0,valid=0,pruned=0;int found=0,maxwrong=0;*bestscore=-1e300;
 int w[6],plain[1027];
 for(int li=0;li<nl;li++){
  int r=labels[3*li],m=labels[3*li+1],off=labels[3*li+2];
  function<void(int,int)> visit=[&](int depth,int lo){
   if(capped)return;
   if(depth==6){
    if((words&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=limit898){capped=true;return;}
    words++;double score;int matched;bool ok=evaluate(cipher,known,r,m,off,w,lp,bound,plain,score,matched);
    if(!ok){maxwrong=max(maxwrong,matched);pruned++;return;}valid++;found++;if(receiver918)receiver918(w,m,off,plain,score);
    if(score>*bestscore){*bestscore=score;copy(w,w+6,bestkey);bestkey[6]=m;bestkey[7]=off;copy(plain,plain+1027,bestplain);}return;
   }
   int j=col[r][depth],low=lo;if(depth&&col[r][depth-1]>j)low++;
   if(fixed[j]>=0){int x=fixed[j];if(x>=low&&x<domain_size926){w[j]=x;visit(depth+1,x);}return;}
   for(int x=low;x<domain_size926;x++){w[j]=x;visit(depth+1,x);}
  };visit(0,0);if(capped)break;
 }
 stats[0]=words;stats[1]=valid;stats[2]=pruned;stats[3]=capped;*minchars=maxwrong+1;return found;
}
extern "C" void limitsearch898(double seconds){limit898=seconds;}
