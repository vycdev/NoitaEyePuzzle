// Simultaneous count. Sorted-by-sum positions are partitioned after MEDITATION.
// HOURGLASS, sum index 9, is also in the first nine entries by length.
// No keys or sample texts are returned.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
using Wide=unsigned __int128;
using Windows=array<Wide,9>;
using Order=array<int,15>;
constexpr int weights[2][15]={
    {5,7,9,9,9,10,10,10,10,11,11,15,15,16,16},
    {39,59,89,94,104,108,108,110,114,120,144,177,181,184,184}};
constexpr int shifts[15]={5,7,9,9,10,10,10,10,11,9,11,15,15,16,16};
int n[9],w[9][135],r[9],k;
Windows ok[2][15][15][16],base;
using Row=array<U,42>; // seven 384-bit groups, 360 occupied bits each
alignas(64) Row bysum[1152],bylen[1152];
U total,ls,ss,both;
int ncheck;

void setup(){
    for(int p=0;p<9;++p){
        int q=n[p]/15;
        r[p]=n[p]%15;
        base[p]=(Wide(1)<<(n[p]-k+1))-1;
        for(int mode=0;mode<2;++mode)for(int t=0;t<15;++t){
            int v=weights[mode][t],l=mode?shifts[t]:v;
            for(int j=0;j<15;++j)for(int y=0;y<=r[p];++y){
                int h=q+(j<r[p]);
                int s=t*q+y;
                if(s+h>n[p])continue;
                Wide bits=base[p];
                for(int u=0;u<h;++u){
                    int rank=(83+w[p][s+u]-l)%83;
                    if(rank<30 || rank>=68)continue;
                    int pos=j+15*((u+v)%h);
                    int left=max(0,pos-k+1);
                    for(int i=left;i<=min(pos,n[p]-k);++i)bits&=~(Wide(1)<<i);
                }
                ok[mode][t][j][y][p]=bits;
            }
        }
    }
}

template<int mode,bool prefix>
Windows marks(const Order& a){
    Windows out=base;
    constexpr int cut=mode?8:9;
    for(int p=0;p<9;++p){
        int y=prefix?0:r[p];
        for(int t=prefix?0:14;prefix?t<cut:t>=cut;t+=prefix?1:-1){
            int j=a[t];
            if(!prefix)y-=j<r[p];
            out[p]&=ok[mode][t][j][y][p];
            if(prefix)y+=j<r[p];
        }
    }
    return out;
}

template<class F> void visit(const Windows& x,F fn){
    for(int p=0;p<9;++p){
        for(U b=U(x[p]);b;b&=b-1)fn(128*p+__builtin_ctzll(b));
        for(U b=U(x[p]>>64);b;b&=b-1)fn(128*p+64+__builtin_ctzll(b));
    }
}

bool intersects(const Windows& a,const Windows& b){
    Wide hit=0;
    for(int p=0;p<9;++p)hit|=a[p]&b[p];
    return hit!=0;
}

void part(int mask,bool audit){
    array<int,7> tailcols;
    Order a{};
    int na=0,nb=0;
    for(int j=0;j<15;++j){
        if(mask>>j&1)a[na++]=j;
        else tailcols[nb++]=j;
    }
    fill(bysum,bysum+1152,Row{});
    fill(bylen,bylen+1152,Row{});
    Windows bs[7][360],bl[7][360];
    for(int g=0;g<7;++g){
        int h=tailcols[g];
        Order b{};
        array<int,6> rest;
        int i=0;
        for(int x:tailcols)if(x!=h)rest[i++]=x;
        int at=0;
        do{
            if(rest[4]>rest[5])continue;
            b[8]=rest[0];b[9]=h;
            copy(rest.begin()+1,rest.end(),b.begin()+10);
            auto s=marks<1,false>(b);
            b[9]=rest[0];
            sort(b.begin()+9,b.begin()+11);
            sort(b.begin()+11,b.begin()+13);
            auto l=marks<0,false>(b);
            if(audit){bs[g][at]=s;bl[g][at]=l;}
            int off=6*g+at/64;
            U bit=U(1)<<(at%64);
            visit(s,[&](int j){bysum[j][off]|=bit;});
            visit(l,[&](int j){bylen[j][off]|=bit;});
            ++at;
        }while(next_permutation(rest.begin(),rest.end()));
        assert(at==360);
    }
    // Within each canonical prefix the two 9-letter words exchange
    // and there are 12 orders of the four 10-letter words.
    do{
        if(a[2]>a[3] || !is_sorted(a.begin()+4,a.begin()+8))continue;
        Row left{};
        Windows al[7];
        for(int g=0;g<7;++g){
            Order c=a;
            copy_backward(c.begin()+4,c.begin()+8,c.begin()+9);
            c[4]=tailcols[g];
            sort(c.begin()+2,c.begin()+5);
            al[g]=marks<0,true>(c);
            visit(al[g],[&](int j){
                for(int t=6*g;t<6*g+6;++t)left[t]|=bylen[j][t];
            });
        }
        Order f=a;
        for(int swap9=0;swap9<2;++swap9){
            do{
                if(f[5]>f[6])continue;
                auto x=marks<1,true>(f);
                Row right{};
                visit(x,[&](int j){
                    for(int t=0;t<42;++t)right[t]|=bysum[j][t];
                });
                int u=0,v=0,z=0;
                for(int t=0;t<42;++t){
                    u+=__builtin_popcountll(left[t]);
                    v+=__builtin_popcountll(right[t]);
                    z+=__builtin_popcountll(left[t]&right[t]);
                }
                if(audit){
                    int check=0;
                    for(int g=0;g<7;++g)for(int j=0;j<360;++j)
                        check+=intersects(al[g],bl[g][j])&intersects(x,bs[g][j]);
                    assert(z==check);
                }
                total+=2520;ls+=u;ss+=v;both+=z;
            }while(next_permutation(f.begin()+4,f.begin()+8));
            swap(f[2],f[3]);
        }
    }while(next_permutation(a.begin(),a.begin()+8));
}
int main(){
    cin>>k;
    for(int p=0;p<9;++p){
        cin>>n[p];
        for(int j=0;j<n[p];++j)cin>>w[p][j];
    }
    setup();
    vector<int> samples(12);
    for(auto& m:samples)cin>>m;
    int seen=0;
    for(int s=1;s<32767;++s)if(__builtin_popcount(s)==8){
        bool audit=find(samples.begin(),samples.end(),s)!=samples.end();
        ncheck+=audit;
        part(s,audit);
        if(++seen%500==0)cerr<<"joint rank "<<k<<" "<<seen<<endl;
    }
    assert(ncheck==12 && total==326918592000ULL);
    cout<<total<<" "<<ls<<" "<<ss<<" "<<both<<" "<<ls+ss-both<<endl;
}
