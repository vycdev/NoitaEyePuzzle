#include "distance.cpp"
#include <vector>

// The only nonzero gains occur on marker cells, so use the marker list.
struct Metadata {
    Work w{};
    int count[N]={},freq[N]={},tags[N]={},gain[N][N]={},classCount[N]={};
    int used[N],label[N],num=0;
    int dp(int i,uint32_t taken){
        if(i==w.nc)return 0;
        int b=w.cols[i],best=dp(i+1,taken);
        for(int j=0;j<w.n;++j){
            int a=w.rows[j];
            if(!(taken>>j&1) && w.weight[a][b])
                best=std::max(best,w.weight[a][b]+dp(i+1,taken|(1u<<j)));
        }
        return best;
    }
    void visit(const std::vector<int>& markers,int begin,int end,const Byte *x,const Byte *y,int s,int run,
               Score *score,int *flags,int mod,uint64_t *solves){
        int pairs=0,lettersLost=0;
        int distinct=0;
        for(int i=begin;i<end;++i){
            int p=markers[i],a=1+(x[p]-128)%mod,b=y[p-s];
            if(!tags[b]++)used[distinct++]=b;
            if(!gain[a][b]++){
                label[pairs]=a;classCount[pairs++]=b;
            }
        }
        for(int i=0;i<distinct;++i){
            int b=used[i];
            lettersLost+=std::min(tags[b],freq[b]-tags[b]);
        }
        // Bit 0 purity, bit 1 deterministic (pooling), bit 2 alias, bit 3 strict.
        int status=0;
        if(!lettersLost){
            int aCount=0;
            for(int i=0;i<pairs;++i)if(!count[label[i]]++)++aCount;
            for(int i=0;i<pairs;++i)count[label[i]]=0;
            bool single=pairs==aCount,unique=pairs==distinct;
            status=1+2*single+4*unique+8*(single&&unique);
        }
        *flags=status;
        int rowmax=0;
        for(int i=0;i<pairs;++i){
            int a=label[i],b=classCount[i];
            int value=gain[a][b]-(freq[b]-tags[b]);
            gain[a][b]=0;
            if(value<=0)continue;
            if(!w.degree[a]){w.rows[w.n++]=a;w.left[a]=0;}
            if(!w.rmax[b]++)w.cols[w.nc++]=b;
            w.neighbor[a][w.degree[a]++]=b;
            w.weight[a][b]=value;
            if(value>w.left[a]){rowmax+=value-w.left[a];w.left[a]=value;}
        }
        for(int i=0;i<distinct;++i)tags[used[i]]=0;
        int base=256-(end-begin);
        if(base+rowmax>=score->retained){
            ++*solves;
            int value=w.solve();
            assert(value==dp(0,0));
            assert((value==end-begin)==bool(status&8));
            score->update(base+value,run,s);
        }
        for(int i=0;i<w.n;++i){
            int a=w.rows[i];
            for(int j=0;j<w.degree[a];++j)w.weight[a][w.neighbor[a][j]]=0;
            w.degree[a]=0;
        }
        for(int i=0;i<w.nc;++i)w.rmax[w.cols[i]]=0;
        w.n=w.nc=0;
    }
};
extern "C" void meta(const Byte *x,int n,const Byte *y,int m,int run,int mod,Score *score,int *flags,uint64_t *solves){
    Metadata z{};
    std::vector<int> markers;
    for(int i=0;i<n;++i)if(x[i]>=128)markers.push_back(i);
    markers.push_back(n);
    for(int j=0;j<m;++j)z.freq[y[j]]++;
    int begin=0,end=0;
    for(int s=0;s<=n-m;++s){
        while(markers[begin]<s)++begin;
        while(markers[end]<s+m)++end;
        z.visit(markers,begin,end,x,y,s,run,score,flags+s,mod,solves);
    }
}
