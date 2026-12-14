#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>

namespace physical {
using namespace std;
using List=vector<int>;
using Rows=vector<List>;
using U=__uint128_t;
using Deck=array<unsigned char,83>;
constexpr int M=82, turns=4484, P=M*turns;
constexpr U fill82=(U(1)<<M)-1,fill83=2*fill82+1;
using Cycle=vector<U>;
inline int first(U x){
    assert(x);
    return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));
}
inline int last(U x){
    assert(x);
    return (x>>64)?127-__builtin_clzll(uint64_t(x>>64)):63-__builtin_clzll(uint64_t(x));
}
inline int sizeOf(U x){return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));}
inline double seconds(){return double(clock())/CLOCKS_PER_SEC;}
inline int where(const Deck& d,int card){
    int x=find(d.begin(),d.end(),card)-d.begin();
    assert(x<=82);
    return x;
}
inline Deck moveCards(const Deck& d,const Deck& to){
    Deck out;
    for(int j=0;j<=M;j++) out[to[j]]=d[j];
    return out;
}
struct Machine{
    Deck deal{};
    array<int,83> draw{};
    vector<array<Deck,83>> image;
    vector<Deck> warm;
    int dr;
    Machine(int direction):image(82),warm(P),dr(direction){
        iota(deal.begin(),deal.end(),0);
        long long s=234899046, p=2147483647;
        for(int i=M;i;i--){
            s=16807*(s%127773)-2836*(s/127773);
            if(s<=0) s+=p;
            draw[i]=(2*i*s+p)/(2*p);
            swap(deal[i],deal[draw[i]]);
            if(i==74) assert(s==1465118639);
        }
        assert(s==278659395);
        auto apply=[&](Deck& deck,int k){
            int i=direction==1?M-k%M:k%M+1;
            if(draw[i]) swap(deck[i],deck[draw[i]]);
        };
        Deck id;
        iota(id.begin(),id.end(),0);
        for(int t=0;t<M;t++){
            Deck d=id;
            for(int j=0;j<=M;j++){
                for(int r=0;r<=M;r++) image[t][j][d[r]]=r;
                if(j<M) apply(d,t+j);
            }
        }
        Deck d=id;
        for(int t=0;t<P;t++){
            if(t && t%82==0) assert(d!=id);
            for(int r=0;r<=M;r++) warm[t][d[r]]=r;
            apply(d,t);
        }
        assert(d==id);
        for(int t=0;t<P;t++) for(int r=0;r<=M;r++)
            assert(image[t%M][82][warm[t][r]]==warm[(t+82)%P][r]);
    }
    Deck start(int id,const List& panel)const{
        auto d=deal;
        if(id%2) swap(d[0],d[where(d,panel[2*(id/2)])]);
        return d;
    }
};
inline Rows input(const Machine& m){
    Rows v(9);
    for(int j=0;j<9;j++){
        int n;cin>>n;
        v[j].resize(n);
        for(int &x:v[j]) cin>>x;
        assert(cin && v[j][0]==m.deal[74+j] && v[j][1]==66 && v[j][2]==5);
    }
    return v;
}
struct Setting{
    int dr,step,lo,id;
    List times;
    Deck bank(int width=37)const{
        Deck d{};
        int r=lo;
        for(int i=0;i<width;i++){
            assert(!d[r]);d[r]=1;
            r+=step;
            if(r>82)r-=82;
        }
        return d;
    }
};
inline vector<Setting> settings(){
    ifstream f("generated/work_W724/phases");
    int n;f>>n;assert(f && n==198);
    vector<Setting> all(n);
    for(auto &s:all){
        int k;f>>s.dr>>s.step>>s.lo>>s.id>>k;
        s.times.resize(k);
        for(int &u:s.times) f>>u;
        assert(f);
    }
    return all;
}
// At time zero physically pick the requested cards up to, but not
// including, position k. No coordinate inversion of the labels.
struct Visit{
    int parent,y,depth,panels,card;
    Deck before;
    List kids;
    Cycle future; // common possible times immediately after the advance
};
struct Tree{
    const Machine& m;
    int f;
    Rows rows;
    vector<Visit> a;
    Tree(const Machine& g,int id,const Rows& wires):m(g),f(1+2*(id/2)),rows(wires){
        a.push_back({-1,0,-1,511,-1,{},{},{}});
        for(int j=0;j<int(wires.size());j++){
            auto d=m.start(id,rows[j]);
            int parent=0;
            for(int k=f;k<int(rows[j].size());k++){
                int c=rows[j][k], y=where(d,c);
                assert(y);
                int v=-1;
                for(int next:a[parent].kids) if(a[next].y==y) v=next;
                if(v<0){
                    v=a.size();
                    a[parent].kids.push_back(v);
                    a.push_back({parent,y,k-f,0,c,d,{},{}});
                }
                a[v].panels|=1<<j;
                swap(d[0],d[y]);
                parent=v;
            }
        }
    }
    void back(const Deck& bank){
        // Physical slot trajectory of each start point over all turns.
        array<Cycle,83> allowed;
        U within[83]={};
        for(int s=1;s<=82;s++) for(int off=0;off<M;off++)
            if(bank[m.image[0][off][s]]) within[s]|=U(1)<<off;
        for(int i=1;i<=82;i++){
            allowed[i].resize(turns);
            int s=i;
            for(int j=0;j<turns;j++){
                allowed[i][j]=within[s];
                s=m.image[0][82][s];
            }
            assert(s==i);
        }
        for(int v=int(a.size())-1;v>=0;v--){
            auto& out=a[v].future;
            if(a[v].kids.empty()) continue;
            out.assign(turns,fill82);
            for(int child:a[v].kids){
                auto& reach=a[child].future;
                const auto& valid=allowed[a[child].y];
                if(reach.empty()){
                    for(int j=0;j<turns;j++) out[j]&=valid[j];
                }else for(int j=0;j<turns;j++){
                    U now=reach[j], later=reach[(j+1)%turns];
                    U pre=now?(U(2)<<last(now))-1:0;
                    if(later) pre|=fill82<<first(later);
                    out[j]&=pre&valid[j];
                }
            }
        }
    }
    List roots()const{
        List out;
        for(int j=0;j<turns;j++) for(U x=a[0].future[j];x;x&=x-1)
            out.push_back(j*82+first(x));
        return out;
    }
    // Test a conflicting edge on an actual physical deck. The before
    // deck could be warmed at this point because a hold exchanges the
    // card at 0 with a named card, commuting with moves away from 0.
    int audit(int v,int t,int r,const Deck& bank)const{
        auto& e=a[v];
        auto d=moveCards(e.before,m.warm[t]);
        assert(where(d,e.card)==r && bank[r]);
        swap(d[0],d[r]);
        int used=0;
        for(int k=0;k<=82;k++){
            int u=(t+k)%P;
            auto next=moveCards(d,m.image[t%M][k]);
            auto holding=e.before;
            swap(holding[0],holding[e.y]);
            assert(next==moveCards(holding,m.warm[u]));
            bool pass=true;
            for(int i:e.kids){
                auto& child=a[i];
                // Use the physical labels of this representative's deck.
                int rr=where(next,holding[child.y]);
                assert(rr==m.warm[u][child.y]);
                bool suffix=child.future.empty();
                if(!suffix){
                    int j=u/82,off=u%82;
                    suffix=(child.future[j]>>off) ||
                            (child.future[(j+1)%turns]&((U(2)<<off)-1));
                }
                pass&=bool(bank[rr]) && suffix;
            }
            assert(pass==bool((e.future[u/82]>>(u%82))&1));
            used++;
        }
        return used;
    }
};

