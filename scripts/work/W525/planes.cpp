// Optimistic halfspace relaxation for a fixed 3-way held sample.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
using P=array<double,4>;
using M=array<uint32_t,3>; // set bits = rejected points
int pop(unsigned x){return __builtin_popcount(x);}
int removed(M a){return pop(a[1])+pop(a[2]);}
P sub(P a,P b){
    for(int i=0;i<4;i++)a[i]-=b[i];
    return a;
}
P normal(P a,P b,P c){
    P h;
    for(int j=0;j<4;j++){
        int x=(j+1)%4,y=(j+2)%4,z=(j+3)%4;
        h[j]=(j%2?-1:1)*(a[x]*(b[y]*c[z]-c[y]*b[z])
          +a[y]*(b[z]*c[x]-c[z]*b[x])+a[z]*(b[x]*c[y]-c[x]*b[y]));
    }
    return h;
}
double dot(P a,P b){
    double s=0;
    for(int i=0;i<4;i++)s+=a[i]*b[i];
    return s;
}
int main(){
    int n,kmin,f;
    assert(cin>>n>>kmin>>f);
    assert(n>=2 && n<=32);
    vector<P> p(3*n);
    for(P& x:p)for(double& y:x){assert(cin>>y);assert(abs(y)<=16);}
    vector<M> v;
    int near=0,planes=0;
    bool rank=false;
    for(int i=0;i<3*n;i++)for(int j=0;j<i;j++)
    for(int l=0;l<j;l++)for(int m=0;m<l;m++){
        auto h=normal(sub(p[j],p[i]),sub(p[l],p[i]),sub(p[m],p[i]));
        M pos={},neg={};
        ++planes;
        for(int t=0;t<3*n;t++){
            double d=dot(h,sub(p[t],p[i]));
            // |coordinate difference| <=32. 24 determinant terms, <=16
            // floating operations along each path. 1e-6 covers 24*32^4*32*2^-53.
            if(abs(d)<=1e-6){
                near+=(t!=i && t!=j && t!=l && t!=m);
                if(t>=n)pos[t/n]|=1u<<(t%n),neg[t/n]|=1u<<(t%n);
            }else{
                rank=true;
                (d>0?pos:neg)[t/n]|=1u<<(t%n);
            }
        }
        for(M a:{pos,neg})if(pop(a[0])<=n-kmin)v.push_back(a);
    }
    assert(rank);
    sort(v.begin(),v.end());
    v.erase(unique(v.begin(),v.end()),v.end());
    sort(v.begin(),v.end(),[](M a,M b){return removed(a)>removed(b);});
    cout<<planes<<" planes, "<<near<<" extra boundary incidences, "<<v.size()<<" unique masks"<<endl;
    for(int k=n;k>=kmin;k--){
        vector<M> u;
        for(M a:v)if(pop(a[0])<=n-k)u.push_back(a);
        int mx=u.empty()?0:removed(u.front());
        cout<<k<<" "<<u.size()<<" "<<mx;
        // Two masks must jointly reject at least 2(n-f) controls.
        unsigned long long pairs=0;
        for(size_t i=0;i<u.size() && removed(u[i])>=n-f;i++){
            M a=u[i];
            for(size_t j=i;j<u.size() && removed(u[j])+removed(a)>=2*(n-f);j++){
                M b=u[j];
                ++pairs;
                if(pop(a[0]|b[0])<=n-k && pop(a[1]|b[1])>=n-f && pop(a[2]|b[2])>=n-f){
                    cout<<" possible "<<pairs;
                    for(auto x:{a,b})for(auto y:x)cout<<" "<<y;
                    cout<<endl;
                    return 0;
                }
            }
        }
        cout<<" excluded "<<pairs<<endl;
    }
}
