// Each domain is the slack before the word, measured from payload start.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
using Dom=array<Bits,12>;
Bits low(int n){return (Bits(1)<<n)-1;}
int sizeOf(Bits m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
int first(Bits m){return (uint64_t)m?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);}
struct Word {int off;vector<int> s;};
Word words[12];
vector<int> row[2];
Bits compat[12][128][12],stem[2][128];
Dom init;
int mode,quota,gap,solution[12];
long long nodes;
int glyph(int w,int d,int j){return row[w/6][words[w].off+d+j];}
bool consistent(int a,int d,int b,int e){
 for(int i=0;i<int(words[a].s.size());i++)
 for(int j=0;j<int(words[b].s.size());j++)
   if(words[a].s[i]!=words[b].s[j] && glyph(a,d,i)==glyph(b,e,j))return false;
 return true;
}
void build(){
 for(int i=0;i<12;i++){
   init[i]=0;
   int end=6*(i/6)+5;
   int n=int(row[i/6].size())-words[end].off-int(words[end].s.size());
   assert(n<127);
   for(int d=0;d<=n;d++)if(consistent(i,d,i,d))init[i]|=Bits(1)<<d;
 }
 fill_n(stem[0],128,0);fill_n(stem[1],128,0);
 for(int i=0;i<12;i++)for(Bits x=init[i];x;x&=x-1){
   int d=first(x);
   for(int j=0;j<12;j++){
     Bits &m=compat[i][d][j];m=0;
     if(i==j)continue;
     for(Bits y=init[j];y;y&=y-1){
       int e=first(y);
       if(i/6==j/6 && ((j>i && e<d)||(j<i && e>d)))continue;
       if(!consistent(i,d,j,e))continue;
       m|=Bits(1)<<e;
       if((i==2&&j==6)||(i==6&&j==2)){
         bool ok=true;
         for(int k=0;k<4;k++)ok &= glyph(i,d,k)==glyph(j,e,k);
         if(ok)stem[i/6][d]|=Bits(1)<<e;
       }
     }
   }
 }
}
bool complete(const Dom &dom){
 Bits any=0,outside=0;
 int all=0,clean=0;
 for(int i=0;i<12;i++){
   int d=first(dom[i]);solution[i]=d+words[i].off;
   for(int j=0;j<int(words[i].s.size());j++){
     Bits bit=Bits(1)<<glyph(i,d,j);
     if(i<6){any|=bit;if(i!=2)outside|=bit;}
     else {all+=bool(any&bit);clean+=(i!=6&&bool(outside&bit));}
   }
 }
 return !quota||(all>=4&&clean>=2);
}
bool dfs(const Dom &dom,int left){
 ++nodes;
 if(!left)return complete(dom);
 int k=-1,best=200;
 for(int i=0;i<12;i++)if(left>>i&1){
   int n=sizeOf(dom[i]);
   if(n<best||(n==best&&words[i].s.size()>words[k].s.size()))k=i,best=n;
 }
 left^=1<<k;
 for(Bits x=dom[k];x;x&=x-1){
   int d=first(x);Dom a=dom;a[k]=Bits(1)<<d;
   bool good=true;
   for(int j=0;j<12;j++)if(left>>j&1){
     a[j]&=compat[k][d][j];
     if(k/6==j/6 && gap<128){
       if(j>k)a[j]&=low(min(127,d+(j-k)*gap+1));
       else a[j]&=~low(max(0,d-(k-j)*gap));
     }
     if(!a[j]){good=false;break;}
   }
   if(good && dfs(a,left))return true;
 }
 return false;
}
int main(){
 int task,p,q,n;
 while(cin>>task>>mode>>p>>q){
   for(int i=0;i<12;i++){
     Word &w=words[i];
     cin>>n;w.s.resize(n);for(int &c:w.s)cin>>c;
     w.off=i%6?words[i-1].off+int(words[i-1].s.size()):0;
   }
   for(auto &r:row){cin>>n;r.resize(n);for(int &v:r)cin>>v;}
   build();
   for(quota=0;quota<3;quota++){
     Dom a=init;
     if(quota==2){
       for(int i:{2,6})for(Bits x=init[i];x;x&=x-1){
         int d=first(x);
         compat[i][d][8-i]=stem[i/6][d];
         if(!stem[i/6][d])a[i]^=Bits(1)<<d;
       }
     }
     auto run=[&](int g){
       gap=g;nodes=0;
       bool ok=dfs(a,4095);
       cout<<task<<" "<<mode<<" "<<p<<" "<<q<<" "<<quota<<" "<<gap<<" "<<nodes<<" "<<ok;
       if(ok)for(int v:solution)cout<<" "<<v;
       cout<<endl;
       return ok;
     };
     int lo=-1,hi=129;
     for(int g:{0,1,2,4,8,128}){if(run(g))hi=min(g,hi);else lo=g;}
     if(hi<129)while(hi-lo>1){
       int mid=(hi+lo)/2;
       if(run(mid))hi=mid;else lo=mid;
     }
   }
 }
 cerr<<double(clock())/CLOCKS_PER_SEC<<" CPU seconds\n";
}
