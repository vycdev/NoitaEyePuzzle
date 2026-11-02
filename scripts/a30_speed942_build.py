"""Persist owned exact candidates; originals are read-only pinned sources."""
from a30_speed942_common import *
def source():
 base=(ROOT/'scripts/a30_speed942_baseline939.cpp').read_text();prefix=base[:base.index('static uint64_t stats932')]
 tail=r'''
// Step942: exact prefix pruning with rank-preserving subtree accounting.
#ifndef MODE942
#define MODE942 2
#endif
#include <unordered_set>
static uint64_t stats932[10],depths936[1028];
static const int bodyorder936[9]={4,0,1,2,3,5,6,7,8};
static int initial936[83],previous942[1027];
static bool support942[83];
static void prepare942(const int*ct){
 fill(support942,support942+83,false);
 for(int a=0;a<14;a++)support942[reads[a]]=true;
 int n=0;for(int p=0;p<83&&n<13;p++)if(bank[p]<0){support942[p]=true;n++;}
 for(int b=0;b<9;b++){int last[83];fill(last,last+83,-1);for(int t=0;t<lens[b];t++){int i=offs[b]+t;previous942[i]=last[ct[i]];last[ct[i]]=t;}}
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
static int partial942(const int*ct,const int*word,unsigned bound,int*plain,
                      bool allbodies,int&matched,unsigned&used){
 const unsigned char* acts[30]={};int code=-1;matched=0;used=0;bool unknown=false;
 for(int b:bodyorder936){
  unsigned char sites[136];int shift=0,o=offs[b];bool blocked=false;
  for(int t=0;t<lens[b];t++){
   int prior=previous942[o+t],site=prior<0?initial936[ct[o+t]]:sites[prior];
   for(int s=prior<0?0:prior;s<t;s++){
    int shifted=(site+82)%83;
    if(s<3||!support942[shifted]){site=shifted;continue;}
    int a=plain[o+s-3];unsigned need=need942(a);used|=need;
    if((bound&need)!=need){blocked=true;break;}
    if(!acts[a])acts[a]=action942(a,word,code);
    site=acts[a][site];
   }
   if(blocked)break;
   sites[t]=site;int idx=bank[site];
   if(idx<0)return 0;
   int a=idx-shift%alpha;if(a<0)a+=alpha;plain[o+t]=a;matched++;
   shift+=a+1;if(t>=3)shift-=plain[o+t-3]+1;
  }
  if(blocked){if(!allbodies)return -1;unknown=true;}
 }
 return unknown?-1:1;
}
extern "C" int eval932(const int*ct,const int*word,int mul,int offset,const int*,int,int*plain){
 int sorted[6]={0,1,2,3,4,5};sort(sorted,sorted+6,[&](int a,int b){return pair<int,int>{word[a],a}<pair<int,int>{word[b],b};});int r=0;while(!equal(sorted,sorted+6,col[r]))r++;
 prepare942(ct);start936(r,mul,offset);int matched;unsigned used;return partial942(ct,word,63,plain,false,matched,used)==1;
}
extern "C" void depths936_get(uint64_t*out){copy(depths936,depths936+1028,out);}
typedef void(*emit932_t)(const int*,int,int,const int*,int);
static uint32_t cachekey942(const int*w,unsigned mask){uint32_t c=0;for(int j=0;j<6;j++)if(mask&(1u<<j))c=c*30+w[j];return c;}
extern "C" void search932(const int*ct,const int*labels,int nl,const int*fixed,int domain,const int*,int,
 uint64_t lo,uint64_t hi,double cap,emit932_t emit,uint64_t*out){
 fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);prepare942(ct);
 auto start=chrono::steady_clock::now();int word[6],plain[1027];bool capped=false;uint64_t offset=0,nodes=0;
 vector<uint64_t>memoall(720*7*32,UINT64_MAX);
 for(int li=0;li<nl;li++){
  if(offset>=hi)break;
  int r=labels[3*li],mul=labels[3*li+1],aff=labels[3*li+2];auto memo=reinterpret_cast<uint64_t(*)[32]>(&memoall[r*7*32]);
  function<uint64_t(int,int)>count=[&](int depth,int low){
   if(depth==6)return uint64_t(1);if(low>domain)return uint64_t(0);
   auto&ans=memo[depth][low];if(ans!=UINT64_MAX)return ans;ans=0;
   int j=col[r][depth],lower=low+(depth>0&&col[r][depth-1]>j);
   if(fixed[j]>=0){int x=fixed[j];if(x>=lower&&x<domain)ans=count(depth+1,x);}
   else for(int x=lower;x<domain;x++)ans+=count(depth+1,x);return ans;
  };
  uint64_t total=count(0,0);if(offset+total<=lo){offset+=total;continue;}
  start936(r,mul,aff);uint64_t begin=lo>offset?lo-offset:0,end=min(total,hi-offset);unsigned bound=0;
  for(int j=0;j<6;j++){word[j]=fixed[j]>=0?fixed[j]:0;if(fixed[j]>=0)bound|=1u<<j;}
  array<unordered_set<uint32_t>,64>failed;vector<unsigned>masks;
  function<void(int,int,uint64_t,uint64_t,unsigned)>visit=[&](int depth,int low,uint64_t first,uint64_t last,unsigned mask){
   if(capped||first>=last)return;
   if((nodes++&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;return;}
   if(MODE942==1||MODE942==2){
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
'''
 (ROOT/'scripts/a30_speed942_engine.cpp').write_text(prefix+tail)
def build():
 source()
 for name,src,mode in [('baseline939','baseline939',None),('baseline936','baseline936',None)]+[(f'mode{i}','engine',i)for i in range(1,5)]:
  args=['clang++','-O3','-std=c++17','-dynamiclib']+([f'-DMODE942={mode}']if mode else[])+[str(ROOT/f'scripts/a30_speed942_{src}.cpp'),'-o',str(G/f'{name}.dylib')];subprocess.run(args,check=True)
if __name__=='__main__':stage('stage1_build_prototypes',build)
