// Second route: try each changed draw by materializing its prefix then
// consuming every remainder until first completion or an exhausted row.
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <ctime>
using L=long long;
constexpr L p=2147483647;
int main(){
    clock_t start=clock();
    int n,r,f,h,e,d;
    L tests=0,hits=0;
    while(scanf("%d%d%d%d%d%d",&n,&r,&f,&h,&e,&d)==6){
        int seq[4096]{},k=d-e;
        assert(k<=4096);
        L x=234899046;
        for(int i=1;i<d;i++) x=(x+(-x*5790%16807+16807)%16807*p)/16807;
        for(int j=0;j<k;j++){
            L y=(n-r)*x;
            seq[j]=y/p+(r && 2*(y%p)>p);
            x=x*16807%p;
        }
        bool prior[83]{};
        if(h>=0)prior[h]=true;
        int need=82-f;
        for(int i=0;i<k && need>0;i++){
            // Each trial starts from the same unaltered prefix.
            for(int z=0;z<n;z++) if(z!=seq[i]){
                ++tests;
                bool used[83];std::copy_n(prior,83,used);
                int remain=need-!used[z];
                used[z]=true;
                int j=i+1;
                for(;j<k && remain;j++){
                    int v=seq[j];
                    remain-=!used[v];
                    used[v]=true;
                }
                if(!remain && j==k){printf("%d %d ",d-1-i,z);++hits;}
            }
            need-=!prior[seq[i]];
            prior[seq[i]]=true;
        }
        puts("");
        assert(clock()-start<1500.0*CLOCKS_PER_SEC);
    }
    fprintf(stderr,"%lld %lld %.6f\n",tests,hits,double(clock()-start)/CLOCKS_PER_SEC);
}
