// Exact two-rotor projection. All other rotors are irrelevant to these cells.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int main(){int k,N;cin>>k>>N;vector<int>s(27),off(27);for(int&i:s)cin>>i;for(int j=1;j<27;j++)off[j]=off[j-1]+s[j-1];cout<<"[";
for(int ii=0;ii<N;ii++){
 int x,y,lo,hi;cin>>x>>y>>lo>>hi;int a=26,b=26;while(off[a]>x)a--;while(off[b]>y)b--;int ma=s[a],mb=s[b],D=ma*mb*28;vector<vector<int>>parent(hi+1,vector<int>(D,-1)),letter(hi+1,vector<int>(D,-1));vector<int>cur{0};parent[0][0]=0;int win=-1,wt=-1;
 for(int t=0;t<=hi;t++){
  if(t>=lo)for(int z:cur){int p=z%28-1,q=z/28,rb=q%mb,ra=q/mb;int inc=a==b?1:1+(b+1)*(p+1)+(a+1)*(a+1)+k*b;if(off[a]+ra==x&&off[b]+(rb+inc)%mb==y){win=z;wt=t;break;}}
  if(win>=0||t==hi)break;vector<int>nxt;
  for(int z:cur){int p=z%28-1,q=z/28,rb=q%mb,ra=q/mb;for(int c=0;c<27;c++){
   int ia=a==c?1:1+(a+1)*(p+1)+(c+1)*(c+1)+k*a;int ib=b==c?1:1+(b+1)*(p+1)+(c+1)*(c+1)+k*b;int dest=(((ra+ia)%ma)*mb+(rb+ib)%mb)*28+c+1;
   if(parent[t+1][dest]<0){parent[t+1][dest]=z;letter[t+1][dest]=c;nxt.push_back(dest);}
  }}cur.swap(nxt);
 }
 if(ii)cout<<",";
 if(win<0)cout<<"null";
 else{vector<int>w;for(int t=wt;t>0;t--){w.push_back(letter[t][win]);win=parent[t][win];}reverse(w.begin(),w.end());w.push_back(a);w.push_back(b);cout<<"[";for(int j=0;j<(int)w.size();j++){if(j)cout<<",";cout<<w[j];}cout<<"]";}
}cout<<"]\n";
}
