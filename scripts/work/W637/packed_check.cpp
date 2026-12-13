// Forward DFS per raw window. Direct cross test against all compatible A parses.
#include <iostream>
#include <vector>
#include <cassert>
#include <cstring>
#include <ctime>
using namespace std;
struct Parse {int panel,n; int tok[45],glyph[45];};
vector<Parse> A;
vector<int> words[2][6],panel[9];
long long pairs,joint,cnt[2],hist[2][45];
int typ[10000],rev[128];
Parse path;
int side,off;
void emit(int n){
 ++cnt[side];++hist[side][n];path.n=n;
 if(!side){A.push_back(path);return;}
 for(const auto &a:A){
   if(a.panel==path.panel)continue;
   ++pairs;
   bool ok=true;
   for(int i=0;i<a.n;i++){
     int g=a.glyph[i],v=a.tok[i];
     if((typ[v] && typ[v]!=g+1)||(rev[g] && rev[g]!=v)){ok=false;break;}
   }
   joint+=ok;
 }
}
void dfs(int w,int i,int n,int last,int flag){
 if(w==6){emit(n);return;}
 auto &s=words[side][w];
 if(i==int(s.size())){dfs(w+1,0,n,last,flag);return;}
 auto &r=panel[path.panel];
 if(off+n>=int(r.size()))return;
 int g=r[off+n];
 for(int k=1;k<=2 && i+k<=int(s.size());k++){
   int c=s[i]*64+(k==1?0:s[i+1]);
   int f=last==c?1-flag:0,v=2*c+f;
   assert(v>0&&v<10000);
   if((typ[v] && typ[v]!=g+1)||(rev[g] && rev[g]!=v))continue;
   int old=typ[v];typ[v]=g+1;rev[g]=v;
   path.tok[n]=v;path.glyph[n]=g;
   dfs(w,i+k,n+1,c,f);
   if(!old)typ[v]=rev[g]=0;
 }
}
int main(){
 for(auto &s:words)for(auto &w:s){
   int n;cin>>n;w.resize(n);for(int &v:w)cin>>v;
 }
 for(auto &r:panel){
   int n;cin>>n;r.resize(n);for(int &v:r)cin>>v;
 }
 for(side=0;side<2;side++)for(int p=0;p<9;p++){
   path.panel=p;
   for(off=0;off<int(panel[p].size());off++)dfs(0,0,0,-1,0);
 }
 cout<<cnt[0]<<" "<<cnt[1]<<" "<<pairs<<" "<<joint<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 for(auto &h:hist){for(auto v:h)cout<<v<<" ";cout<<"\n";}
}
