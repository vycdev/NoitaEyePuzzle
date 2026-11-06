// Literal forward paths certify physical-edge membership, without Eye data.
#include <iostream>
#include <vector>
#include <random>
using namespace std;
int main(){int k,N;cin>>k>>N;vector<int>ss(27),off(27);for(int&i:ss)cin>>i;for(int a=1;a<27;a++)off[a]=off[a-1]+ss[a-1];vector<vector<int>>need(N,vector<int>(3));for(auto&v:need)for(int&i:v)cin>>i; // raw left,right, required t (-1 means any)
 vector<vector<int>>w(N);vector<int>done(N);mt19937 rng(1133003000u+k);int left=N;
 for(int trial=0;trial<20000&&left;trial++){
 vector<int>r(27),word;int prev=-1;
 for(int t=0;t<=134&&left;t++){
 for(int i=0;i<N;i++)if(!done[i]&&(need[i][2]<0||need[i][2]==t)){
 int x=need[i][0],y=need[i][1],a=26,b=26;while(off[a]>x)a--;while(off[b]>y)b--;
 if(off[a]+r[a]!=x)continue;int inc=b==a?1:1+(b+1)*(prev+1)+(a+1)*(a+1)+k*b;
 if(off[b]+(r[b]+inc)%ss[b]!=y)continue;w[i]=word;w[i].push_back(a);w[i].push_back(b);done[i]=1;left--;
 }
 int a=rng()%27;for(int j=0;j<27;j++)r[j]=(r[j]+(j==a?1:1+(j+1)*(prev+1)+(a+1)*(a+1)+k*j))%ss[j];word.push_back(a);prev=a;
 }
 }
 cout<<"[";for(int i=0;i<N;i++){if(i)cout<<",";cout<<"[";for(int j=0;j<(int)w[i].size();j++){if(j)cout<<",";cout<<w[i][j];}cout<<"]";}cout<<"]\n";return left?2:0;
}
