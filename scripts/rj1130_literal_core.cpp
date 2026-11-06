// Independent physical PUSH checker, including all choices at unobserved clocks.
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;using V=vector<int>;
int n,A,H;vector<V> push;V cy,keep;long long nodes=0;double cap;bool capped=false;chrono::steady_clock::time_point start;
bool go(int t,const V&pos){if((++nodes%1024)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){capped=true;return false;}if(t==H)return true;
 for(int a=0;a<A;a++){if(keep[t]&&pos[cy[t]]!=a)continue;V next(n);for(int g=0;g<n;g++)next[g]=push[a][pos[g]];if(go(t+1,next))return true;if(capped)return false;}return false;}
int main(){cin>>n>>A>>cap>>H;cy.resize(H);keep.resize(H);for(int&x:cy)cin>>x;for(int&x:keep)cin>>x;push.assign(A,V(n));for(int a=0;a<A;a++)for(int dst=0;dst<n;dst++){int src;cin>>src;push[a][src]=dst;}start=chrono::steady_clock::now();int tested=0;bool found=false;for(int u=1;u<n;u++){if(gcd(u,n)!=1)continue;for(int v=0;v<n;v++){V pos(n);for(int site=0;site<n;site++)pos[(u*site+v)%n]=site;tested++;if(go(0,pos)){found=true;goto done;}if(capped)goto done;}}done:cout<<"{\"status\":\""<<(capped?"CAPPED":found?"SAT":"UNSAT")<<"\",\"tested\":"<<tested<<",\"nodes\":"<<nodes<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";}
