// One-thread exhaustive row-vector filter for the puzzle's Hill matrices.
#include <iostream>
#include <vector>
#include <chrono>
using namespace std;
int main(){
 int q,n,m,limit;double cap;cin>>q>>n>>m>>limit>>cap;
 vector<vector<int>> C(m,vector<int>(n));for(auto &c:C)for(int &x:c)cin>>x;
 long total=1;for(int i=0;i<n;i++)total*=q;
 auto start=chrono::steady_clock::now();vector<int>x(n);long tested=0;
 cout<<"[";bool first=true;
 for(long v=1;v<total;v++){
  if(v%4096==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){cout<<"]\nUNKNOWN "<<tested<<"\n";return 0;}
  long z=v;for(int j=0;j<n;j++){x[j]=z%q;z/=q;}
  bool ok=true;for(auto &c:C){int s=0;for(int j=0;j<n;j++)s+=x[j]*c[j];if(s%q>=limit){ok=false;break;}}
  tested++;if(ok){if(!first)cout<<",";cout<<v;first=false;}
 }
 cout<<"]\nCOMPLETE "<<tested<<"\n";
}
