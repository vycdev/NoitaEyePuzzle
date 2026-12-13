// Anonymous simultaneous subsequences. Input includes just the three arms and
// their physically available wires. The common four signs are IDs 1..4.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <array>
using namespace std;
using Triple=array<int,3>;
struct Search {
 vector<int> t[3],x[3],path[3],out[3];
 int token[128]={},sign[84]={},demand[128][3]={},freq[84][3]={};
 int outA[84]={},outB[84]={};
 int order[3]={0,1,2};
 int limit[3],m,required,best;
 bool reverse;
 long long visits=0,passed=0,tries=0;
 void read(){
   cin>>m>>required>>best;
   for(int a=0;a<3;a++)for(auto *v:{&t[a],&x[a]}){
     int n;cin>>n;v->resize(n);
     for(auto& c:*v)cin>>c;
   }
   for(int j=1;j<=4;j++)sign[j]=token[j]=j;
   for(int a=0;a<3;a++)for(int c:t[a])freq[c][a]++;
   if(reverse)swap(order[0],order[2]);
 }
 bool bound(){
   // This optional pruning is disabled on the reverse check.
   int types=4,possible=0;
   for(int a=0;a<3;a++)for(int i=0;i<limit[a];i++){
     int g=x[a][i];
     if(g>4 && !demand[g][0]&&!demand[g][1]&&!demand[g][2])types++;
     demand[g][a]++;
   }
   for(int i=0;i<limit[2];i++)if(demand[x[2][i]][0]||demand[x[2][i]][1])possible++;
   bool ok=types<=m&&possible>=required;
   for(int a=0;a<3;a++)for(int i=0;i<limit[a];i++){
     int g=x[a][i];
     if(g<=4&&demand[g][a]>freq[g][a])ok=false;
     demand[g][a]=0;
   }
   return ok;
 }
 bool rec(int arm,int n,int lo){
   ++visits;
   if(arm==3){
     int count=0;
     for(int c=1;c<=m;c++)if(outA[c])count+=outB[c];
     if(count<required)return false;
     for(int j=0;j<3;j++){
       out[j]=path[j];
       if(reverse)std::reverse(out[j].begin(),out[j].end());
     }
     return true;
   }
   int a=order[arm];
   if(n==limit[a])return rec(arm+1,0,0);
   int g=x[a][reverse?limit[a]-1-n:n];
   // Earliest matching copy dominates later ones with the same outside status.
   // In reverse, latest dominates earlier even if the earlier one is inside.
   unsigned long long seen[2]={};
   for(int j=lo;j<=int(t[a].size())-limit[a]+n;j++){
     int idx=reverse?int(t[a].size())-1-j:j,c=t[a][idx];
     if(token[g]&&token[g]!=c)continue;
     if(sign[c]&&sign[c]!=g)continue;
     bool outside=a==0||idx>=2;
     auto &mask=seen[!reverse&&outside];
     if((mask>>c)&1)continue;
     mask|=1ULL<<c;
     bool fresh=!sign[c];
     token[g]=c;sign[c]=g;
     int &cnt=a==2?outB[c]:outA[c];
     cnt+=outside;
     path[a].push_back(idx);
     bool ok=rec(arm,n+1,j+1);
     path[a].pop_back();
     cnt-=outside;
     if(fresh)token[g]=sign[c]=0;
     if(ok)return true;
     if(reverse&&!fresh)return false;
   }
   return false;
 }
 void solve(){
   vector<Triple> sizes;
   for(int i=0;i<=min(t[0].size(),x[0].size());i++)
   for(int j=0;j<=min(t[1].size(),x[1].size());j++)
   for(int k=required;k<=min(t[2].size(),x[2].size());k++)if(8+i+j+k>best)
      sizes.push_back({i,j,k});
   auto total=[](Triple z){return z[0]+z[1]+z[2]+8;};
   sort(sizes.begin(),sizes.end(),[&](Triple a,Triple b){return total(a)>total(b);});
   bool improved=false;
   for(auto z:sizes){
      tries++;
      for(int a=0;a<3;a++)limit[a]=z[a];
      if(!reverse&&!bound())continue;
      if(reverse){
         // Independent pigeonhole test on both cut windows.
         unsigned __int128 glyphs=30;
         for(int a=0;a<3;a++)for(int j=0;j<limit[a];j++)glyphs|=((unsigned __int128)1)<<x[a][j];
         if(__builtin_popcountll(glyphs)+__builtin_popcountll(glyphs>>64)>m)continue;
         int matches=0;
         for(int j=0;j<limit[2];j++){
           bool present=false;
           for(int a=0;a<2;a++)present|=find(x[a].begin(),x[a].begin()+limit[a],x[2][j])!=x[a].begin()+limit[a];
           matches+=present;
         }
         if(matches<required)continue;
      }
      passed++;
      if(rec(0,0,0)){best=total(z);improved=true;break;}
   }
   cout<<best<<" "<<tries<<" "<<passed<<" "<<visits;
   if(improved)for(auto &u:out){cout<<" "<<u.size();for(int j:u)cout<<" "<<j;}
   cout<<endl;
 }
};
int main(int argc,char **argv){
 int id;
 while(cin>>id){
   Search s;s.reverse=argc>1;s.read();s.solve();
 }
 cerr<<double(clock())/CLOCKS_PER_SEC<<" CPU seconds\n";
}
