// Independent literal rotor-path enumeration for physical-cell certificates.
#include <iostream>
#include <vector>
#include <numeric>
#include <chrono>
using namespace std;
int n,A,H;vector<int>sz,off,ct,word,winword;int K,U,V;bool capped=false;long long nodes=0;double cap;chrono::steady_clock::time_point start;
int inv(int u){for(int j=1;j<n;j++)if(u*j%n==1)return j;return -1;}
bool dfs(int t,int prev,const vector<int>&r,int ui){
 if((++nodes&8191)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){capped=true;return false;}
 if(t==H){winword=word;return true;}
 int first=0,last=A-1;
 if(ct[t]>=0){int x=(ui*(ct[t]-V)%n+n)%n;first=A-1;while(off[first]>x)first--;last=first;if(off[first]+r[first]!=x)return false;}
 for(int a=first;a<=last;a++){vector<int>rr(A);for(int j=0;j<A;j++)rr[j]=(r[j]+(j==a?1:1+(j+1)*(prev+1)+(a+1)*(a+1)+K*j))%sz[j];word.push_back(a);bool yes=dfs(t+1,a,rr,ui);word.pop_back();if(yes)return true;if(capped)return false;}
 return false;
}
int main(){cin>>n>>A>>H>>cap;sz.resize(A);off.resize(A);ct.resize(H);for(int&i:sz)cin>>i;for(int j=1;j<A;j++)off[j]=off[j-1]+sz[j-1];for(int&i:ct)cin>>i;start=chrono::steady_clock::now();int tested=0;bool found=false;
for(K=0;K<4&&!found&&!capped;K++)for(U=1;U<n&&!found&&!capped;U++)if(gcd(U,n)==1)for(V=0;V<n&&!found&&!capped;V++){tested++;vector<int>r(A);if(dfs(0,-1,r,inv(U))){found=true;break;}}
cout<<"{\"status\":\""<<(capped?"CAPPED":found?"SAT":"UNSAT")<<"\",\"tested\":"<<tested<<",\"nodes\":"<<nodes;
if(found){cout<<",\"key\":["<<K-1<<","<<U-1<<","<<V<<"],\"word\":[";for(int j=0;j<(int)winword.size();j++){if(j)cout<<",";cout<<winword[j];}cout<<"]";}cout<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
