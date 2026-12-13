// Simultaneous evaluation for all 83 starts. The poly() wrapper selects
// pre/post input functions, and offset 0..p-1 is always post-added.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using namespace std;
using byte_t=unsigned char;
using Panel=array<vector<int>,9>;
using State=array<byte_t,96>;
using Table=array<State,83>;
int p;
int mod(int x){return (x%p+p)%p;}
int power(int x,int k){
    int z=1;
    for(;k;k>>=1,x=x*x%p)if(k&1)z=z*x%p;
    return z;
}
struct Report {
    long long pass[9]={},hist[9]={},any[9]={};
    void add(const array<State,9>& y){
        for(int i=0;i<p;i++){
            int n=1;
            ++pass[0];
            for(int j=1;j<9;j++)if(y[0][i]==y[j][i]){
                if(n==j)++pass[j];
                ++n;
            }
            ++hist[n-1];
            // Largest equal-state group without anchoring E1.
            int high=n;
            for(int j=1;j+high<9;j++){
                int m=1;
                for(int l=j+1;l<9;l++)m+=y[j][i]==y[l][i];
                high=max(m,high);
            }
            ++any[high-1];
        }
    }
    void show(){
        for(auto a:{pass,hist,any})for(int j=0;j<9;j++)cout<<a[j]<<' ';
        cout<<endl;
    }
};
void walk(State &s,const vector<int>&r,const Table&tab){
    for(int i=0;i<p;i++)s[i]=i;
#ifdef __aarch64__
    if(p==83){
        auto a=vld1q_u8_x4(s.data());
        auto b=vld1q_u8_x2(s.data()+64);
        for(int x:r){
            const auto *v=tab[x].data();
            auto t=vld1q_u8_x4(v);
            auto u=vld1q_u8_x2(v+64);
            const auto d=vdupq_n_u8(64);
            for(int j=0;j<4;j++)a.val[j]=vqtbx2q_u8(vqtbl4q_u8(t,a.val[j]),u,vsubq_u8(a.val[j],d));
            for(int j=0;j<2;j++)b.val[j]=vqtbx2q_u8(vqtbl4q_u8(t,b.val[j]),u,vsubq_u8(b.val[j],d));
        }
        vst1q_u8_x4(s.data(),a);
        vst1q_u8_x2(s.data()+64,b);
        return;
    }
#endif
    for(int x:r)for(int j=0;j<p;j++)s[j]=tab[x][s[j]];
}
int main(){
    int e,kind,c0,c1,z0,z1;
    while(cin>>p>>e>>kind>>c0>>c1>>z0>>z1){
        assert(2<=p && p<=83);
        Panel s;
        for(auto &r:s){
            int n; cin>>n; r.resize(n);
            for(int &x:r){cin>>x;assert(0<=x && x<p);}
        }
        Report ans;
        Table tab={};
        for(int c=c0;c<c1;c++){
            int g[83];
            for(int i=0;i<p;i++)g[i]=c*power(i,e)%p;
            for(int z=z0;z<z1;z++){
                int before[83],after[83];
                for(int x=0;x<p;x++){
                    before[x]=kind==1?x:0;
                    after[x]=kind==1?z*x%p:kind==2?power((x+z)%p,3):x;
                }
                for(int b=0;b<p;b++){
                    for(int x=0;x<p;x++)
                        for(int h=0;h<p;h++)tab[x][h]=(g[(h+before[x])%p]+after[x]+b)%p;
                    array<State,9> out={};
                    for(int j=0;j<9;j++)walk(out[j],s[j],tab);
                    ans.add(out);
                }
            }
        }
        ans.show();
    }
}
