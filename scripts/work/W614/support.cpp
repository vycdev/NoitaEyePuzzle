// Simultaneously bound each missing-rank probability, floor and ceil at 2^-52.
#include <cstdint>
#include <ctime>
#include <iostream>
#include <cassert>
#include <algorithm>
using namespace std;
using ll=int64_t;
constexpr ll unit=1LL<<52;
int main(){
    int M[40],size=0;
    for(int u=1;u<82;u+=2)if(u!=41)M[size++]=u;
    int chart[83][82];
    for(int u=0;u<83;u++){
        int i=0;
        for(int y=0;y<83;y++)if(y!=u)chart[u][i++]=y;
        for(int v=0;v<83;v++)if(v!=u)for(int r=0;r<82;r++){
            int target=v-(u<v);
            assert((r<target)==(chart[u][r]<v) && (r==target)==(chart[u][r]==v));
        }
    }
    for(int n:{26,29})for(int a=1;a<=8;a++)for(int b=0;b<=7;b++){
        int z[29][29];
        for(int p=0;p<n;p++)for(int x=0;x<n;x++)z[p][x]=M[(a*p+b)%40]*x%82;
        for(int v=0;v<83;v++)if(v!=66){
            ll lo[29][2]={},hi[29][2]={};
            lo[0][66<v]=hi[0][66<v]=unit;
            for(int t=1;t<=135;t++){
                ll lower=0,upper=0;
                ll bot[29][2]={},top[29][2]={};
                for(int p=0;p<n;p++)for(int x=0;x<n;x++){
                    int r=(z[p][x]+17*t)%82;
                    for(int s=0;s<2;s++)if(r!=v-s){
                        int q=r<v-s;
                        bot[x][q]+=lo[p][s];top[x][q]+=hi[p][s];
                    }
                }
                for(int x=0;x<n;x++)for(int s=0;s<2;s++){
                    lower+=(lo[x][s]=bot[x][s]/n);
                    upper+=(hi[x][s]=(top[x][s]+n-1)/n);
                }
                assert(upper-lower<=2*n*t && upper<=unit+2*n*t);
                if(t==97||t==100||t==101||t==112||t==116||t==117||t==118||t==122||t==135)
                    cout<<lower<<" "<<upper<<" ";
            }
            cout<<"\n";
        }
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
