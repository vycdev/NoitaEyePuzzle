// Reachability from retained reset slots only. Emit a decision, never a table.
#include <cstdint>
#include <ctime>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstring>
using namespace std;
namespace pins {
using U=unsigned char;
using Mask=unsigned __int128;
using Bits=uint64_t;
struct Limit {};
inline Mask bit(int i){return Mask(1)<<i;}
inline Bits low(int i){return (Bits(1)<<i)-1;}
struct Machine {
    int n,a,K,d,e;
    U start[83],power[257][83],inverse[83],q[83];
    U table[2][256][83];
    Machine(const U *b,const U *s,const U *move,int n,int a,int K,int d,int e):n(n),a(a),K(K),d(d),e(e){
        for(int i=0;i<n;++i){
            start[b[i]]=i;power[128][i]=i;q[i]=move[i];inverse[q[i]]=i;
        }
        for(int k=1;k<=128;k++) for(int i=0;i<n;i++){
            power[128+k][i]=s[power[127+k][i]];
            power[128-k][s[i]]=power[129-k][i];
        }
        // Direct four-character gathers for the independent route.
        for(int code=0;code<256;code++) for(int j=0;j<n;++j) {
            int r=j;
            for(int k=6;k>=0;k-=2){
                int x=(code>>k)&3;
                if(x==2) r=move[r];
                else if(x<2){
                    int cnt=x?e:d;
                    if(cnt<0) r=int(find(s,s+n,r)-s);
                    else while(cnt--) r=s[r];
                }
            }
            table[1][code][j]=r;
            table[0][code][r]=j;
        }
    }
};
struct Op {
    U u,v,t,level;
    bool check;
};
struct Path {
    const Machine &m;
    const U *wire[2],*text[2];
    int N,L;
    double end;
    uint64_t *stats;
    U loc[113]{},name[128]{},glyph[128]{},needed[128]{};
    int used=0,steps=0;
    Op ops[129];
    // Paths indexed by letter position for A and base-four gather for B.
    Bits spaces[2]{},marks[30][2]{};
    Mask base[2]{},actions[30][2]{};
    Path(const Machine &machine,const U *w,const U *z,int len,uint64_t *counts,double stop):
        m(machine),wire{w,z},N(len),L(z?2*len:len),end(stop),stats(counts) {
        for(int i=0;i<m.n;i++) loc[i]=m.start[i];
        for(int i=0;i<L;i++) glyph[i]=wire[i/N][i%N];
    }
    void prepare(const U *x,const U *y){
        text[0]=x;text[1]=y;
        used=steps=0;
        int idx[30]{};
        memset(marks,0,sizeof marks);memset(actions,0,sizeof actions);
        base[0]=base[1]=spaces[0]=spaces[1]=0;
        for(int i=0;i<L;i++){
            int h=i/N,t=i%N,c=text[h][t];
            name[i]=83+c;
            needed[i]=steps;
            if(c==m.a-1){
                spaces[h]|=Bits(1)<<t;
                base[h]|=Mask(2)<<(2*t);
            } else {
                if(!idx[c]) idx[c]=++steps;
                marks[idx[c]-1][h]|=Bits(1)<<t;
                actions[idx[c]-1][h]|=bit(2*t);
            }
        }
        assert(steps<30);
    }
    // A: sweep times, wake all reachable pending edges at each addition.
    void forward(){
        bool ready[113]{},done[128]{};
        for(int i=0;i<m.n;i++) ready[i]=m.start[i]>=m.K;
        for(int i=0;i<L;i++){
            if(!ready[name[i]]&&!ready[glyph[i]]) continue;
            bool changed=true;
            while(changed){
                changed=false;
                for(int j=i;j>=0;--j) if(!done[j]){
                    U u=glyph[j],v=name[j];
                    if(!ready[u]) swap(u,v);
                    if(!ready[u]) continue;
                    ops[used++]={u,v,U(j),needed[i],ready[v]};
                    changed|=!ready[v];ready[v]=done[j]=true;
                }
            }
        }
    }
    // B: minimax distances from the initial observations, then process
    // all edges whose earliest connection occurs at the current level.
    void reverse(){
        int reach[113];
        fill_n(reach,113,1000);
        for(int i=0;i<m.n;++i) if(m.start[i]>=m.K) reach[i]=0;
        bool changed=true;
        while(changed){
            changed=false;
            for(int j=L-1;j>=0;--j){
                int u=name[j],v=glyph[j];
                if(reach[v]<reach[u]) swap(u,v);
                int reach_v=max<int>(reach[u],needed[j]);
                if(reach_v<reach[v]){ reach[v]=reach_v;changed=true; }
            }
        }
        int head[31],next[128];
        fill_n(head,31,-1);
        for(int j=L-1;j>=0;j--){
            int z=max<int>(needed[j],reach[glyph[j]]);
            if(z<1000){next[j]=head[z];head[z]=j;}
        }
        bool known[113]{};
        for(int i=0;i<m.n;i++) known[i]=m.start[i]>=m.K;
        for(int k=0;k<=steps;k++){
            while(head[k]>=0){
                int *link=&head[k];
                bool progressed=false;
                while(*link>=0){
                    int j=*link;
                    U u=name[j],v=glyph[j];
                    if(!known[u]) swap(u,v);
                    if(!known[u]){link=&next[j];continue;}
                    ops[used++]={u,v,U(j),U(k),known[v]};
                    known[v]=true;
                    *link=next[j];progressed=true;
                }
                assert(progressed);
            }
        }
    }
    int translate(int slot,int time,Bits on,int h,bool backward)const{
        Bits gaps=spaces[h]&low(time);
        auto distance=[&](int i,int j){
            return m.d*(j-i)+(m.e-m.d)*__builtin_popcountll(on&(low(j)^low(i)));
        };
        if(!backward){
            int i=0;
            while(gaps){
                int j=__builtin_ctzll(gaps);
                slot=m.inverse[m.power[128-distance(i,j)][slot]];
                i=j+1; gaps&=gaps-1;
            }
            return m.power[128-distance(i,time)][slot];
        }
        while(gaps){
            int j=63-__builtin_clzll(gaps);
            slot=m.q[m.power[128+distance(j+1,time)][slot]];
            time=j;gaps^=Bits(1)<<j;
        }
        return m.power[128+distance(0,time)][slot];
    }
    int transfer(int slot,int t,Mask code,bool rev)const{
        if(!t) return slot;
        int k=(t-1)/4;
        int last=U((code>>(8*k))|(~Mask(0)<<(2*(t-4*k))));
        if(rev){
            slot=m.table[1][last][slot];
            while(k>0) slot=m.table[1][U(code>>(8*--k))][slot];
        } else {
            while(k--){slot=m.table[0][U(code)][slot];code>>=8;}
            slot=m.table[0][last][slot];
        }
        return slot;
    }
    template<bool Direct,class T>
    bool solve(int pc,int k,T a,T b,Mask occupied,Mask anchored){
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Limit{};
        while(pc<used && ops[pc].level==k){
            const auto &op=ops[pc++];
            int r=loc[op.u],h=op.t/N,t=op.t%N;
            int dest=Direct?transfer(r,t,h?b:a,op.u>=83):translate(r,t,h?b:a,h,op.u>=83);
            if(op.check){
                if(loc[op.v]!=dest){stats[1]++;return false;}
            } else {
                Mask &bank=op.v>=83?occupied:anchored;
                if(bank&bit(dest)){stats[2]++;return false;}
                bank|=bit(dest);
                loc[op.v]=dest;
            }
        }
        if(pc==used) return true;
        assert(k<steps && ops[pc].level>k);
        T x=Direct?actions[k][0]:marks[k][0],y=Direct?actions[k][1]:marks[k][1];
        return solve<Direct,T>(pc,k+1,a,b,occupied,anchored) ||
               solve<Direct,T>(pc,k+1,a|x,b|y,occupied,anchored);
    }
    bool check(const U *x,const U *y,int route){
        prepare(x,y);
        Mask pinned=bit(m.n)-bit(m.K);
        if(route) reverse(); else forward();
        if(!used) stats[3]++;
        return route ? solve<true,Mask>(0,0,base[0],base[1],0,pinned)
                     : solve<false,Bits>(0,0,0,0,0,pinned);
    }
};
}
extern "C" int anchors(const unsigned char *b,const unsigned char *s,const unsigned char *q,
                       int n,int a,int K,int d,int e,const unsigned char *book,const int *first,
                       const int *second,int size,const unsigned char *wire,const unsigned char *other,int N,
                       int route,unsigned char *out,uint64_t *stats,double left) {
    double end=double(clock())/CLOCKS_PER_SEC+left;
    pins::Machine m(b,s,q,n,a,K,d,e);
    pins::Path p(m,wire,other,N,stats,end);
    try {
        for(int i=0;i<size;i++){
            if(!(i%256) && double(clock())/CLOCKS_PER_SEC>end) throw pins::Limit{};
            out[i]=p.check(book+first[i],second?book+second[i]:nullptr,route);
        }
    } catch (pins::Limit &){return 1;}
    return 0;
}
