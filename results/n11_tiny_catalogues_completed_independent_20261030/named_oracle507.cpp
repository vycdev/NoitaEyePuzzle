// Separate unpruned named-key oracle, intentionally no canonical prefix filter.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
int main(){
 int n,a,b;cin>>n>>a>>b;if(n>5||a>3)return 2;vector<vector<int>>ct(b);for(auto&row:ct){int l;cin>>l;row.resize(l);for(int&v:row)cin>>v;}
 vector<vector<int>>trans;for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){vector<int>t(n);iota(t.begin(),t.end(),0);swap(t[x],t[y]);trans.push_back(t);}
 vector<int>r(n);iota(r.begin(),r.end(),0);long long attempted=0,legal=0,valid=0;
 do{vector<int>R(r.begin(),r.begin()+a);bool sortedTail=true;for(int i=a+1;i<n;i++)if(r[i-1]>r[i])sortedTail=false;if(!sortedTail)continue;
 vector<int>S(n);iota(S.begin(),S.end(),0);do{
 vector<int>sel(a);auto loop=[&](auto&&self,int j)->void{
 if(j<a){for(int k=0;k<(int)trans.size();k++){sel[j]=k;self(self,j+1);}return;}++attempted;
 vector<vector<int>>u(a,vector<int>(n));for(int k=0;k<a;k++)for(int z=0;z<n;z++)u[k][z]=S[trans[sel[k]][z]];
 for(int k=0;k<a;k++)for(int rb:R)if(u[k][rb]==R[k])return;++legal;
 string named;bool ok=true;for(auto&row:ct){vector<int>D(n);iota(D.begin(),D.end(),0);for(int symbol:row){
  vector<int>bank;for(int reader:R)bank.push_back(D[reader]);auto it=find(bank.begin(),bank.end(),symbol);if(it==bank.end()){ok=false;break;}int k=it-bank.begin();named.push_back('0'+k);vector<int>next;for(int z:u[k])next.push_back(D[z]);D=next;
 }if(!ok)break;}if(!ok)return;++valid;
 int map[3]={-1,-1,-1},next=0;string canonical;for(char c:named){int k=c-'0';if(map[k]<0)map[k]=next++;canonical.push_back('0'+map[k]);}
 cout<<canonical<<'\t';for(int v:R)cout<<v;cout<<'\t';for(int v:S)cout<<v;cout<<'\t';for(int k=0;k<a;k++){if(k)cout<<',';cout<<sel[k];}cout<<'\n';
 };loop(loop,0);
 }while(next_permutation(S.begin(),S.end()));
 }while(next_permutation(r.begin(),r.end()));
 cerr<<"{\"complete\":true,\"attempted\":"<<attempted<<",\"legal\":"<<legal<<",\"survivors\":"<<valid<<"}\n";
}
