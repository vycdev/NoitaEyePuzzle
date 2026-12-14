// Single-panel certificates with arbitrary word switches.
// Store first occurrences in encounter order. All possible space tests share the
// same word prefix until the corresponding rank first occurs.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <vector>
#include <ctime>
#include <cstring>
using namespace std;
using Z=unsigned __int128;
using u8=uint8_t;
static Z bit(int v){return Z(1)<<v;}
static int pop(Z z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
constexpr int Max=37,M=82,H=136;

struct Prefix{
    Z mask[Max];
    u8 next[Max],ord[M],count;
    bool ready=false;
    Prefix() {}
};
struct Edge{Z used;int end;};
struct Moves{
    int version=-1,n=0,k=0;
    Edge always[16],more[M];
    u8 viable[M];
};
struct State{Z used;int start,first,second;};
struct Single{
    int m,h,nk,base,cap,n,s,budget,nodes;
    const u8 *y,*maps,*key,*index;
    vector<Prefix> words;
    vector<Moves> memo;
    const u8* fwd;
    int version;
    Edge get(int b,int i){
        Prefix& a=words[b*nk+i];
        if(!a.ready){
            a.ready=true;
            const auto digits=key+i*h;
            const auto table=maps+(index[i]*h+b)*m;
            memset(a.ord,255,m);
            int k=0;
            Z used=0;
            for(int t=b;t<n;t++){
                int z=int(table[y[t]])-digits[t-b];
                if(z<0) z+=m;
                if(used&bit(z)) continue;
                a.mask[k]=used;a.next[k]=t+1;
                a.ord[z]=k++;
                used|=bit(z);
                if(k==cap) break;
            }
            if(k<cap){a.mask[k]=used;a.next[k]=n;}
            a.count=k;
        }
        int q=min(a.ord[s],a.count);
        return q==cap?Edge{0,-1}:Edge{a.mask[q],a.next[q]};
    }
    template<bool replay> Moves& exits(int b){
        Moves& r=memo[b];
        if(r.version==version) return r;
        r.version=version;r.n=0;r.k=0;
        bool blank=false;
        for(int i=0;i<nk;i++){
            Edge e;
            if(replay){
                const auto tab=fwd+(index[i]*h+b)*m;
                const auto digits=key+i*h;
                Z used=0;
                int t=b;
                for(;t<n;t++){
                    int v=y[t],shift=digits[t-b];
                    if(tab[(s+shift)%m]==v){t++;break;}
                    int p=maps[(index[i]*h+b)*m+v];
                    used|=bit((m+p-shift)%m);
                    if(pop(used)>=cap) break;
                }
                e={used,pop(used)>=cap?-1:t};
            }else e=get(b,i);
            if(i<base){
                if(e.end<0) continue;
                bool keep=true;
                for(int q=0;q<r.n;q++)
                    if(r.always[q].end==e.end && !(r.always[q].used&~e.used)) keep=false;
                if(keep) r.always[r.n++]=e;
                if(!e.used) blank=true;
            }else{
                // All optional schedules have the same initial rank.
                // A zero-length word can be charged to either slope later.
                if(e.end>=0 && !e.used){
                    if(!blank) r.always[r.n++]=e;
                    break;
                }
                r.more[i-base]=e;
                if(e.end>=0) r.viable[r.k++]=i-base;
            }
        }
        return r;
    }
    int visit(int b,Z mask,int d1,int d2){
        if(b==n) return 1;
        if(nodes==budget) return -1;
        nodes++;
        auto& r=exits<false>(b);
        for(int j=0;j<r.n;j++){
            auto e=r.always[j];
            Z z=mask|e.used;
            if(pop(z)>=cap) continue;
            int ans=visit(e.end,z,d1,d2);
            if(ans) return ans;
        }
        if(!r.k) return 0;
        for(int j=0;j<(d2<0?r.k:2);j++){
            int d=d2<0?r.viable[j]:(j?d2:d1);
            Edge e=r.more[d];
            if(e.end<0) continue;
            Z z=mask|e.used;
            if(pop(z)>=cap) continue;
            int a=d1<0?d:d1;
            int c=d2<0 && d!=a?d:d2;
            int ans=visit(e.end,z,a,c);
            if(ans) return ans;
        }
        return 0;
    }
    int replay(){
        vector<State> pending;
        pending.reserve(512);
        pending.push_back({0,0,-1,-1});
        while(!pending.empty()){
            State a=pending.back();
            pending.pop_back();
            if(nodes==budget) return -1;
            ++nodes;
            auto& w=exits<true>(a.start);
            auto add=[&](Edge e,int i,int j){
                if(e.end<0 || pop(e.used|a.used)>=cap) return false;
                if(e.end==n) return true;
                pending.push_back({e.used|a.used,e.end,i,j});
                return false;
            };
            // Partition on whether a previously unused slope occurs here.
            if(w.k){
                if(a.second<0) for(int j=0;j<w.k;j++){
                    int d=w.viable[j];
                    if(d!=a.first && add(w.more[d],d,a.first)) return 1;
                }
                if(a.first>=0 && add(w.more[a.first],a.first,a.second)) return 1;
                if(a.second>=0 && add(w.more[a.second],a.first,a.second)) return 1;
            }
            for(int j=0;j<w.n;j++)
                if(add(w.always[j],a.first,a.second)) return 1;
        }
        return 0;
    }
    double weight(int b,int depth){
        if(b==n || depth==0) return 1;
        double result=1;
        for(int i=0;i<base;i++){
            Edge e=get(b,i);
            if(e.end>0 && e.end-b<=25)
                result+=weight(e.end,depth-1)/(1+.3*pop(e.used));
        }
        return result;
    }
};

// One invocation covers all possible space values of one packet.
extern "C" int single(int m,int h,int panels,const u8* lens,const u8* y,
                       const u8* forward,const u8* inverse,int nk,int base,const u8* keys,
                       const u8* index,int capacity,int budget,int* results,double seconds){
    assert(m<=M && h<=H && nk-base<=M && base<=16 && capacity<=Max);
    clock_t start=clock();
    vector<Single> v(panels);
    vector<u8> reversed(h*m*(1+*max_element(index,index+nk)));
    for(int t=0;t<int(reversed.size());t+=m)
        for(int z=0;z<m;z++) reversed[t+forward[t+z]]=z;
    for(int p=0;p<panels;p++){
        auto& a=v[p];
        a.m=m;a.h=h;a.n=lens[p];a.nk=nk;a.base=base;a.budget=budget;
        a.cap=capacity;a.y=y+p*h;a.maps=inverse;a.fwd=forward;a.key=keys;a.index=index;
        a.words.resize(h*nk);a.memo.resize(h);
    }
    for(int s=0;s<m;++s){
        if(double(clock()-start)/CLOCKS_PER_SEC>=seconds) return 1;
        vector<pair<double,int>> priority;
        for(int p=0;p<panels;p++){
            auto& a=v[p];a.s=s;a.maps=inverse;
            priority.push_back({a.weight(0,3)/a.n,p});
        }
        sort(priority.begin(),priority.end());
        int cert=-1,first=0,second=0,caps=0,attempt=0;
        for(auto pr:priority){
            int p=pr.second;
            auto& a=v[p];attempt++;
            a.nodes=0;a.version=s*2;
            int x=a.visit(0,0,-1,-1);
            first+=a.nodes;
            if(x<0){caps++;continue;}
            if(x>0 && panels>1) continue;
            a.nodes=0;a.version=s*2+1;
            a.maps=reversed.data();
            int z=a.replay();
            second+=a.nodes;
            if(z<0){caps++;continue;}
            if(x!=z) return 2;
            if(x==0){cert=p;break;}
        }
        *results++=cert;*results++=first;*results++=second;*results++=caps;*results++=attempt;
    }
    return 0;
}
