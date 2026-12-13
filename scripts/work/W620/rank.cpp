// Anonymous exact rank by counting joins of two sets of window starts.
// Split only between unequal weights. Index the smaller half by window.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
using Wide=unsigned __int128;
using Windows=array<Wide,9>;
constexpr int LIMIT=2520;
int width,k,cut,full,key[15],len[15],n[9],wire[9][135],tall[9];
Windows local[15][15][16],initial;
U idx[9*128][40],nonempty[9*128];
int cols,front;
auto began=chrono::steady_clock::now();

void build(){
    for(int p=0;p<9;++p){
        int q=n[p]/width,r=n[p]%width;
        tall[p]=(1<<r)-1;
        assert(n[p]>=k && n[p]-k+1<128);
        initial[p]=(Wide(1)<<(n[p]-k+1))-1;
        for(int i=0;i<width;++i)for(int j=0;j<width;++j)for(int y=0;y<=r;++y){
            int h=q+(j<r),s=q*i+y;
            Wide a=initial[p];
            if(s+h<=n[p])for(int u=0;u<h;++u){
                int z=(wire[p][s+u]+83-len[i])%83;
                if(z>=30 && z<68){
                    int cell=j+width*((u+key[i])%h);
                    int l=max(0,cell-k+1),b=min(cell+1,n[p]-k+1);
                    a&=~(((Wide(1)<<(b-l))-1)<<l);
                }
            }
            local[i][j][y][p]=a;
        }
    }
}

template<class Fn> void extend(int i,int stop,int available,int lower,const Windows& w,Fn& emit){
    if(i==stop){emit(w);return;}
    int y[9];
    // Complement of available includes slots outside this half. Restrict
    // consumed columns to precisely the preceding slots of the full order.
    int used=(i<cut?front:full)^available;
    for(int p=0;p<9;++p)y[p]=__builtin_popcount(used&tall[p]);
    for(int a=available&~((1<<lower)-1);a;a&=a-1){
        int j=__builtin_ctz(a);
        Windows next;
        for(int p=0;p<9;++p){
            next[p]=w[p]&local[i][j][y[p]][p];
        }
        int lo=(i+1<stop && key[i]==key[i+1])?j+1:0;
        extend(i+1,stop,available^(1<<j),lo,next,emit);
    }
}

template<class Fn> inline void each(Wide bits,int base,Fn apply){
    for(U v=U(bits);v;v&=v-1)apply(base+__builtin_ctzll(v));
    for(U v=U(bits>>64);v;v&=v-1)apply(base+64+__builtin_ctzll(v));
}

int covered(const Windows& w){
    alignas(64) U hits[40]={};
    for(int p=0;p<9;++p)each(w[p],128*p,[&](int pos){
        if(!nonempty[pos])return;
        for(int t=0;t<cols;++t)hits[t]|=idx[pos][t];
    });
    int total=0;
    for(int t=0;t<cols;++t)total+=__builtin_popcountll(hits[t]);
    return total;
}

int main(){
    int which;
    cin>>width>>k>>cut>>which;
    full=(1<<width)-1;
    for(int j=0;j<width;++j)cin>>key[j]>>len[j];
    assert(key[cut-1]!=key[cut]);
    for(int p=0;p<9;++p){
        cin>>n[p];
        for(int j=0;j<n[p];++j)cin>>wire[p][j];
    }
    build();
    U total=0,passed=0;
    int partitions=0;
    for(int s=1;s<full;++s)if(__builtin_popcount(s)==cut && (which<0 || which==s)){
        ++partitions; front=s;
        int left=0,right=0;
        fill(nonempty,nonempty+9*128,0);
        auto index=[&](const Windows& w){
            assert(left<LIMIT);
            for(int p=0;p<9;++p)each(w[p],128*p,[&](int pos){
                if(!nonempty[pos])fill(idx[pos],idx[pos]+40,0);
                nonempty[pos]=1;
                idx[pos][left/64]|=U(1)<<(left%64);
            });
            ++left;
        };
        auto join=[&](const Windows& w){passed+=covered(w);++right;};
        if(cut==9){
            extend(cut,width,full^s,0,initial,index);
            cols=(left+63)/64;
            extend(0,cut,s,0,initial,join);
        }else{
            extend(0,cut,s,0,initial,index);
            cols=(left+63)/64;
            extend(cut,width,full^s,0,initial,join);
        }
        total+=U(left)*right;
        if(partitions%500==0){
            double seconds=chrono::duration<double>(chrono::steady_clock::now()-began).count();
            cerr<<k<<" "<<partitions<<" "<<seconds<<endl;
            if(seconds>1200)return 2;
        }
    }
    cout<<partitions<<" "<<total<<" "<<passed<<endl;
}
