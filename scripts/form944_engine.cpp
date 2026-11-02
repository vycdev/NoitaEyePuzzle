// Exact step923 action-table port. Search/crib enumeration below is919 unchanged
// except the action pointer selector. Base898 supplies routes and warmup tables.
#include "../results/small_key_solver_20261102/search898.cpp"
static int rule923;
static vector<unsigned char> table923;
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
extern "C" void init923(int A,int rule){
 init898(A);rule923=rule;
 if(rule==5)return; // Exact pinned B2 tables from898, with919 crib predicates.
 if(rule==2){table923.resize(12*1728*83);for(int a=0;a<12;a++)for(int c=0;c<1728;c++){int w[6],v=c;for(int j=5;j>=0;j--){int d=j<3?3:4;w[j]=v%d;v/=d;}make923(a,w,&table923[(a*1728+c)*83]);}}
 else{table923.resize(A*A*A*83);for(int a=0;a<A;a++)for(int x=0;x<A;x++)for(int y=0;y<A;y++){int w[6]={};w[a%6]=x;if(rule==4){w[0]=y;if(a%6==0&&x!=y)continue;}else w[(a+1)%6]=y;make923(a,w,&table923[((a*A+x)*A+y)*83]);}}
}
static void pointers923(const int*w,const unsigned char**ptr){if(rule923==5){pointers(w,ptr);return;}for(int a=0;a<alpha;a++){int ix=rule923==2?(a%12)*1728+code923(w):(a*alpha+w[a%6])*alpha+w[rule923==4?0:(a+1)%6];ptr[a]=&table923[ix*83];}}
extern "C" void expand923(const int*w,int m,int off,int*deck,int*actions){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int i,int j){return pair<int,int>{w[i],i}<pair<int,int>{w[j],j};});int t=0;for(int j:cs)for(int x=j;x<83;x+=6)deck[t++]=(m*x+off)%83;
 const unsigned char*ptr[30];pointers923(w,ptr);for(int a=0;a<alpha;a++)for(int p=0;p<83;p++)actions[a*83+ptr[a][p]]=p;
}
// Cache filtering is exactly the known-prefix predicates of labels919.
extern "C" int select923(const int*c,const int*k,const int*base,int*out,int n,void*){
 int count=0;for(int li=0;li<n;li++){int r=base[3*li],m=base[3*li+1],off=base[3*li+2];bool ok=true;
  for(int b=0;b<9&&ok;b++)for(int t=0;t<4;t++){bool have=true;for(int j=0;j<=t;j++)if(k[offs[b]+j]<0)have=false;if(!have)continue;
   int shift=0;for(int j=0;j<t;j++)shift+=k[offs[b]+j]+1;int want=(k[offs[b]+t]+shift)%alpha;int p=mod83(iroute[r][mod83(invs[m]*(c[offs[b]+t]-off))]-t);if(bank[p]!=want){ok=false;break;}}
  if(ok){copy(base+3*li,base+3*li+3,out+3*count);count++;}
 }return count;
}

extern "C" int labels919(const int* cipher,const int* known,int* out,uint64_t* stats){
 vector<array<int,3>> tests;
 for(int t=0;t<4;t++)for(int b=0;b<9;b++){
  int want=-1;bool have=known;
  if(known)for(int j=0;j<=t;j++)if(known[offs[b]+j]<0)have=false;
  if(have){int s=0;for(int j=max(0,t-3);j<t;j++)s+=known[offs[b]+j]+1;want=(known[offs[b]+t]+s)%alpha;}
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
static bool crib_eval(const int* cipher,const int* known,const int* offsetword,int nword,int r,int m,int off,const int* w,int* plain){
 const unsigned char* ptr[30];pointers923(w,ptr);int inv=invs[m];
 for(int b=0;b<9;b++){
  int last[83],pos[83];fill(last,last+83,-1);unsigned viable=65535u;
  int o=offs[b];
  for(int t=0;t<lens[b];t++){
   int c=cipher[o+t],p;
   if(last[c]<0){p=iroute[r][mod83(inv*(c-off))];last[c]=0;}else p=pos[c];
   for(int s=last[c];s<t;s++)p=s<3?(p+82)%83:ptr[plain[o+s-3]][p];
   last[c]=t;pos[c]=p;int idx=bank[p];if(idx<0)return false;
   int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=plain[o+j]+1;
   int a=(idx-shift)%alpha;if(a<0)a+=alpha;plain[o+t]=a;
   if(known&&known[o+t]>=0&&a!=known[o+t])return false;
   if(b==0&&offsetword){for(int j=max(0,t-nword+1);j<=min(15,t);j++)if(a!=offsetword[t-j])viable&=~(1u<<j);if(!viable)return false;}
  }
 }
 return true;
}
extern "C" int eval919(const int* c,const int* known,const int* ow,int nw,const int* w,int m,int off,int* pt){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int x,int y){return w[x]!=w[y]?w[x]<w[y]:x<y;});int r=0;for(;r<720;r++)if(equal(cs,cs+6,col[r]))break;
 return crib_eval(c,known,ow,nw,r,m,off,w,pt);
}
extern "C" int search919(const int* cipher,const int* known,const int* ow,int nw,const int* labels,int nl,double seconds,void (*emit)(const int*,const int*),uint64_t* stats){
 auto start=chrono::steady_clock::now();bool capped=false;uint64_t words=0,found=0;int w[8],plain[1027];
 for(int li=0;li<nl;li++){
  int r=labels[3*li],m=labels[3*li+1],off=labels[3*li+2];
  // H3's exact action class is1728 residues. Initial deck depends only
  // on this fixed route/m/off. Cache the FULL decode, emitting every key.
  vector<signed char> status(rule923==2?1728:0,-1);
  vector<vector<int>> accepted(rule923==2?1728:0);
  function<void(int,int)> visit=[&](int depth,int lo){
   if(capped)return;
   if(depth==6){
    if((words&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;return;}
    words++;bool ok;
    if(rule923==2){int c=code923(w);if(status[c]<0){ok=crib_eval(cipher,known,ow,nw,r,m,off,w,plain);status[c]=ok;if(ok)accepted[c]=vector<int>(plain,plain+1027);}else{ok=status[c];if(ok)copy(accepted[c].begin(),accepted[c].end(),plain);}}
    else ok=crib_eval(cipher,known,ow,nw,r,m,off,w,plain);
    if(ok){found++;w[6]=m;w[7]=off;emit(w,plain);}return;
   }
   int j=col[r][depth],low=lo+(depth&&col[r][depth-1]>j);
   for(int x=low;x<alpha;x++){w[j]=x;visit(depth+1,x);}
  };visit(0,0);if(capped)break;
 }
 stats[0]=words;stats[1]=found;stats[2]=capped;return (int)found;
}
