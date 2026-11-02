// Step938 independent scalar modular decoder. No production tables or imports.
#include <vector>
#include <array>
#include <algorithm>
#include <cstdint>
#include <chrono>
#include <cassert>
static int mod(int x,int n){int r=x%n;return r<0?r+n:r;}
static std::vector<std::array<int,5>> parts;
static std::vector<std::array<int,9>> gas;
static void init(){
 if(!parts.empty())return;
 for(int q=0;q<3125;q++){int v=q;std::array<int,5>a;for(int j=4;j>=0;j--){a[j]=v%5;v/=5;}bool ok=a[0]==0;int mx=0;for(int j=1;j<5;j++){if(a[j]>mx+1)ok=false;mx=std::max(mx,a[j]);}if(ok)parts.push_back(a);}
 for(int q=0;q<512;q++){std::array<int,9>a;int n=0;for(int j=0;j<9;j++){a[j]=(q>>(8-j))&1;n+=a[j];}if(n==4)gas.push_back(a);}
}
static int decode(int model,int &state,int d){
 if(d==0)return -1;int H=0,r=0,j=0,u=0,v=0,ui=0;std::array<int,9>a{};
 if(model==1)H=state;
 else if(model==2){r=state/27;j=state%27;H=(r+27*j)%82;int z=1;while(z*d%83!=1)z++;d=z;}
 else if(model==3)H=7*(state/3)+state%3;
 else if(model==4){ui=state/729;int k=0;for(u=1;u<27;u++)if(u%3){if(k++==ui)break;}v=state/27%27;r=state%27;H=r;}
 else if(model==5){r=state/3;j=state%3;H=r+27*j;}
 else if(model==11){for(int z=0;z<4;z++){a[z]=(state>>(3-z))&1;H+=a[z]*(1<<z);}}
 else if(model==12){a=gas[state];for(int z=0;z<9;z++)H+=(z+1)*a[z];}
 else if(model==13){a[0]=state/16;a[1]=state/4%4;a[2]=state%4;H=a[0]+4*a[1]+16*a[2];}
 else if(model==16)H=state;
 else if(model==17)H=state;
 else {assert(false);}
 int b=mod(55*(d-1-H),82);if(b>=27)return -1;
 if(model==1||model==3)state=b;
 else if(model==2)state=b*27+r;
 else if(model==4){int inv=1;while(u*inv%27!=1)inv++;int x=mod((b-v-r)*inv,27);state=ui*729+v*27+(u*x+v+r)/27;return x;}
 else if(model==5)state=b*3+(b==r?(j+1)%3:0);
 else if(model==11){a[b%4]+=1+b/4;while(*std::max_element(a.begin(),a.begin()+4)>1){int z=3;while(a[z]<2)z--;a[z]-=2;if(z>0)a[z-1]++;if(z<3)a[z+1]++;}state=0;for(int z=0;z<4;z++)state=2*state+a[z];}
 else if(model==12){auto c=a;for(int z=0;z<9;z++)if(a[z]&&!a[(z+1)%9]){c[z]=0;c[(z+1)%9]=1;}std::swap(c[b%9],c[3+b/9]);state=std::lower_bound(gas.begin(),gas.end(),c)-gas.begin();}
 else if(model==13){int factor=1;state=0;for(int z=2;z>=0;z--){int digit=z==0?b%3:z==1?b/3%3:b/9;state+=factor*(a[z]==digit?3:digit);factor*=4;}}
 else if(model==16){auto x=parts[state];int i=b%5,k=(i+1+b/5)%5;if(x[i]==x[k])x[i]=5;else {int old=x[k],to=x[i];for(auto &z:x)if(z==old)z=to;}std::array<int,5>y;for(int z=0;z<5;z++)y[(z+b/5)%5]=x[z];int names[6];std::fill(names,names+6,-1);int next=0;for(auto &z:y){int old=z;if(names[old]<0)names[old]=next++;z=names[old];}state=std::lower_bound(parts.begin(),parts.end(),y)-parts.begin();}
 else if(model==17){int x=std::min(4,state/5+b%3),y=std::min(4,state%5+b/3%3);if(x+y>=5){int q=std::min(x,y);x-=q;y-=q;}if(b/9==1)x=std::max(0,x-1);if(b/9==2)y=std::max(0,y-1);state=5*x+y;}
 return b;
}
static bool report_top_only=false;
static uint64_t hash60(int s,int k,int m,int h,const std::vector<int>&p){uint64_t v=1469598103934665603ULL;int key[]={s,k,m,h};for(int x:key)for(int j=0;j<4;j++){v^=(uint32_t(x)>>(j*8))&255;v*=1099511628211ULL;}for(int x:p){v^=x;v*=1099511628211ULL;}return v;}
extern "C" int recount60(int model,const int*ct,const int*len,int nb,const double*lm,double floor,const int*sp,int np,int*outkey,int*outpt,double*outscore,int cap,double seconds,uint64_t*info){
 init();auto start=std::chrono::steady_clock::now();std::fill(info,info+12,0);
 int ns=model==1||model==3?27:model==2?729:model==4?13122:model==5?81:model==11?16:model==12?126:model==13?64:model==16?52:25;int shifts=model==4?1:27;
 int n=0;std::vector<int>offset(nb);for(int b=0;b<nb;b++){offset[b]=n;n+=len[b];}
 // Independent scalar inverses and state updates, cached locally once per call.
 std::vector<int> ib(ns*83,-1),next(ns*83,-1);
 for(int s=0;s<ns;s++)for(int d=1;d<83;d++){int z=s,b=decode(model,z,d);ib[s*83+d]=b;next[s*83+d]=z;}
 std::vector<int>delta(6806*n),btext(n),plain(n);int inverse[83];
 for(int m=1;m<=82;m++){inverse[m]=1;while(inverse[m]*m%83!=1)inverse[m]++;}
 for(int m=1;m<83;m++)for(int h=0;h<83;h++){int ni=(m-1)*83+h;for(int b=0;b<nb;b++){int last=82;for(int j=0;j<len[b];j++){int t=offset[b]+j,y=mod((ct[t]-h)*inverse[m],83);delta[ni*n+t]=mod(y-last,83);last=y;}}}
 int found=0;std::vector<bool>naming_ok(6806,false);
 for(int s=0;s<ns;s++)for(int ni=0;ni<6806;ni++){
  if((info[1]&2047)==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>seconds){info[5]=1;return found;}
  info[0]+=shifts;info[1]++;bool good=true;
  for(int body=0;body<nb&&good;body++){int r=s;for(int t=offset[body];t<offset[body]+len[body];t++){int ix=r*83+delta[ni*n+t];int b=ib[ix];if(b<0){good=false;break;}btext[t]=b;r=next[ix];}}
  if(!good)continue;
  if(nb==9)for(int i=0;i<9&&good;i++)for(int j=i+1;j<9&&good;j++){int f=i<3&&j<3?24:i<3?2:i>=6?20:((i==4||i>=6)&&(j==4||j>=6))?9:5;for(int t=0;t<f;t++)if(btext[offset[i]+t]!=btext[offset[j]+t])good=false;if(btext[offset[i]+f]==btext[offset[j]+f])good=false;}
  if(!good)continue;info[9]++;naming_ok[ni]=true;
  for(int k=0;k<shifts;k++){
   for(int t=0;t<n;t++)plain[t]=mod(btext[t]-k,27);int m=ni/83+1,h=ni%83;info[2]++;uint64_t fp=hash60(s,k,m,h,plain);info[7]^=fp;info[8]+=fp;
   bool same=np>0;for(int z=0;z<np&&same;z++){const int*q=sp+5*z;for(int t=0;t<q[4];t++)if(plain[offset[q[0]]+q[1]+t]!=plain[offset[q[2]]+q[3]+t]){same=false;break;}}if(same)info[10]++;
   double score=0;for(int b=0;b<nb;b++)for(int t=0;t+3<len[b];t++){int p=offset[b]+t;score+=lm[plain[p]*19683+plain[p+1]*729+plain[p+2]*27+plain[p+3]];}
   if(score<floor){info[3]++;continue;}info[4]++;
   if(report_top_only){
    int key[4]={s,k,m,h},where=0;
    while(where<found && (outscore[where]>score || (outscore[where]==score && !std::lexicographical_compare(key,key+4,outkey+where*4,outkey+where*4+4))))where++;
    if(where>=cap)continue;
    int last=std::min(found,cap-1);for(int z=last;z>where;z--){std::copy(outkey+(z-1)*4,outkey+z*4,outkey+z*4);std::copy(outpt+(z-1)*n,outpt+z*n,outpt+z*n);outscore[z]=outscore[z-1];}
    std::copy(key,key+4,outkey+where*4);std::copy(plain.begin(),plain.end(),outpt+where*n);outscore[where]=score;found=std::min(cap,found+1);continue;
   }
   if(found==cap){info[6]=1;return found;}
   outkey[found*4]=s;outkey[found*4+1]=k;outkey[found*4+2]=m;outkey[found*4+3]=h;std::copy(plain.begin(),plain.end(),outpt+found*n);outscore[found]=score;found++;
  }
 }
 info[11]=std::count(naming_ok.begin(),naming_ok.end(),true);return found;
}
extern "C" int independent_tables938(int model,int ns,int*out){init();for(int s=0;s<ns;s++)for(int d=0;d<83;d++){int z=s;out[(s*83+d)*2]=decode(model,z,d);out[(s*83+d)*2+1]=z;}return 0;}

// Read-only report audit: top3 over ALL legal keys, no v3 acceptance/selection.
extern "C" int report938(int model,const int*ct,const int*len,int nb,const double*lm,int*keys,int*pt,double*scores,uint64_t*info){report_top_only=true;int n=recount60(model,ct,len,nb,lm,-1e100,nullptr,0,keys,pt,scores,3,120,info);report_top_only=false;return n;}
