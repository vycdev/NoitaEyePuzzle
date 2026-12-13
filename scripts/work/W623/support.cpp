// Reference-key masks over source letters. Every feasible set has one least key.
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
#include <ctime>
using namespace std;
using mask=__uint128_t;
using Grid=array<unsigned,41>;
int f[64][41][82],g[64][41][82];
Grid allow[64];
int n,same,lower,reference,upper;
long long visits,local[65],possible[65];
vector<int> keys;
bool reach(const Grid &grid) {
    // All emissions are monotone in predecessor. Extrema attain both possible values.
    int lo=66,hi=66;
    mask seen=mask(1)<<66;
    for(int t=1;t<=135;++t){
        int l=83,h=-1;
        for(unsigned a=grid[t%41];a;a&=a-1){
            int d=(f[reference][t%41][__builtin_ctz(a)]+17*t)%82;
            int y=d+(d>=hi),z=d+(d>=lo);
            seen|=(mask(1)<<y)|(mask(1)<<z);
            l=min(l,y); h=max(h,z);
        }
        if(seen==(mask(1)<<83)-1) return true;
        lo=l; hi=h;
    }
    return false;
}
void extend_keys(const Grid &grid){
    int depth=keys.size();
    if(depth>1){
        ++local[depth];
        if(!reach(grid)) return;
        ++possible[depth];
        upper=max(upper,depth);
        if(depth==2 || depth>lower){
            cout<<"K";
            for(int k:keys) cout<<" "<<k;
            cout<<"\n";
        }
    }
    for(int j=keys.back()+1;j<64;++j){
        if(depth>1 && depth+64-j<=lower) break;
        if(++visits>10000000) throw 1;
        Grid next;
        bool ok=true;
        for(int t=0;t<41;++t)
            if(!(next[t]=grid[t]&allow[j][t])) {ok=false;break;}
        if(!ok) continue;
        keys.push_back(j);
        extend_keys(next);
        keys.pop_back();
    }
}
int main(int argc,char **argv){
    auto start=clock();
    n=atoi(argv[1]); same=atoi(argv[2]); lower=atoi(argv[3]);
    for(int k=0;k<64;++k) for(int t=0;t<41;++t)
        for(int x=0;x<82;++x) {
            int a=k/8+1,b=k%8+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2),z=2*((u+b*v+a)%41)+v;
            f[k][t][x]=z; g[k][t][z]=x;
        }
    bool capped=false;
    try{
        for(reference=0;reference<64;++reference){
            for(int k=reference;k<64;++k) for(int t=0;t<41;++t){
                allow[k][t]=0;
                for(int x=0;x<n;++x){
                    int y=g[k][t][f[reference][t][x]];
                    if(y<n && (!same || x==y)) allow[k][t]|=1u<<x;
                }
            }
            keys={reference};
            extend_keys(allow[reference]);
        }
    } catch(int){capped=true;}
    cout<<"END "<<visits<<" "<<capped<<" "<<upper<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
    for(int i=2;i<=upper+1;++i) cout<<"D "<<i<<" "<<local[i]<<" "<<possible[i]<<"\n";
}
