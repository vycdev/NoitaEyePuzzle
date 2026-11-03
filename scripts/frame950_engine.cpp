// Step950 owned framing adaptation; source pin in PINS.json.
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
static int lens[9]={98,102,117,101,136,123,118,119,113};
static int nseg950=9,total950=1027,offsetmode950=0;
static int maxdepth950[9]={};
extern "C" void depth950_get(int*out){copy(maxdepth950,maxdepth950+9,out);}
static int offs[9],col[720][6],route[720][83],iroute[720][83],invs[83];
static int bank[83],reads[30],alpha=0;
static vector<unsigned char> motion;
static double limit898=1e100;
static inline int mod83(int x){x%=83;return x<0?x+83:x;}
static const unsigned char* moves(int a,int x,int y){return &motion[((a*alpha+x)*alpha+y)*83];}
extern "C" void init898(int A){
 alpha=A;offs[0]=0;for(int b=1;b<nseg950;b++)offs[b]=offs[b-1]+lens[b-1];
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
extern "C" void frame950(int n,const int*lengths,int mode){
 nseg950=n;total950=0;offsetmode950=mode;
 for(int b=0;b<n;b++){lens[b]=lengths[b];offs[b]=total950;total950+=lens[b];}
}
extern "C" int labels898(const int*cipher,const int*,int*out,uint64_t*stats){
 uint64_t checks=0,probes=0;int found=0;
 for(int r=0;r<720;r++)for(int m=1;m<83;m++)for(int off=0;off<83;off++){
  checks++;bool global=false;
  for(int g=0;g<(offsetmode950==1?2:1)&&!global;g++){
   bool all=true;
   for(int b=0;b<nseg950&&all;b++){
    bool body=false;
    for(int d=0;d<(offsetmode950==2?2:1)&&!body;d++){
     int advance=offsetmode950==1?g:d;bool ok=true;
     for(int t=0;t<min(4,lens[b]);t++){probes++;int p=mod83(iroute[r][mod83(invs[m]*(cipher[offs[b]+t]-off))]-t-advance);if(bank[p]<0){ok=false;break;}}
     body|=ok;
    }all&=body;
   }global|=all;
  }
  if(global){out[3*found]=r;out[3*found+1]=m;out[3*found+2]=off;found++;}
 }
 stats[0]=checks;stats[1]=probes;stats[2]=nseg950*4;return found;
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

// Step942: exact prefix pruning with rank-preserving subtree accounting.
#ifndef MODE942
#define MODE942 1
#endif
#include <unordered_set>
static uint64_t stats932[10],depths936[1037];
static vector<int> bodyorder936={4,0,1,2,3,5,6,7,8};
static int initial936[83],previous942[1036];
static bool support942[83];
static void prepare942(const int*ct){
 bodyorder936.clear();for(int b=0;b<nseg950;b++)bodyorder936.push_back(b);
 stable_sort(bodyorder936.begin(),bodyorder936.end(),[](int a,int b){return lens[a]>lens[b];});
 fill(support942,support942+83,false);
 for(int a=0;a<14;a++)support942[reads[a]]=true;
 int n=0;for(int p=0;p<83&&n<13;p++)if(bank[p]<0){support942[p]=true;n++;}
 for(int b=0;b<nseg950;b++){int last[83];fill(last,last+83,-1);for(int t=0;t<lens[b];t++){int i=offs[b]+t;previous942[i]=last[ct[i]];last[ct[i]]=t;}}
}
static void start936(int r,int mul,int offset){for(int f=0;f<83;f++)initial936[f]=iroute[r][mod83(invs[mul]*(f-offset))];}
static inline unsigned need942(int a){
 if(selected932==2)return 63;
 unsigned mask=1u<<(a%6);
 if(selected932==0||selected932==5)mask|=1u<<((a+1)%6);
 if(selected932==4)mask|=1;
 return mask;
}
static inline const unsigned char* action942(int a,const int*word,int&code){
 if(selected932==2){if(code<0)code=code923(word);return &motion[((a%12)*1728+code)*83];}
 if(selected932==1)return &motion[((a+word[a%6])%12)*83];
 if(selected932==3)return &motion[((a+word[a%6])%13)*83];
 return moves(a,word[a%6],word[selected932==4?0:(a+1)%6]);
}
// Returns -1 if more keyword bindings are needed, 0 only at a proved illegal
// reader, 1 only when all nine bodies complete. UNKNOWN never prunes a subtree.
// Each segment is an entire continuous chain. Original-body boundaries inside
// it do not exist for caches, delayed actions, naming, or rejection shortcuts.
static int branch950(const int*ct,const int*word,unsigned bound,int*plain,bool allbodies,int forced,int&matched,unsigned&used){
 const unsigned char*acts[30]={};int code=-1;matched=0;used=0;bool unknown=false;
 for(int b:bodyorder936){
  int best[1036],bestn=0;bool valid=false,maybe=false;unsigned bodyused=0;
  int choices=offsetmode950==2?2:1;
  for(int d=0;d<choices&&!valid;d++){
   unsigned char sites[1036];int shift=0,o=offs[b],n=0;bool blocked=false,illegal=false;
   int advance=offsetmode950==2?d:forced;
   for(int t=0;t<lens[b];t++){
    int prior=previous942[o+t],site=prior<0?mod83(initial936[ct[o+t]]-advance):sites[prior];
    for(int a=prior<0?0:prior;a<t;a++){
     int shifted=(site+82)%83;
     if(a<3||!support942[shifted]){site=shifted;continue;}
     int letter=plain[o+a-3];unsigned need=need942(letter);bodyused|=need;
     if((bound&need)!=need){blocked=true;break;}
     if(!acts[letter])acts[letter]=action942(letter,word,code);site=acts[letter][site];
    }
    if(blocked)break;
    sites[t]=site;int idx=bank[site];if(idx<0){illegal=true;break;}
    int letter=idx-shift%alpha;if(letter<0)letter+=alpha;plain[o+t]=letter;n++;
    shift+=letter+1;if(t>=3)shift-=plain[o+t-3]+1;
   }
   if(n>bestn){bestn=n;copy(plain+o,plain+o+n,best);}
   if(!illegal&&!blocked){valid=true;bestn=n;copy(plain+o,plain+o+n,best);}
   if(blocked)maybe=true;
  }
  maxdepth950[b]=max(maxdepth950[b],bestn);used|=bodyused;matched+=bestn;copy(best,best+bestn,plain+offs[b]);
  if(!valid&&!maybe)return 0;
  if(!valid){if(!allbodies)return -1;unknown=true;}
 }
 return unknown?-1:1;
}
static int partial942(const int*ct,const int*word,unsigned bound,int*plain,bool allbodies,int&matched,unsigned&used){
 if(offsetmode950!=1)return branch950(ct,word,bound,plain,allbodies,0,matched,used);
 int first[1036],m=0;unsigned u=0;int a=branch950(ct,word,bound,first,allbodies,0,m,u);
 if(a==1){copy(first,first+total950,plain);matched=m;used=u;return 1;}
 int n=0;unsigned v=0;int b=branch950(ct,word,bound,plain,allbodies,1,n,v);matched=max(m,n);used=u|v;
 if(b==1)return 1;return(a<0||b<0)?-1:0;
}
extern "C" int eval932(const int*ct,const int*word,int mul,int offset,const int*,int,int*plain){
 int sorted[6]={0,1,2,3,4,5};sort(sorted,sorted+6,[&](int a,int b){return pair<int,int>{word[a],a}<pair<int,int>{word[b],b};});int r=0;while(!equal(sorted,sorted+6,col[r]))r++;
 prepare942(ct);start936(r,mul,offset);int matched;unsigned used;return partial942(ct,word,63,plain,false,matched,used)==1;
}
extern "C" void depths936_get(uint64_t*out){copy(depths936,depths936+1037,out);}
typedef void(*emit932_t)(const int*,int,int,const int*,int);
static uint32_t cachekey942(const int*w,unsigned mask){uint32_t c=0;for(int j=0;j<6;j++)if(mask&(1u<<j))c=c*30+w[j];return c;}

// Count cache is independent of ciphertext, and invalidated on all count inputs.
static int countfixed942[6],countdomain942=-1;
static vector<uint64_t> countmemo942;
static vector<int> labelcache942;
static vector<uint64_t> prefix942;
static uint64_t count942(int r,int depth,int low){
 if(depth==6)return 1;if(low>countdomain942)return 0;
 auto&ans=countmemo942[(r*7+depth)*32+low];if(ans!=UINT64_MAX)return ans;ans=0;
 int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);
 if(countfixed942[j]>=0){int x=countfixed942[j];if(x>=lower&&x<countdomain942)ans=count942(r,depth+1,x);}
 else for(int x=lower;x<countdomain942;x++)ans+=count942(r,depth+1,x);
 return ans;
}
static void counts942(const int*labels,int nl,const int*fixed,int domain){
 bool changed=countdomain942!=domain||!equal(fixed,fixed+6,countfixed942);
 if(changed){countdomain942=domain;copy(fixed,fixed+6,countfixed942);countmemo942.assign(720*7*32,UINT64_MAX);}
 if(changed||labelcache942.size()!=size_t(3*nl)||!equal(labels,labels+3*nl,labelcache942.begin())){
  labelcache942.assign(labels,labels+3*nl);prefix942.assign(nl+1,0);
  for(int i=0;i<nl;i++)prefix942[i+1]=prefix942[i]+count942(labels[3*i],0,0);
 }
}

static void search_signature942(const int*ct,const int*labels,int nl,const int*fixed,int domain,const int*,int,
 uint64_t lo,uint64_t hi,double cap,emit932_t emit,uint64_t*out){
 fill(maxdepth950,maxdepth950+9,0);fill(stats932,stats932+10,0);fill(depths936,depths936+1037,0);prepare942(ct);
 auto start=chrono::steady_clock::now();int word[6],plain[1036];bool capped=false;uint64_t offset=0,nodes=0;
 counts942(labels,nl,fixed,domain);
 int firstlabel=int(upper_bound(prefix942.begin(),prefix942.end(),lo)-prefix942.begin())-1;
 for(int li=max(0,firstlabel);li<nl;li++){
  offset=prefix942[li];if(offset>=hi)break;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];
  auto count=[&](int d,int low){return count942(r,d,low);};
  uint64_t total=prefix942[li+1]-offset;
  start936(r,mul,aff);uint64_t begin=lo>offset?lo-offset:0,end=min(total,hi-offset);unsigned bound=0;
  for(int j=0;j<6;j++){word[j]=fixed[j]>=0?fixed[j]:0;if(fixed[j]>=0)bound|=1u<<j;}

  array<unordered_set<uint32_t>,64>failed;vector<unsigned>masks;
  bool signature_ready=false;vector<unsigned char>possible(7*1728,0);
  vector<vector<int>>signature_plain(1728);

  function<void(int,int,uint64_t,uint64_t,unsigned)>visit=[&](int depth,int low,uint64_t first,uint64_t last,unsigned mask){
   if(capped||first>=last)return;
   if((nodes++&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}

   if(selected932==2){
    // First try the keyword-independent part of every body, before preparing
    // signature memoization. An impossible label has no signature work.
    if(!signature_ready){
     int matched;unsigned used;stats932[6]++;
     int result=partial942(ct,word,mask,plain,true,matched,used);
     if(result==0){uint64_t n=last-first;stats932[0]+=n;stats932[1]+=n;stats932[2]++;depths936[matched]+=n;return;}
     for(int c=0;c<1728;c++){
      if((c&63)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
      int w[6],v=c;bool allowed=true;
      for(int j=5;j>=0;j--){int radix=j<3?3:4;w[j]=v%radix;v/=radix;if(fixed[j]>=0&&fixed[j]%radix!=w[j])allowed=false;}
      if(!allowed)continue;
      stats932[6]++;result=partial942(ct,w,63,plain,false,matched,used);
      if(result!=1)continue;
      signature_plain[c].assign(plain,plain+total950);int prefix=0;possible[0]=1;
      for(int d=0;d<6;d++){int j=col[r][d],radix=j<3?3:4;prefix=prefix*radix+w[j];possible[(d+1)*1728+prefix]=1;}
     }
     signature_ready=true;
    }
    int prefix=0;for(int d=0;d<depth;d++){int j=col[r][d],radix=j<3?3:4;prefix=prefix*radix+word[j]%radix;}
    if(!possible[depth*1728+prefix]){uint64_t n=last-first;stats932[0]+=n;stats932[1]+=n;stats932[2]++;return;}
    if(depth==6){int c=code923(word);stats932[0]++;stats932[3]++;stats932[4]++;stats932[5]+=total950;depths936[total950]++;emit(word,mul,aff,signature_plain[c].data(),1);return;}
   }
   else if(MODE942==1||MODE942==2){
    stats932[6]++;int matched;unsigned used;int result=partial942(ct,word,mask,plain,MODE942==2,matched,used);
    if(result==0){uint64_t n=last-first;stats932[0]+=n;stats932[1]+=n;stats932[5]+=matched*n;depths936[matched]+=n;stats932[2]++;return;}
    if(depth==6){stats932[0]++;stats932[5]+=matched;depths936[matched]++;stats932[3]++;stats932[4]++;emit(word,mul,aff,plain,1);return;}
   }else if(depth==6){
    stats932[0]++;
    if(MODE942==3){for(unsigned dep:masks)if(failed[dep].count(cachekey942(word,dep))){stats932[1]++;stats932[2]++;return;}}
    stats932[6]++;int matched;unsigned used;int result=partial942(ct,word,63,plain,false,matched,used);
    stats932[5]+=matched;depths936[matched]++;
    if(result==0){stats932[1]++;if(MODE942==3){if(failed[used].empty())masks.push_back(used);failed[used].insert(cachekey942(word,used));}return;}
    stats932[3]++;stats932[4]++;emit(word,mul,aff,plain,1);return;
   }
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);uint64_t seen=0;
   int from=fixed[j]>=0?fixed[j]:lower,to=fixed[j]>=0?fixed[j]+1:domain;
   for(int x=from;x<to;x++)if(x>=lower&&x<domain){
    uint64_t n=count(depth+1,x);
    if(seen+n>first&&seen<last){word[j]=x;visit(depth+1,x,first>seen?first-seen:0,min(n,last-seen),mask|(1u<<j));}
    seen+=n;if(capped||seen>=last)break;
   }
  };
  visit(0,0,begin,end,bound);offset+=total;if(capped)break;
 }
 stats932[7]=capped;stats932[8]=nodes;copy(stats932,stats932+10,out);
}

// V2: reader-driven binding inside an exact disjoint cover of original ranks.
extern "C" void search932(const int*ct,const int*labels,int nl,const int*fixed,int domain,const int*cls,int mode,
 uint64_t lo,uint64_t hi,double cap,emit932_t emit,uint64_t*out){
 if(selected932==2){search_signature942(ct,labels,nl,fixed,domain,cls,mode,lo,hi,cap,emit,out);return;}
 fill(maxdepth950,maxdepth950+9,0);fill(stats932,stats932+10,0);fill(depths936,depths936+1037,0);prepare942(ct);counts942(labels,nl,fixed,domain);
 auto start=chrono::steady_clock::now();bool capped=false;uint64_t nodes=0;int word[6],plain[1036];unsigned fixedmask=0;
 for(int j=0;j<6;j++)if(fixed[j]>=0)fixedmask|=1u<<j;
 int firstlabel=int(upper_bound(prefix942.begin(),prefix942.end(),lo)-prefix942.begin())-1;
 for(int li=max(0,firstlabel);li<nl;li++){
  uint64_t offset=prefix942[li];if(offset>=hi)break;uint64_t total=prefix942[li+1]-offset;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];start936(r,mul,aff);
  for(int j=0;j<6;j++)word[j]=fixed[j]>=0?fixed[j]:0;
  int position[6],descent[6]={0};for(int d=0;d<6;d++){position[col[r][d]]=d;if(d)descent[d]=descent[d-1]+(col[r][d-1]>col[r][d]);}
  auto bounds=[&](int j,unsigned mask){
   int d=position[j],lower=descent[d],upper=domain-1-(descent[5]-descent[d]);
   for(int k=0;k<6;k++)if(mask&(1u<<k)){
    int p=position[k];if(p<d)lower=max(lower,word[k]+descent[d]-descent[p]);
    if(p>d)upper=min(upper,word[k]-(descent[p]-descent[d]));
   }return pair<int,int>{lower,upper};
  };
  function<void(unsigned)>solve=[&](unsigned mask){
   if(capped)return;
   if((nodes++&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
   stats932[6]++;int matched;unsigned used;int result=partial942(ct,word,mask,plain,true,matched,used);
   depths936[matched]++;stats932[5]+=matched;
   if(result==0){stats932[2]++;return;}
   if(mask==63){stats932[3]++;stats932[4]++;emit(word,mul,aff,plain,1);return;}
   unsigned candidates=(result<0?used:63)&~mask;
   if(!candidates)candidates=63&~mask;
   int chosen=-1,lower=0,upper=-1,width=100;
   for(int j=0;j<6;j++)if(candidates&(1u<<j)){
    auto b=bounds(j,mask);int size=b.second-b.first+1;
    if(size<width){chosen=j;lower=b.first;upper=b.second;width=size;}
   }
   for(int x=lower;x<=upper&&!capped;x++){word[chosen]=x;solve(mask|(1u<<chosen));}
  };
  // Cover a rank interval using complete nodes of the ORIGINAL stable trie.
  function<void(int,int,uint64_t,uint64_t,unsigned)>cover=[&](int depth,int low,uint64_t first,uint64_t last,unsigned mask){
   if(capped||first>=last)return;
   uint64_t all=count942(r,depth,low);
   if(first==0&&last==all){solve(mask);if(!capped)stats932[0]+=all;return;}
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);uint64_t seen=0;
   int from=fixed[j]>=0?fixed[j]:lower,to=fixed[j]>=0?fixed[j]+1:domain;
   for(int x=from;x<to;x++)if(x>=lower&&x<domain){
    uint64_t n=count942(r,depth+1,x);
    if(seen+n>first&&seen<last){word[j]=x;cover(depth+1,x,first>seen?first-seen:0,min(n,last-seen),mask|(1u<<j));}
    seen+=n;if(capped||seen>=last)break;
   }
  };
  uint64_t begin=lo>offset?lo-offset:0,end=min(total,hi-offset);cover(0,0,begin,end,fixedmask);if(capped)break;
 }
 stats932[1]=stats932[0]>=stats932[3]?stats932[0]-stats932[3]:0;stats932[7]=capped;stats932[8]=nodes;
 copy(stats932,stats932+10,out);
}
