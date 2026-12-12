// Count Euler overlap pairs. Edge IDs survive contraction of deterministic chains.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <chrono>
#include <cstdlib>
using namespace std;
using U=uint64_t;
using M=uint32_t;
int pc(U v){return __builtin_popcountll(v);}
int idx(U v){return __builtin_ctzll(v);}
int N,E,A[64],B[64],freq[32],head,tail;
U out[32],in[32],all;
auto t0=chrono::steady_clock::now();
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-t0).count();}

bool connected(U left,int from, U *ex, int *dst) {
    M front=1u<<from, seen=front;
    while(front) {
        int i=idx(front);
        front &=front-1;
        U e=left&ex[i];
        left ^= e;
        while(e) {
            front|=(1u<<dst[idx(e)])&~seen;
            e&=e-1;
        }
        seen|=front;
    }
    return !left;
}

// Each edge subset determines current vertex by balance, also when a circuit.
vector<U> partitions(int depth){
    vector<U> layer{0},next;
    for(int k=0;k<depth;++k){
        next.clear();
        for(U used:layer){
            int v=head;
            // Last endpoint from xor of odd degrees.
            for(U current=used;current;current&=current-1)
                v^=A[idx(current)]^B[idx(current)];
            U choices=out[v]&~used;
            while(choices){
                U bit=choices&-choices;
                int w=B[idx(bit)];
                choices^=bit;
                U u=used|bit;
                if((out[w]&~u)&& (k+1<depth || connected(all^u,w,out,B)))
                    next.push_back(u);
            }
        }
        sort(next.begin(),next.end());
        next.erase(unique(next.begin(),next.end()),next.end());
        swap(layer,next);
        if(k%5==4||k+1==depth) cerr<<"depth "<<k+1<<" subsets "<<layer.size()<<" time "<<elapsed()<<endl;
        assert(layer.size()<46000000);
    }
    return layer;
}
struct Signature {
    U bits[6];
    int n,c;
};
vector<Signature> halves[2];
U hist[650][650], mass, sizes[2], groups;
U older[32]; M span[32], rows[32];
int other[2][32],remain[32],width,mid;
void save(bool rev,int n,int c){
    // row i encodes which of the i lower-numbered spanning vertices came first
    Signature r={{0},n,c};
    int j=0;
    for(int i=1;i<width;++i){
        U val=rows[i]&((1u<<i)-1);
        r.bits[j/64]|=val<<(j%64);
        if((j%64)+i>64) r.bits[j/64+1]|=val>>(64-j%64);
        j+=i;
    }
    halves[rev].push_back(r);
}

template<bool rev>
void visit(U edges,int v,U active,M seen,int n,int c){
    if(!edges && (!rev||v!=mid)){
        if(!rev&&v==mid) save(false,n,c);
        return;
    }
    U choices=edges&(rev?in[v]:out[v]);
    if(edges&&!choices) return;
    U old=older[v];
    if(remain[v]!=freq[v]){
        active^=old;
        int k=pc(active&~(old-1));
        n+=k;c+=pc(active)-k;
    }
    --remain[v];
    if(remain[v]){
        older[v]=U(1)<<pc(edges);
        active|=older[v];
    }
    // A vertex whose last occurrence in this half has just been read.
    if(span[v] && remain[v]==other[rev][v]){
        rows[idx(span[v])]=seen;
        seen|=span[v];
    }
    if(!edges) save(true,n,c);
    while(choices){
        U b=choices&-choices;
        choices^=b;
        int next=rev?A[idx(b)]:B[idx(b)];
        visit<rev>(edges^b,next,active,seen,n,c);
    }
    ++remain[v];
    older[v]=old;
}
template<int K> void join(){
    for(auto &a:halves[0]) for(auto &b:halves[1]){
        int cross=0;
        for(int i=0;i<K;++i)cross+=pc(a.bits[i]^b.bits[i]);
        ++hist[a.n+b.n+width*(width-1)/2-cross][a.c+b.c+cross];
    }
}
void evaluate(U used){
    mid=head;
    for(U t=used;t;t&=t-1)mid^=A[idx(t)]^B[idx(t)];
    width=0;
    for(int i=0;i<32;++i){
        remain[i]=freq[i];
        int l=pc(out[i]&used);
        span[i]=(l&&l<freq[i])?1u<<width++:0;
        other[0][i]=freq[i]-l;other[1][i]=l;
    }
    assert(width<=28);
    halves[0].clear(); halves[1].clear();
    visit<false>(used,head,0,0,0,0);
    visit<true>(all^used,tail,0,0,0,0);
    assert(!halves[0].empty()&&!halves[1].empty());
    sizes[0]+=halves[0].size();sizes[1]+=halves[1].size();
    mass+=halves[0].size()*halves[1].size();
    int k=(width*(width-1)/2+63)/64;
    switch(k){
        case 0:case 1:join<1>();break;
        case 2:join<2>();break;
        case 3:join<3>();break;
        case 4:join<4>();break;
        case 5:join<5>();break;
        default:join<6>();
    }
}
int main(int argc, char **argv){
    cin>>N;
    assert(N>=2&&N<=64);
    E=N-1;
    all=(U(1)<<E)-1;
    int v; cin>>v;
    freq[v]++;head=v;
    for(int i=0;i<E;i++){
        A[i]=v;
        cin>>v;
        B[i]=v;
        ++freq[v];
        out[A[i]]|=U(1)<<i;
        in[B[i]]|=U(1)<<i;
    }
    tail=v;
    int depth=argc>1?atoi(argv[1]):min(28,E/2);
    U limit=argc>2?atoll(argv[2]):0;
    auto layer=partitions(depth);
    for(auto u:layer){
        evaluate(u);
        if(++groups%500000==0)cerr<<"groups "<<groups<<" mass "<<mass<<" elapsed "<<elapsed()<<endl;
        if(limit && (groups==limit || (groups%1000==0 && elapsed()>=1200))) break;
    }
    cout<<groups<<" "<<mass<<" "<<sizes[0]<<" "<<sizes[1]<<" "<<elapsed()<<"\n";
    for(int n=0;n<650;++n)for(int c=0;c<650;++c)if(hist[n][c]) cout<<n<<" "<<c<<" "<<hist[n][c]<<"\n";
}
