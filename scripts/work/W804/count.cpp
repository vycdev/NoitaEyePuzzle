// Count exceptions for the whole packet, disjoint parity choices and
// complete subsets. Independent summation vs direct event counting.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <ctime>
#include <vector>
using namespace std;
using U=unsigned;
struct Obs{int p,bit; U allowed;};
int main(){
    int n,m,N;
    while(scanf("%d%d%d",&n,&m,&N)==3){
        double start=double(clock())/CLOCKS_PER_SEC;
        vector<Obs> obs[84];
        assert(n<=9 && m<=30);
        for(int i=0;i<N;i++){
            int p,g,t;U mask;
            int k=scanf("%d%d%d%u",&p,&g,&t,&mask);
            assert(k==4 && 0<=p && p<n && 0<=g && g<84);
            obs[g].push_back({p,t&1,mask});
        }
        int totals[512]{},check[512]{},loss=0;
        bool subset[512]{};
        fill_n(subset,1<<n,true);
        for(int g=0;g<84;g++)if(!obs[g].empty()){
            int w=m+(g==83);
            int per[31][9][2]{};
            U legal[9]{};
            fill_n(legal,n,(1u<<w)-1);
            for(auto o:obs[g]){
                for(int h=0;h<w;h++)per[h][o.p][o.bit]+=!(o.allowed&(1u<<h));
                legal[o.p]&=o.allowed;
            }
            int full=9999,best[512],tmp[512],direct[512];
            bool supports[512]{};
            fill_n(best,1<<n,9999);
            fill_n(direct,1<<n,9999);
            for(int h=0;h<w;h++){
                int sum=0;
                tmp[0]=0;
                for(int p=0;p<n;p++){
                    int a=per[h][p][0],b=per[h][p][1];
                    sum+=a+b;
                    for(int i=0;i<(1<<p);i++){
                        tmp[i+(1<<p)]=tmp[i]+b;
                        tmp[i]+=a;
                    }
                }
                full=min(full,sum);
                for(int i=0;i<(1<<n);i++)best[i]=min(best[i],tmp[i]);
                int misses=0,clean=(1<<n)-1;
                // Alternative computation using an integer bit field
                // for each parity selection. Pack eight lanes per word.
                array<unsigned long long,64> count{};
                for(auto o:obs[g])if(!(o.allowed&(1u<<h))){
                    misses++;
                    clean&=~(1<<o.p);
                    unsigned long long lanes=0;
                    for(int i=0;i<8;i++)if(((i>>o.p)&1)==o.bit)lanes|=1ull<<(8*i);
                    for(int i=0;i<(1<<n);i+=8){
                        auto add=o.p<3?lanes:(((i>>o.p)&1)==o.bit?0x0101010101010101ull:0ull);
                        count[i/8]+=add;
                    }
                }
                assert(misses==sum && misses<256);
                for(int i=0;i<(1<<n);i++)direct[i]=min(direct[i],int((count[i/8]>>(8*(i%8)))&255));
                for(int s=clean;;s=(s-1)&clean){
                    supports[s]=true;
                    if(!s)break;
                }
            }
            loss+=full;
            for(int s=0;s<(1<<n);s++){
                U x=(1u<<w)-1;
                for(int p=0;p<n;p++)if((s>>p)&1)x&=legal[p];
                assert(bool(x)==supports[s]);
                subset[s]&=bool(x);
                totals[s]+=best[s];
                check[s]+=direct[s];
                assert(totals[s]==check[s]);
            }
        }
        printf("%d %d %.7f",loss,*max_element(totals,totals+(1<<n)),double(clock())/CLOCKS_PER_SEC-start);
        for(int i=1;i<(1<<n);i++)if(subset[i])printf(" %d",i);
        puts("");
        fflush(stdout);
    }
}