// A slice stores turn-sized bit vectors of arrival times. No intervals,
// no iterative count pruning. One extra turn covers the last advance.
struct Slice{
    int lo;
    Cycle bits;
    Slice(int l,int h):lo(l/82),bits(h/82-lo+1){
        for(int t=l;t<=h;t++) bits[t/82-lo]|=U(1)<<(t%82);
    }
    Slice(const Slice& prev,const Cycle& allowed){
        int start=-1;
        U tail=0;
        for(int i=0;i<=int(prev.bits.size());i++){
            U x=i<int(prev.bits.size())?prev.bits[i]:0;
            U cur=tail;
            if(x) cur|=fill82<<first(x);
            tail=x?(U(2)<<last(x))-1:0;
            int turn=prev.lo+i;
            cur&=allowed[turn%turns];
            if(cur){
                if(start==-1) start=turn;
                bits.resize(turn-start+1);
                bits.back()=cur;
            }
        }
        assert(start!=-1);
        lo=start;
    }
    template<class F> void each(F func)const{
        for(int i=0;i<int(bits.size());i++) for(U x=bits[i];x;x&=x-1)
            func(((lo+i)%turns)*82+first(x));
    }
    int forced(const Machine& m,int y)const{
        int r=0;
        for(int i=0;i<int(bits.size());i++) for(U x=bits[i];x;x&=x-1){
            int k=m.warm[((lo+i)%turns)*82+first(x)][y];
            if(r && r!=k) return 0;
            r=k;
        }
        return r;
    }
    U counts(const Cycle& future)const{
        U ret=0;
        each([&](int t){
            U d=(future[t/82]>>(t%82))|(future[(t/82+1)%turns]<<(82-t%82));
            assert(d&fill83);
            ret|=d&fill83;
        });
        return ret;
    }
};
struct Range{
    int v;
    U counts;
};
struct Proof{
    const Tree& tree;
    vector<Slice> arrival;
    array<vector<Range>,83> forced;
    Proof(const Tree& tr,int l,int h):tree(tr){
        arrival.reserve(tr.a.size());
        arrival.emplace_back(l,h);
        for(int i=1;i<int(tr.a.size());i++){
            const auto &e=tr.a[i];
            auto& times=arrival[e.parent];
            if(e.kids.empty()){
                arrival.emplace_back(0,0);
                continue;
            }
            int r=times.forced(tr.m,e.y);
            if(r) forced[r].push_back({i,times.counts(e.future)});
            arrival.emplace_back(times,e.future);
        }
    }
};
}
