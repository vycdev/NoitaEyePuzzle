// Independent verifier from written rule specification. Chronological face paths,
// no production previous-occurrence cache, rank counts or action tables imported.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;
typedef void(*emit_t)(const int*,int,int,const int*);
static emit_t callback;static int current_mul,current_off;
static int A,rule,B[83],rd[30],support[83],cols[6],initial[83],w[6],lens[9]={98,102,117,101,136,123,118,119,113},off[9];
static unsigned needed;
static vector<unsigned char> acts;static uint64_t nodes,legal;static bool capped;static double seconds;static chrono::steady_clock::time_point started;
static int mod(int x){return (x%83+83)%83;}
static vector<int> ordering(int n,int a,const int*k){
 vector<int>v(n);iota(v.begin(),v.end(),0);int z=a+k[a%6];
 if(rule==0)sort(v.begin(),v.end(),[&](int i,int j){return array<int,3>{gcd(i+1,z+1),(i+k[(a+1)%6])%n,i}<array<int,3>{gcd(j+1,z+1),(j+k[(a+1)%6])%n,j};});
 if(rule==1)for(int r=0;r<1+z%12;r++){vector<int>u;for(int i=0;i<(n+1)/2;i++){u.push_back(v[i]);if(i+(n+1)/2<n)u.push_back(v[i+(n+1)/2]);}v=u;}
 if(rule==2)for(int j=0;j<3;j++){
  for(int t=0;t<2;t++){int marker=n-2+t,d=1+(a+k[j+3*t])%(3+t),i=find(v.begin(),v.end(),marker)-v.begin();v.erase(v.begin()+i);v.insert(v.begin()+(i+d)%(n-1),marker);}
  int i=find(v.begin(),v.end(),n-2)-v.begin(),h=find(v.begin(),v.end(),n-1)-v.begin();if(i>h)swap(i,h);vector<int>u(v.begin()+h+1,v.end());u.insert(u.end(),v.begin()+i,v.begin()+h+1);u.insert(u.end(),v.begin(),v.begin()+i);v=u;
 }
 if(rule==3){vector<int>c(n+n%2);iota(c.begin(),c.end(),0);rotate(c.begin()+1,c.begin()+1+z%(c.size()-1),c.end());v.clear();for(int i=0;i<int(c.size())/2;i++)if(c[i]<n&&c[c.size()-1-i]<n){v.push_back(c[i]);v.push_back(c[c.size()-1-i]);}for(int i=0;i<n;i++)if(find(v.begin(),v.end(),i)==v.end())v.push_back(i);}
 if(rule==4){auto reverse4=[](int x){return ((x&1)<<3)|((x&2)<<1)|((x&4)>>1)|((x&8)>>3);};sort(v.begin(),v.end(),[&](int i,int j){return reverse4(i^((z+k[0])%16))<reverse4(j^((z+k[0])%16));});}
 if(rule==5){vector<int>c=v;rotate(c.begin(),c.begin()+k[(a+1)%6]%n,c.end());v.clear();bool used[14]={};for(int x:c){int y=(z-x)%n;if(y<0)y+=n;if(x!=y&&!used[x]&&!used[y]){used[x]=used[y]=true;v.push_back(x);v.push_back(y);}}for(int x=0;x<n;x++)if(!used[x])v.push_back(x);}
 return v;
}
static void make(int a,const int*k,unsigned char*out){
 int T[83];iota(T,T+83,0);vector<int>bank(rd,rd+14),outside;for(int i=0;i<83;i++)if(B[i]<0&&outside.size()<13)outside.push_back(i);
 for(auto &s:{bank,outside}){auto order=ordering(s.size(),a,k);for(int j=0;j<6;j+=2)swap(T[s[order[j]]],T[s[order[j+1]]]);}
 for(int i=0;i<83;i++)out[i]=T[mod(i-1)];
}
static int signature(const int*k){int c=0;for(int j=0;j<6;j++)c=c*(j<3?3:4)+k[j]%(j<3?3:4);return c;}
static const unsigned char* action(int a,int code){if(rule==2)return &acts[((a%12)*1728+code)*83];return &acts[((a*A+w[a%6])*A+w[rule==4?0:(a+1)%6])*83];}
static unsigned dependency(int a){unsigned m=1u<<(a%6);if(rule==0||rule==5)m|=1u<<((a+1)%6);if(rule==4)m|=1;return m;}
// Returns false only on a proved illegal reader; unknown bindings cannot prune.
static bool admissible(const int*ct,unsigned bound,int code,int*pt,int onlybody,int *best){
 needed=0;for(int bi=0;bi<9;bi++){int b=(bi+4)%9;
  if(onlybody>=0&&b!=onlybody)continue;int shift=0;bool blocked=false;int saved_site[83],saved_time[83];fill(saved_time,saved_time+83,-1);
  for(int t=0;t<lens[b];t++){
   int face=ct[off[b]+t],past=saved_time[face];int site=past<0?initial[face]:saved_site[face];
   for(int s=past<0?0:past;s<t;s++){
    int shifted=mod(site-1);
    if(s<3||!support[shifted]){site=shifted;continue;}
    int a=pt[off[b]+s-3];if(rule!=2&&(bound&dependency(a))!=dependency(a)){needed|=dependency(a)&~bound;blocked=true;break;}
    site=action(a,code)[site];
   }
   if(blocked)break;
   saved_time[face]=t;saved_site[face]=site;
   if(B[site]<0)return false;
   int a=(B[site]-shift)%A;if(a<0)a+=A;pt[off[b]+t]=a;shift+=a+1;if(t>=3)shift-=pt[off[b]+t-3]+1;
   if(best)best[b]=max(best[b],t+1);
  }
 }
 return true;
}
extern "C" unsigned long long audit969(const int*ct,int alpha,int which,int onlybody,double cap,emit_t emit,unsigned long long*stats,int*best){
 callback=emit;
 A=alpha;rule=which;seconds=cap;started=chrono::steady_clock::now();nodes=legal=0;capped=false;off[0]=0;for(int b=1;b<9;b++)off[b]=off[b-1]+lens[b-1];fill(best,best+9,0);fill(B,B+83,-1);fill(support,support+83,0);for(int a=0;a<A;a++)B[rd[a]=83*a/A]=a;for(int a=0;a<14;a++)support[rd[a]]=1;for(int i=0,n=0;i<83&&n<13;i++)if(B[i]<0){support[i]=1;n++;}
 if(rule==2){acts.resize(12*1728*83);for(int a=0;a<12;a++)for(int c=0;c<1728;c++){int k[6],z=c;for(int j=5;j>=0;j--){int d=j<3?3:4;k[j]=z%d;z/=d;}make(a,k,&acts[(a*1728+c)*83]);}}
 else{acts.resize(A*A*A*83);for(int a=0;a<A;a++)for(int x=0;x<A;x++)for(int y=0;y<A;y++){int k[6]={};k[a%6]=x;if(rule==4){if(a%6==0&&x!=y)continue;k[0]=y;}else k[(a+1)%6]=y;make(a,k,&acts[((a*A+x)*A+y)*83]);}}
 int pt[1027],inv[83];for(int m=1;m<83;m++)for(int x=1;x<83;x++)if(m*x%83==1)inv[m]=x;
 iota(cols,cols+6,0);uint64_t labels=0;
 do{
  int ir[83],p=0;for(int j:cols)for(int x=j;x<83;x+=6)ir[x]=p++;
  for(int m=1;m<83;m++)for(int q=0;q<83;q++){
   for(int y=0;y<83;y++)initial[y]=ir[mod((y-q)*inv[m])];
   bool ok=true;
   // First four emissions precede all actions; this superset filter is independent of word.
   for(int b=0;b<9&&ok;b++)if(onlybody<0||onlybody==b)for(int t=0;t<4;t++){if(B[mod(initial[ct[off[b]+t]]-t)]<0){ok=false;break;}best[b]=max(best[b],t+1);}
   if(!ok)continue;labels++;current_mul=m;current_off=q;
   if(rule==2){
    // For zero-preimage certificates we admit every residue signature, including
    // signatures without a route-compatible word. Zero in this superset is conclusive.
    for(int c=0;c<1728;c++){
     int residues[6],z=c;for(int j=5;j>=0;j--){int d=j<3?3:4;residues[j]=z%d;z/=d;}
     bool realizable=true;int previous=0;
     for(int d=0;d<6;d++){int j=cols[d],base=j<3?3:4,lo=previous+(d>0&&cols[d-1]>j);int x=lo+(residues[j]-lo%base+base)%base;if(x>=A){realizable=false;break;}previous=x;}
     if(!realizable)continue;nodes++;
     if(!admissible(ct,63,c,pt,onlybody,best))continue;
     function<void(int,int)>emitwords=[&](int depth,int previous){
      if(depth==6){legal++;if(callback)callback(w,current_mul,current_off,pt);return;}
      int j=cols[depth],base=j<3?3:4,lo=previous+(depth>0&&cols[depth-1]>j);
      for(int x=lo+(residues[j]-lo%base+base)%base;x<A;x+=base){w[j]=x;emitwords(depth+1,x);}
     };emitwords(0,0);
    }
   }else{
    function<void(unsigned)>dfs=[&](unsigned bound){
     if(capped)return;nodes++;
     if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-started).count()>seconds){capped=true;return;}
     int lower[6],upper[6],descent[6]={};for(int d=1;d<6;d++)descent[d]=descent[d-1]+(cols[d-1]>cols[d]);
     for(int d=0;d<6;d++){
      int j=cols[d];lower[j]=descent[d];upper[j]=A-1-(descent[5]-descent[d]);
      for(int e=0;e<6;e++)if(bound&(1u<<cols[e])){
       if(e<d)lower[j]=max(lower[j],w[cols[e]]+descent[d]-descent[e]);
       if(e>d)upper[j]=min(upper[j],w[cols[e]]-descent[e]+descent[d]);
      }
      if(lower[j]>upper[j])return;
     }
     if(!admissible(ct,bound,-1,pt,onlybody,best))return;
     if(bound==63){legal++;if(callback)callback(w,current_mul,current_off,pt); return;}
     unsigned choices=needed?needed:63u&~bound;int j=-1;
     for(int k=0;k<6;k++)if((choices&(1u<<k))&&(j<0||upper[k]-lower[k]<upper[j]-lower[j]))j=k;
     for(int x=lower[j];x<=upper[j];x++){w[j]=x;dfs(bound|(1u<<j));if(capped)return;}
    };dfs(0);
   }
   if(chrono::duration<double>(chrono::steady_clock::now()-started).count()>seconds)capped=true;if(capped)break;
  }
  if(capped)break;
 }while(next_permutation(cols,cols+6));
 stats[0]=nodes;stats[1]=labels;stats[2]=capped;stats[3]=legal;return legal;
}
