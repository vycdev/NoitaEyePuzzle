#include "fast.cpp"
#include <numeric>
#include <cassert>
namespace hub {
using Row=std::vector<int>;
using Vec=std::array<int,5>;
struct Panel {
    Row a,free;
    explicit Panel(const byte_t *x,const byte_t *mask,int n) {
        for(int i=0;i<n;++i){
            a.push_back(mask[i]?-1:x[i]);
            if(!mask[i]) free.push_back(i);
        }
    }
};
static Vec full(const Row &r){
    Vec count{};
    Counts prev;
    prev.fill(-10);
    int barrier=-1;
    for(int j=0;j<int(r.size());j++){
        int x=r[j];
        if(x<0){barrier=j; continue;}
        int d=j-prev[x];
        if(prev[x]>barrier && d>=2 && d<=6) count[d-2]++;
        prev[x]=j;
    }
    return count;
}
static Vec by_list(const Row &r){
    Vec count{};
    for(int x=0;x<83;x++){
        int left=-1;
        for(int j=0;j<int(r.size());j++){
            if(r[j]<0) left=-1;
            if(r[j]==x){
                if(left>=0 && j-left<=6){
                    assert(j-left>=2);
                    count[j-left-2]++;
                }
                left=j;
            }
        }
    }
    return count;
}
// Remove a sign, leaving a vacant but transparent cell. Two nearest
// gaps go away, one joined gap may be added. Insertion reverses this.
static void erase(Row &a,int i,Vec &v,int sign){
    int l=i-1,r=i+1;
    while(l>=0 && i-l<=6 && a[l]!=-1 && a[l]!=a[i]) --l;
    while(r<int(a.size()) && r-i<=6 && a[r]!=-1 && a[r]!=a[i]) ++r;
    bool L=l>=0 && i-l<=6 && a[l]==a[i];
    bool R=r<int(a.size()) && r-i<=6 && a[r]==a[i];
    if(L) v[i-l-2]-=sign;
    if(R) v[r-i-2]-=sign;
    if(L && R && r-l<=6) v[r-l-2]+=sign;
}
static Vec delta(Row &a,int i,int j){
    int x=a[i],y=a[j];
    Vec d{};
    erase(a,i,d,1);
    a[i]=-2;
    erase(a,j,d,1);
    a[j]=x;
    erase(a,j,d,-1);
    a[i]=y;
    erase(a,i,d,-1);
    return d;
}
static std::pair<ull,ull> ratio(Vec d){
    ull top=1,bottom=1;
    for(int k=1;k<5;k++) for(int h=0;h<std::abs(d[k]);h++){
        top*=d[k]>0?3*(k+1):20;
        bottom*=d[k]>0?20:3*(k+1);
    }
    return {top,bottom};
}
static bool accept(Random &rng,Vec d){
    auto [x,y]=ratio(d);
    if(x>=y) return true;
    ull z;
    do z=rng.g(); while(z<(-y)%y);
    return z%y<x;
}
static bool ok(const Row &x,int i,int v){
    return (!i || x[i-1]!=v) && (i+1==int(x.size()) || x[i+1]!=v);
}
struct State {
    std::vector<Panel> panels;
    std::vector<int> which;
    const byte_t *raw;
    std::array<int,9> start;
    State(const byte_t *src,const byte_t *mask):raw(src){
        int offset=0;
        for(int p=0;p<9;p++){
            start[p]=offset;
            panels.emplace_back(src+offset,mask+offset,L[p]);
            for(auto i:panels.back().free) which.push_back(p);
            offset+=L[p];
        }
    }
    int step(Random &rng,int steps,bool variety,bool debug){
        int moved=0;
        while(steps--){
            int p=rng(which.size());
            p=which[p];
            auto &b=panels[p];
            int i=b.free[rng(b.free.size())],j=b.free[rng(b.free.size())];
            Row &a=b.a;
            int x=a[i],y=a[j];
            if(x==y) continue;
            auto works=[&](int k,int other,int v){
                for(int l:{k-1,k+1}) if(l>=0 && l<L[p] && l!=other &&
                    (a[l]<0?raw[start[p]+l]:a[l])==v) return false;
                return true;
            };
            if(!works(i,j,y)||!works(j,i,x)) continue;
            Vec before{};
            if(debug) before=full(a);
            auto d=delta(a,i,j);
            if(debug){
                auto after=full(a);
                for(int k=0;k<5;k++) assert(after[k]-before[k]==d[k]);
                auto [u,v]=ratio(d);
                long double expected=1;
                for(int k=1;k<5;k++) expected*=std::pow(.15L*(k+1),after[k]-before[k]);
                assert(std::abs(expected-u/(long double)v)<1e-12L);
            }
            if(d[0] || (variety && !accept(rng,d))) std::swap(a[i],a[j]);
            else moved++;
        }
        return moved;
    }
    int score(const State &init,int &unchanged){
        int sum=0;
        for(int p=0;p<9;p++){
            auto &b=panels[p];
            Vec v=full(b.a);
            assert(v==by_list(b.a));
            assert(v[0]==full(init.panels[p].a)[0]);
            for(int i:b.free){
                unchanged+=raw[start[p]+i]==b.a[i];
                for(int j:{i-1,i+1}) if(j>=0 && j<L[p])
                    assert(b.a[i]!=(b.a[j]<0?raw[start[p]+j]:b.a[j]));
            }
            for(int k=1;k<5;k++) sum+=(5-k)*v[k];
        }
        return sum;
    }
};
}
extern "C" int siblings(ull seed,const byte_t* src,const byte_t* mask,
                        int law,int steps,int B,int* out){
    Random rng(seed);
    hub::State init(src,mask),hubstate=init;
    int dummy=0;
    int original=init.score(init,dummy);
    if(steps>0) hubstate.step(rng,steps,law,true);
    for(int r=0;r<B;r++){
        auto child=hubstate;
        int moves=0;
        if(!steps){
            for(int p=0;p<9;p++){
                auto &b=child.panels[p];
                int goal=hub::full(b.a)[0];
                int tries=0;
                while(true){
                    if(++tries>100000) return -1;
                    for(int i=int(b.free.size())-1;i>0;i--)
                        std::swap(b.a[b.free[i]],b.a[b.free[rng(i+1)]]);
                    if(hub::full(b.a)[0]!=goal) continue;
                    bool good=true;
                    for(int i:b.free) for(int j:{i-1,i+1}) if(j>=0 && j<L[p] &&
                        b.a[i]==(b.a[j]<0?src[child.start[p]+j]:b.a[j])) good=false;
                    if(good) break;
                }
                moves=std::max(moves,tries);
            }
        } else moves=child.step(rng,steps,law,false);
        int matched=0;
        *out++=child.score(init,matched);
        *out++=moves;
        *out++=matched;
    }
    return original;
}
extern "C" int tinycheck(const byte_t *s,int n){
    hub::Row a;
    for(int k=0;k<n;k++) a.push_back(s[k]==3?-1:s[k]);
    int count=0;
    for(int i=0;i<n;i++) for(int j=0;j<n;j++){
        if(a[i]<0 || a[j]<0 || a[i]==a[j]) continue;
        auto b=a;
        std::swap(b[i],b[j]);
        if(!hub::ok(b,i,b[i]) || !hub::ok(b,j,b[j])) continue;
        auto x=hub::by_list(a),y=hub::by_list(b);
        auto tmp=a;
        auto diff=hub::delta(tmp,i,j);
        assert(tmp==b);
        for(int k=0;k<5;k++) assert(diff[k]==y[k]-x[k]);
        auto [u,v]=hub::ratio(diff);
        long double expected=1;
        for(int k=1;k<5;k++) expected*=std::pow(.15L*(k+1),y[k]-x[k]);
        assert(std::abs(expected-u/(long double)v)<1e-12L);
        count++;
    }
    return count;
}
