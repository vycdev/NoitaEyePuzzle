// W802. W777's prefix statistic with a moving top and fresh tail rows.
// Route A uses lazy coordinates, route B carries every card position physically.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using namespace std;
using i64 = int64_t;
using Byte = uint8_t;
constexpr int N=83,T=48,K=12;
constexpr i64 P=2147483647,G=16807,START=234899046;
constexpr int OFF[]={9,82,83};
using Perm = array<Byte,N>;
using Decks = array<Perm,2>;
using Rows = array<array<Byte,T+3>,9>;
using Trace = array<array<Byte,T>,9>;
using Steps = array<Perm,T>;
template<class A> void get(A &a) { if(fread(&a,sizeof(a),1,stdin)!=1) abort(); }
inline Perm id(){
    Perm p;
    iota(p.begin(),p.end(),0);
    return p;
}
inline Perm inv(const Perm &p){
    Perm q;
    for(int i=0;i<N;i++) q[p[i]]=i;
    return q;
}
inline i64 power(int n){
    i64 a=G,s=1;
    for(;n;n>>=1,a=a*a%P) if(n&1) s=s*a%P;
    return s;
}
struct Rate {
    int a=-1,b=1;
    bool operator<(Rate r) const {return i64(a)*r.b<i64(b)*r.a;}
    bool operator==(Rate r) const {return i64(a)*r.b==i64(b)*r.a;}
};
using Scores = array<Rate,K>;
struct Path {
    Steps loc, step;
    void init(const Steps &gather,const Steps &motion){
        // c_t[i] is the current position of a tail slot i from before all public
        // shuffles. Carry the exchanges with slot 0 separately in these coordinates.
        Perm c=id();
        for(int t=0;t<T;t++){
            loc[t]=c;
            const Perm &q=gather[t];
            step[t]=motion[t];
            Perm next;
            for(int j=0;j<N;j++) next[q[j]]=j;
            assert(next==motion[t]);
            for(auto &v:c) v=next[v];
        }
    }
};
using Menu=array<Path,6>;
inline void make_menu(Menu &menu,i64 root) {
    // Primary draws are consecutive. Reverse reconstruction jumps to each
    // raw draw separately and undoes the transpositions in ascending order.
    static const auto factors=[](){
        array<array<array<i64,82>,T>,3> m{};
        for(int b=0;b<3;b++) for(int t=0;t<T;t++) for(int i=1;i<=81;i++)
            m[b][t][i]=power(OFF[b]+81*t+82-i);
        return m;
    }();
    for(int b=0;b<3;b++){
        i64 s=root*power(OFF[b])%P;
        Steps q,r,qinv,rinv;
        for(int t=0;t<T;t++){
            q[t]=r[t]=id();
            for(int i=81;i>=1;i--){
                s=G*s%P;
                swap(q[t][i+1],q[t][1+(i*s+P/2)/P]);
            }
            for(int i=1;i<=81;i++){
                i64 z=i*(root*factors[b][t][i]%P);
                int j=z/P+(2*(z%P)>P);
                swap(r[t][i+1],r[t][j+1]);
            }
            qinv[t]=inv(q[t]); rinv[t]=inv(r[t]);
        }
        menu[b*2].init(q,r);
        menu[b*2+1].init(qinv,rinv);
    }
}
struct Prefix {
    bool first[9][T]{},unique[9][T]{};
    int den=0,n=0;
    Prefix(const Rows &rows,int f) {
        set<vector<Byte>> seen;
        for(int p=0;p<9;p++){
            vector<Byte> s;
            for(int t=0;t<T;t++){
                s.push_back(rows[p][f+t]);
                first[p][t]=seen.insert(s).second;
            }
        }
        array<int,9> old{};
        int pairs=0;
        for(int t=0;t<T;t++){
            map<pair<int,int>,int> nodes;
            for(int p=0;p<9;p++){
                auto e=nodes.emplace(make_pair(old[p],rows[p][f+t]),int(nodes.size()));
                old[p]=e.first->second;
                unique[p][t]=e.second;
                assert(first[p][t]==unique[p][t]);
            }
            int k=int(nodes.size());
            den+=n*k;
            n+=k;
            pairs+=k*(k-1)/2;
        }
        assert(den==n*(n-1)/2-pairs && n==int(seen.size()));
    }
    int count(const Trace &ranks) const {
        int hist[N]{},pairs=0;
        for(int t=0;t<T;t++){
            for(int p=0;p<9;p++) if(first[p][t]) pairs+=hist[ranks[p][t]];
            for(int p=0;p<9;p++) if(first[p][t]) hist[ranks[p][t]]++;
        }
        return pairs;
    }
    int recount(const Trace &ranks) const {
        int tot[N]{},pairs=0;
        int local[T][N]{};
        for(int p=0;p<9;p++) for(int t=0;t<T;t++) if(unique[p][t]){
            int k=ranks[p][t];
            tot[k]++;
            pairs-=local[t][k]++;
        }
        for(int v:tot) pairs+=v*(v-1)/2;
        return pairs;
    }
};
inline bool homes(const Rows &rows,int f,const Perm &B,Trace &origin){
    for(int p=0;p<9;p++){
        Perm deck=B;
        if(f==3) swap(deck[0],*find(deck.begin(),deck.end(),rows[p][2]));
        Perm pos=inv(deck);
        for(int t=0;t<T;t++){
            Byte g=rows[p][f+t],r=pos[g];
            if(!r) return false;
            origin[p][t]=r;
            swap(pos[deck[0]],pos[g]);
            swap(deck[r],deck[0]);
        }
    }
    return true;
}
inline void project(const Trace &origin,const Steps &loc,Trace &a){
    for(int t=0;t<T;t++) for(int p=0;p<9;p++) a[p][t]=loc[t][origin[p][t]];
}
inline void advance(Perm &pos,const Perm &step){
#ifdef __aarch64__
    uint8x16x4_t lo=vld1q_u8_x4(step.data());
    uint8x16x2_t hi={vld1q_u8(step.data()+64),vextq_u8(vld1q_u8(step.data()+67),vdupq_n_u8(0),13)};
    for(int j=0;j<80;j+=16){
        auto x=vld1q_u8(pos.data()+j);
        auto y=vqtbl4q_u8(lo,x);
        vst1q_u8(pos.data()+j,vqtbx2q_u8(y,hi,vsubq_u8(x,vdupq_n_u8(64))));
    }
    for(int j=80;j<N;j++) pos[j]=step[pos[j]];
#else
    for(auto &r:pos) r=step[r];
#endif
}
inline bool replay(const Rows &rows,int f,const Perm &B,const Steps &steps,Trace &out){
    for(int p=0;p<9;p++){
        Perm pos=inv(B);
        Byte top=B[0];
        if(f==3){
            swap(pos[top],pos[rows[p][2]]);
            top=rows[p][2];
        }
        for(int t=0;t<T;t++){
            Byte g=rows[p][f+t],r=pos[g];
            if(r==0) return false;
            out[p][t]=r;
            pos[top]=r;
            pos[g]=0;
            top=g;
            advance(pos,steps[t]);
        }
    }
    return true;
}
struct Scanner {
    Rows rows;
    Prefix pref[2];
    explicit Scanner(const Rows &x): rows(x),pref{Prefix(x,1),Prefix(x,3)} {}
    Scores score(const Decks &B,const Menu &menu) const {
        Scores rates;
        for(int b=0;b<2;b++) for(int z=0;z<2;z++){
            int f=1+2*z;
            Trace h,a,r;
            bool ok=homes(rows,f,B[b],h);
            for(int i=b?2:0;i<(b?6:2);i++){
                auto &path=menu[i];
                bool ok2=replay(rows,f,B[b],path.step,r);
                assert(ok==ok2);
                if(!ok) continue;
                project(h,path.loc,a);
                assert(a==r);
                int num=pref[z].count(a);
                assert(num==pref[z].recount(r));
                rates[2*i+z]={num,pref[z].den};
            }
        }
        return rates;
    }
};
