// Independent canonical set partition enumeration. Recompute compatibility
// from whole blocks at every step. Stack blocks and queue blocks grow inward.
#include <cstdio>
#include <ctime>
#include <cstdint>
#include <algorithm>
using Mask=__uint128_t;
constexpr int N=126;
Mask crosses[N],nests[N],block[N];
int order_[N],label[N],n,s,k;
long long visits;
int ordinary,primary,secondary;
int limit_,ncuts,fill_[N][1100];
Mask full_[N],cut[1100];

clock_t epoch;
double cap;
double seconds(){return double(clock()-epoch)/CLOCKS_PER_SEC;}

bool partition(int depth,int a,int b){
    // Exception tags are pairwise nonoverlapping. Each can independently
    // use either designated block after every ordinary insertion.
    for(int t=ordinary;t<n;t++){
        int d=((primary<s?crosses[t]:nests[t])&block[primary])?secondary:primary;
        if((d<s?crosses[t]:nests[t])&block[d])return false;
        label[t]=d;
    }
    if(depth==ordinary)return true;
    if((++visits&8191)==0 && seconds()>cap)throw 1;
    int least=k+1,pick=depth;
    uint64_t options=0;
    for(int i=depth;i<ordinary;++i){
        int v=order_[i];
        uint64_t choices=0;
        int available=b-a;
        for(int d=0;d<a;d++)
            if(!(block[d]&crosses[v]) && !(full_[d]>>v&1)){++available;choices|=1ull<<d;}
        for(int d=b;d<k;d++)
            if(!(block[d]&nests[v]) && !(full_[d]>>v&1)){++available;choices|=1ull<<d;}
        if(!available)return false;
        if(available<least){
            least=available;pick=i;options=choices;
        }
    }
    std::swap(order_[pick],order_[depth]);
    int v=order_[depth];
    if(a<s)options|=1ull<<a;
    if(b>s)options|=1ull<<(b-1);
    while(options){
        int d=__builtin_ctzll(options);
        options&=options-1;
        label[v]=d;
        block[d]|=Mask(1)<<v;
        Mask old=full_[d];
        for(int i=0;i<ncuts;++i)
            if((cut[i]>>v&1) && ++fill_[d][i]==limit_)full_[d]|=cut[i];
        if(partition(depth+1,a+(d==a && d<s),b-(d==b-1 && d>=s)))return true;
        full_[d]=old;
        for(int i=0;i<ncuts;++i)if(cut[i]>>v&1)--fill_[d][i];
        block[d]^=Mask(1)<<v;
    }
    std::swap(order_[pick],order_[depth]);
    return false;
}
int main(int argc,char** argv){
    int q;
    while(scanf("%d%d%d%lf",&n,&s,&q,&cap)==4){
        visits=0;epoch=clock();
        k=s+q;
        if(k>=64 || n>N)return 1;
        std::fill(block,block+N,0);
        int weight[N]={};
        for(int i=0;i<n;++i){
            char word[N+1];
            if(scanf("%126s",word)!=1)return 1;
            order_[i]=i;
            crosses[i]=nests[i]=0;
            for(int j=0;j<n;++j){
                if(word[j]=='1'||word[j]=='3'){crosses[i]|=Mask(1)<<j;weight[i]+=s;}
                if(word[j]=='2'||word[j]=='3'){nests[i]|=Mask(1)<<j;weight[i]+=q;}
            }
        }
        ordinary=n;
        int a=0,b=k;
        if(argc>1 && argv[1][0]=='s'){
            if(scanf("%d%d%d",&ordinary,&primary,&secondary)!=3)return 1;
            a=(primary<s)+(secondary<s);
            b=k-(2-a);
        }
        std::stable_sort(order_,order_+ordinary,[&](int i,int j){return weight[i]>weight[j];});
        if(argc>1 && argv[1][0]!='s'){
            if(scanf("%d%d",&limit_,&ncuts)!=2 || ncuts>1100)return 1;
            for(int d=0;d<k;++d){
                std::fill(fill_[d],fill_[d]+ncuts,0);
                full_[d]=0;
            }
            for(int i=0;i<ncuts;++i){
                char r[N+1];
                if(scanf("%126s",r)!=1)return 1;
                cut[i]=0;
                for(int j=0;j<n;++j)if(r[j]=='1')cut[i]|=Mask(1)<<j;
            }
        }
        int found=-1;
        try{found=partition(0,a,b);}catch(int){}
        printf("%d %lld %.6f",found,visits,seconds());
        if(found==1)for(int i=0;i<n;++i)printf(" %d",label[i]);
        puts("");fflush(stdout);
    }
}
