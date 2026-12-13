// Anonymous placement feasibility. Track exactly how many high-capacity
// segments of each height we have consumed. All fifteen entries distinguished.
#include <algorithm>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int FULL=32767;
const int length[]={5,10,10,9,10,15,7,11,11,10,9,9,16,16,15};
bitset<256> ok[FULL+1][16];
int cost[FULL+1][16],count_good[136][2][17],cyclic[136][2][17];
int n,q,r,wire[136];

void init(){
    q=n/15;r=n%15;
    for(int s=0;s<n;++s)for(int y=0;y<2;++y)for(int l=5;l<=16;++l){
        int h=q+y;
        if(s+h>n)continue;
        int a=0,b=0;
        for(int i=0;i<h;++i){
            int k=0;
            while(k<h){
                int z=(wire[s+(i+k)%h]+83-l)%83;
                if(z>=30 && z<68)break;
                ++k;
            }
            a=max(a,k);
            b+=(k>0);
        }
        count_good[s][y][l]=b;
        cyclic[s][y][l]=a;
    }
}

bool test(int k,bool scramble){
    for(int i=0;i<=FULL;++i)for(int j=0;j<=r;++j){
        ok[i][j].reset();
        cost[i][j]=999;
    }
    cost[0][0]=0;
    ok[0][0].set(0);
    for(int used=0;used<FULL;++used){
        int t=__builtin_popcount(used);
        for(int f=max(0,t+r-15);f<=min(t,r);++f){
            int s=q*t+f;
            for(int left=FULL^used;left;left&=left-1){
                int idx=__builtin_ctz(left),l=length[idx],next=used|(1<<idx);
                for(int y=0;y<=1;++y){
                    if(f+y>r || t+1-f-y>15-r)continue;
                    int good=count_good[s][y][l];
                    int cap=scramble?good:cyclic[s][y][l];
                    int &dst=cost[next][f+y];
                    dst=min(dst,cost[used][f]+q+y-good);
                    if(cap>=k/15)
                        ok[next][f+y]|=ok[used][f]<<((cap>k/15)?(y?16:1):0);
                }
            }
        }
    }
    for(int s=0;s+k<=n;++s){
        int extra[2]={0,0};
        for(int i=0;i<k%15;++i)++extra[(s+i)%15<r];
        for(int b=extra[1];b<=r;++b)for(int a=extra[0];a<=15-r;++a)
            if(ok[FULL][r][16*b+a])return true;
    }
    return false;
}
int main(){
    while(cin>>n){
        for(int j=0;j<n;++j)cin>>wire[j];
        init();
        int a,b,z;
        cin>>a>>b>>z;
        for(int v=0;v<=1;++v){
            assert(test(v?b:a,v));
            assert(!test((v?b:a)+1,v));
            assert(cost[FULL][r]==z);
        }
        cout<<n<<" checked\n";
    }
}
