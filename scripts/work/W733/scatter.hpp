#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#include <map>
#include <iomanip>
#include <tuple>
#include <set>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using namespace std;
using bit = uint64_t;
using wide = __uint128_t;
using word64 = array<uint8_t,64>;
struct Pattern{
    word64 d;
    unsigned group;
};
struct Bucket{
    bit options=0;
    vector<Pattern> choices;
};
struct Results{
    bit pairs=0, eq=0, eq_cells=0, parity=0, parity_cells=0;
    bit compatible=0,consistent=0,injective=0;
    bit checksum=0;
    void print() const{
        cout<<pairs<<' '<<eq<<' '<<eq_cells<<' '<<parity<<' '<<parity_cells<<' '<<consistent<<' '<<injective<<' '<<compatible<<' '<<checksum;
    }
};
struct Window{
    word64 letters;
    bit wt;
    array<bit,5> planes{};
    void init(){
        for(int i=0;i<64;i++){
            int c=letters[i]; assert(c<32);
            for(int j=0;j<5;j++) planes[j]|=bit((c>>j)&1)<<i;
        }
    }
};

inline bit matchA(const word64& u,const word64& v){
#ifdef __aarch64__
    uint8x16_t a=vceqq_u8(vld1q_u8(u.data()),vld1q_u8(v.data()));
    uint8x16_t b=vceqq_u8(vld1q_u8(u.data()+16),vld1q_u8(v.data()+16));
    uint8x16_t c=vceqq_u8(vld1q_u8(u.data()+32),vld1q_u8(v.data()+32));
    uint8x16_t d=vceqq_u8(vld1q_u8(u.data()+48),vld1q_u8(v.data()+48));
    const uint8x16_t p={1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
    auto ab=vpaddq_u8(vandq_u8(a,p),vandq_u8(b,p));
    auto cd=vpaddq_u8(vandq_u8(c,p),vandq_u8(d,p));
    auto half=vpaddq_u8(ab,cd);
    return vgetq_lane_u64(vreinterpretq_u64_u8(vpaddq_u8(half,half)),0);
#else
    bit r=0;
    for(int t=0;t<64;t++) if(u[t]==v[t]) r|=bit(1)<<t;
    return r;
#endif
}
inline bit matchB(const Window& u,const Window& v){
    bit val=0;
    for(int k=0;k<5;k++) val|=u.planes[k]^v.planes[k];
    return ~val;
}

struct Item{
    bit key,options;
    unsigned id;
};
struct Index{
    vector<Item> table;
    vector<Bucket> buckets;
    array<bit,64> rhs{};
    unsigned bits=0;
    // Small open-addressed index. Keys are checked in full after the probe.
    unsigned pos(bit x) const{
        return ((x^(x>>31))*0x9e3779b97f4a7c15ull)>>(64-bits);
    }
    const Item& find(bit x) const{
        unsigned s=pos(x);
        while(table[s].options && table[s].key!=x) s=(s+1)&(table.size()-1);
        return table[s];
    }
    void build(const vector<Pattern>& all,bool second){
        map<bit,Bucket> tmp;
        array<bool,64> initialized{};
        for(auto& d:all){
            bit m=0,flag=bit(1)<<d.group;
            if(second){
                for(auto it=d.d.rbegin();it!=d.d.rend();it++) m=(m<<1)|(*it==0);
            }else m=matchA(d.d,word64{});
            auto& w=tmp[m];
            w.options|=flag;
            w.choices.push_back(d);
            for(int t=0;t<64;t++){
                if(initialized[d.group]) assert(bool(rhs[t]&flag)==bool(d.d[t]&1));
                else if(d.d[t]&1) rhs[t]|=flag;
            }
            initialized[d.group]=true;
        }
        bits=1;
        while((1u<<bits)<tmp.size()*3) bits++;
        table.resize(1u<<bits);
        for(auto& kv:tmp){
            bit x=kv.first;
            unsigned s=pos(x);
            while(table[s].options) s=(s+1)&(table.size()-1);
            table[s]={x,kv.second.options,(unsigned)buckets.size()};
            buckets.push_back(std::move(kv.second));
        }
    }
    // Weighted forest over GF(2), packed across traces and tap parities.
    bit forest(const word64& u,const word64& v,bit keep) const{
        unsigned char parent[32];
        for(int i=0;i<32;i++) parent[i]=i;
        bit val[32];
        for(int t=0;t<64;t++){
            int a=u[t],b=v[t];
            bit q=rhs[t];
            while(parent[a]!=a){q^=val[a];a=parent[a];}
            while(parent[b]!=b){q^=val[b];b=parent[b];}
            if(a==b){
                keep&=~q;
                if(!keep) return 0;
            }else{
                parent[b]=a; val[b]=q;
            }
        }
        return keep;
    }
    // Binary row reduction on letter-indicator equations in reverse clock order.
    bit gaussian(const word64& u,const word64& v,bit keep) const{
        unsigned rows[32]={};
        bit right[32];
        for(int t=63;t>=0;t--){
            unsigned row=(1u<<u[t])^(1u<<v[t]);
            bit q=rhs[t];
            while(row){
                unsigned i=__builtin_ctz(row);
                if(!rows[i]){
                    rows[i]=row;
                    right[i]=q;
                    break;
                }
                row^=rows[i];
                q^=right[i];
            }
            if(!row){
                keep&=~q;
                if(!keep) return 0;
            }
        }
        return keep;
    }
};
// Exact completion for any surviving difference graph. Components can translate
// independently but must remain disjoint. Unseen names use unused ranks.
inline wide rotate_set(wide x,int k,int m){
    return ((x<<k)|(x>>(m-k)))&((wide(1)<<m)-1);
}
bool pack(const vector<wide>& parts,int i,wide used,int m){
    if(i==(int)parts.size()) return true;
    for(int j=0;j<m;j++){
        wide next=rotate_set(parts[i],j,m);
        if(!(next&used) && pack(parts,i+1,used|next,m)) return true;
    }
    return false;
}
int full(const word64& u,const word64& v,const word64& d,int m){
    vector<pair<int,int>> adj[32];
    for(int t=0;t<64;t++){
        adj[u[t]].push_back({v[t],m-d[t]});
        adj[v[t]].push_back({u[t],d[t]});
    }
    int z[32];fill(z,z+32,-1);
    vector<wide> parts;
    bool duplicate=false;
    for(int seed=0;seed<32;seed++) if(!adj[seed].empty()&&z[seed]<0){
        vector<int> todo={seed};
        z[seed]=0;
        wide mask=0;
        for(int i=0;i<(int)todo.size();i++){
            int a=todo[i];
            wide bit=wide(1)<<z[a];
            if(mask&bit) duplicate=true;
            mask|=bit;
            for(auto [b,step]:adj[a]){
                int k=(z[a]+step)%m;
                if(z[b]>=0 && z[b]!=k) return 0;
                if(z[b]<0){z[b]=k;todo.push_back(b);}
            }
        }
        if(todo.size()>1) parts.push_back(mask);
    }
    if(duplicate) return 1;
    if(parts.empty() || pack(parts,1,parts[0],m)) return 3;
    return 2;
}

template<bool second>
void score(const Index& ix,const vector<Window>& words,size_t lo,size_t hi,Results& res){
    for(size_t i=lo;i<hi;i++){
        const Window& a=words[i];
        for(size_t j=0;j<=i;j++){
            const Window& b=words[j];
            bit eq=second?matchB(a,b):matchA(a.letters,b.letters);
            const Item& lookup=ix.find(eq);
            if(!lookup.options) continue;
            const auto& group=ix.buckets[lookup.id];
            bit wt=a.wt*b.wt*(i==j?1:2);
            res.eq+=wt;
            res.eq_cells+=wt*group.choices.size();
            bit keep=second?ix.gaussian(a.letters,b.letters,lookup.options):
                              ix.forest(a.letters,b.letters,lookup.options);
            if(!keep) continue;
            res.parity+=wt;
            for(auto& p:group.choices) if((keep>>p.group)&1){
                res.parity_cells+=wt;
                int status=full(a.letters,b.letters,p.d,82);
                res.consistent+=wt*(status>=1);
                res.injective+=wt*(status>=2);
                res.compatible+=wt*(status>=3);
                res.checksum+=wt*(bit(1)+i+words.size()*j)*(p.group+1);
            }
        }
    }
}
