// Independent free-power replay. Follow one requested card through previous
// words, refining a word total only when the card visits a new cycle length.
#include <cstdint>
#include <ctime>
#include <algorithm>
#include <array>
#include <numeric>
#include <cassert>
using namespace std;
namespace replay {
using Byte=unsigned char;
using Row=array<Byte,30>;
struct Timeout {};
struct Map {
    int length[83]{},head[83],pos[83],smallest[83],from[83],big=0,p=0;
    int tick[83][83],after[83];
    Map(const Byte *B,const Byte *s,const Byte *q,int n){
        int next[83];
        for(int i=0;i<n;++i){
            next[s[i]]=i;
            after[q[i]]=i;
            from[B[i]]=i;
        }
        for(int i=n-1;i>=0;i--) if(!length[i]){
            int k=i,l=0;
            do {
                pos[k]=l++;
                head[k]=i;
                k=next[k];
            } while(k!=i);
            big=max(big,l);
            do {
                length[k]=l;
                int x=k;
                for(int j=0;j<l;++j){tick[k][j]=after[x];x=next[x];}
                k=next[k];
            } while(k!=i);
        }
        for(int d=big;d>=2;--d) if(big%d==0){
            int r=2;
            while(r<d && d%r) ++r;
            if(r==d){p=d;break;}
        }
        assert(p>1);
    }
};
// Non-normalized rightmost pivots. Eliminate by subtracting a multiple
// from each earlier column. Discard precisely the pivot made by this call.
struct Linear {
    int p,n,neg[84][84]{},high[30]{};
    Row basis[30]{};
    Linear(int prime,int a):p(prime),n(a-1){
        for(int j=1;j<p;++j) for(int k=0;k<p;++k) neg[j][j*k%p]=(p-k)%p;
    }
    int push(Row x,int y){
        x[n]=y%p;
        for(int c=n-1;c>=0;--c) if(x[c]){
            if(!high[c]){
                high[c]=x[c];basis[c]=x;
                return c;
            }
            int u=neg[high[c]][x[c]];
            const auto &b=basis[c];
            x[n]=(x[n]+u*b[n])%p;
            for(int j=0;j<c;j++) x[j]=(x[j]+u*b[j])%p;
        }
        return x[n]?-2:-1;
    }
    void pop(int pivot){if(pivot>=0) high[pivot]=0;}
};
struct Reader {
    const Map &m;
    const Byte *wire,*t;
    int a,N;
    Linear system;
    int cycle[64],first[64],slot[64],base[64],period[64];
    Row count[64]{},diff[64]{};
    uint64_t *stats;
    double end;
    Reader(const Map &m,const Byte *w,int a,int N,uint64_t *stats,double left):
        m(m),wire(w),a(a),N(N),system(m.p,a),stats(stats),end(double(clock())/CLOCKS_PER_SEC+left){}
    bool solve(const Byte *text){
        t=text;
        int seen[30];fill_n(seen,a,-1);
        Row freq{};
        for(int i=0;i<N;++i){
            int x=t[i];
            count[i]=freq;
            if(seen[x]==-1) seen[x]=i;
            int k=first[i]=seen[x];
            if(k!=i) for(int j=0;j<a-1;j++) diff[i][j]=(freq[j]+m.p-count[k][j])%m.p;
            if(x==a-1) freq.fill(0); else freq[x]=(freq[x]+1)%m.p;
        }
        return trace(0,0,0,m.from[wire[0]]);
    }
    bool trace(int i,int h,int j,int y){
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        for(;j<h;++j){
            int l=m.length[y];
            if(period[j]%l){
                int old=period[j],start=base[j];
                period[j]=lcm(l,old);
                bool hit=false;
                for(int k=start;k<period[j];k+=old){
                    base[j]=k;
                    if(trace(i,h,j+1,m.tick[y][k%l])){hit=true;break;}
                }
                period[j]=old;base[j]=start;
                return hit;
            }
            y=m.tick[y][base[j]%l];
        }
        int k=first[i],pivot=-1;
        slot[i]=y;
        if(k!=i){
            int r=slot[k];
            if(m.head[r]!=m.head[y]){stats[1]++;return false;}
            if(m.length[y]==m.big) {
                pivot=system.push(diff[i],m.pos[r]+m.big-m.pos[y]);
                if(pivot==-2){stats[2]++;return false;}
            }
        }
        bool ok=i+1==N;
        if(!ok){
            if(t[i]==a-1){
                // First space: try every residue on its cycle (equivalently,
                // all readers on that cycle). Subsequent spaces must use it.
                int l=m.length[y];
                int gap=i==k?1:l;
                int need=i==k?0:(base[0]+m.pos[slot[k]]-m.pos[y]+l)%l;
                period[h]=lcm(l,m.p);
                for(int v=need;v<period[h];v+=gap){
                    int q=system.push(count[i],v);
                    if(q==-2){stats[3]++;continue;}
                    base[h]=v;
                    ok=trace(i+1,h+1,0,m.from[wire[i+1]]);
                    system.pop(q);
                    if(ok) break;
                }
            } else ok=trace(i+1,h,0,m.from[wire[i+1]]);
        }
        system.pop(pivot);
        return ok;
    }
};
}
extern "C" int power_b(const unsigned char *b,const unsigned char *s,const unsigned char *q,
                       int n,int a,const unsigned char *text,const int *starts,int size,
                       const unsigned char *w,int N,unsigned char *out,uint64_t *stats,double left,int){
    replay::Map m(b,s,q,n);
    replay::Reader r(m,w,a,N,stats,left);
    try {
        for(int j=0;j<size;++j) out[j]=r.solve(text+starts[j]);
    } catch (replay::Timeout &) {return -1;}
    return m.p;
}
