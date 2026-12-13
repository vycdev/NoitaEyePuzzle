// Two finite searches: fail-first binary word compatibility versus direct DFS.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <numeric>
using namespace std;
struct Bits{
 unsigned long long m[3]={};
 void add(int i){m[i/64]|=1ULL<<(i%64);}
 int pop(){for(int i=0;i<3;i++)if(m[i]){int k=__builtin_ctzll(m[i]);m[i]&=m[i]-1;return k+64*i;}return -1;}
 int count()const{return __builtin_popcountll(m[0])+__builtin_popcountll(m[1])+__builtin_popcountll(m[2]);}
 bool filter(const Bits& y){
   for(int i=0;i<3;i++)m[i]&=y.m[i];
   return m[0]|m[1]|m[2];
 }
};
using Dom=array<Bits,12>;
vector<int> s[12],y[2];
int pos[12],saved[12],lens[12],stopAt[12];
bool ordered,dumpTuples;
int p,q,m,da,db,task;
long long visits,full,qualified;
int v(int i,int k){return y[i/6][k];}
void score(){
 ++full;
 bool seen[128]={};
 for(int i:{0,1,3,4,5})if(pos[i]>=0)
 for(int k=0;k<lens[i];k++)seen[v(i,pos[i]+k)]=true;
 int hits=0;
 for(int i=7;i<12;i++)if(pos[i]>=0)for(int k=0;k<lens[i];k++)hits+=seen[v(i,pos[i]+k)];
 if(hits>=2){
   if(!qualified)copy(pos,pos+12,saved);
   if(dumpTuples){cout<<"@ ";for(int a:pos)cout<<a<<" ";cout<<"\n";}
   ++qualified;
 }
}
Bits rel[12][136][12];
Dom start;
bool fits(int i,int a,int j,int b){
 if(i/6==j/6 && i!=j){
   if(a+lens[i]>b&&b+lens[j]>a)return false;
   if(ordered&&((i<j)!=(a<b)))return false;
 }
 for(int u=0;u<lens[i];u++)for(int w=0;w<lens[j];w++)
    if(v(i,a+u)==v(j,b+w)&&s[i][u]!=s[j][w])return false;
 return true;
}
void build(){
 start=Dom{};
 for(int i=0;i<12;i++)if(i!=2&&i!=6)for(int a=0;a<stopAt[i];a++){
   if(fits(i,a,i,a)&&fits(i,a,2,da)&&fits(i,a,6,db))start[i].add(a);
 }
 for(int i=0;i<12;i++){
   Bits x=start[i];int a;
   while((a=x.pop())!=-1)for(int j=0;j<12;j++)if(j!=i){
     auto& opt=rel[i][a][j];opt=Bits{};
     Bits z=start[j];int b;
     while((b=z.pop())!=-1)if(fits(i,a,j,b))opt.add(b);
   }
 }
}
void csp(int mask,const Dom& d){
 ++visits;
 if(!mask){score();return;}
 int best=200,k=-1;
 for(int z=mask;z;z&=z-1){
   int i=__builtin_ctz(z),n=d[i].count();
   if(n<best||(n==best&&lens[i]>lens[k]))k=i,best=n;
 }
 mask^=1<<k;
 Bits x=d[k];int a;
 while((a=x.pop())!=-1){
   Dom next=d;
   bool ok=true;
   for(int z=mask;z;z&=z-1){
     int i=__builtin_ctz(z);
     if(!next[i].filter(rel[k][a][i])){ok=false;break;}
   }
   if(ok){pos[k]=a;csp(mask,next);}
 }
 pos[k]=-1;
}
// Independent verification using occupied cells and a stack of used glyph letters.
int letter[128],uses[128],occupied[2][136];
bool put(int i,int a){
 int *taken=occupied[i/6];
 int k=0;
 for(;k<lens[i];k++){
   int c=v(i,a+k);
   if(taken[a+k]||(uses[c]&&letter[c]!=s[i][k]))break;
   uses[c]++;letter[c]=s[i][k];taken[a+k]=1;
 }
 if(k==lens[i]){pos[i]=a;return true;}
 while(k--){uses[v(i,a+k)]--;taken[a+k]=0;}
 return false;
}
void undo(int i,int a){
 for(int k=0;k<lens[i];k++){uses[v(i,a+k)]--;occupied[i/6][a+k]=0;}
 pos[i]=-1;
}
void direct(int mask){
 ++visits;
 if(!mask){score();return;}
 int k=-1,small=1000;Bits options;
 for(int z=mask;z;z&=z-1){
   int i=__builtin_ctz(z),lo=0,hi=stopAt[i];
   if(ordered)for(int j=i/6*6;j<i/6*6+6;j++)if(pos[j]>=0){
     if(j<i)lo=max(lo,pos[j]+lens[j]);else hi=min(hi,pos[j]-lens[i]+1);
   }
   Bits candidate;int n=0;
   for(int a=lo;a<hi&&n<=small;a++)if(put(i,a)){
     undo(i,a);candidate.add(a);n++;
   }
   if(!n)return;
   if(n<small){small=n;k=i;options=candidate;}
 }
 int a;
 while((a=options.pop())!=-1){assert(put(k,a));direct(mask^(1<<k));undo(k,a);}
}
int main(int argc,char**argv){
 bool replay=argc>1&&argv[1][0]!='0';dumpTuples=argc>2;
 int budget;
 while(cin>>task>>m>>p>>q>>da>>db>>ordered>>budget){
   for(int i=0;i<12;i++){cin>>lens[i];s[i].resize(lens[i]);for(int &c:s[i])cin>>c;}
   for(auto &r:y){int n;cin>>n;assert(n<=135);r.resize(n);for(int &c:r)cin>>c;}
   for(int i=0;i<12;i++)stopAt[i]=int(y[i/6].size())-lens[i]+1;
   visits=full=qualified=0;
   fill(pos,pos+12,-1);
   bool legal=true;
   for(int k=0;k<4;k++)legal&=v(2,da+k)==v(6,db+k);
   if(legal&&put(2,da)){
     if(put(6,db)){
       if(!replay)build();
       for(int mask=0;mask<4096;mask++)if(!(mask&68)&&__builtin_popcount(mask)==10-budget){
         if(replay)direct(mask);else csp(mask,start);
       }
       undo(6,db);
     }
     undo(2,da);
   }
   cout<<full<<" "<<qualified<<" "<<visits;
   if(qualified)for(int a:saved)cout<<" "<<a;
   cout<<endl;
 }
 cerr<<double(clock())/CLOCKS_PER_SEC<<" CPU seconds\n";
}
