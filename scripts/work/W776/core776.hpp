// W776 core: free count at every trie node, equal readers at three copy levels.
// Local windows: bit i = absolute tape time W0+i (unrolled). Backward dilation
// "exists c in [0,82] with i+c < n" never wraps inside a window.
#pragma once
#include <vector>
#include <array>
#include <map>
#include <unordered_map>
#include <cstdint>
#include <algorithm>
using LB=std::vector<uint64_t>;
static inline bool lget(const LB& m,int i){return (m[i>>6]>>(i&63))&1;}
static inline void lset(LB& m,int i){m[i>>6]|=uint64_t(1)<<(i&63);}
static inline bool lany(const LB& m){for(auto w:m) if(w) return true; return false;}
static inline void land(LB& a,const LB& b){for(size_t i=0;i<a.size();i++) a[i]&=b[i];}
static inline void lor(LB& a,const LB& b){for(size_t i=0;i<a.size();i++) a[i]|=b[i];}
// x |= x>>s  (bit i takes bit i+s), ascending in place reads only unmodified words.
static inline void shor(LB& x,int s){
    int ws=s>>6,bs=s&63,nw=x.size();
    for(int i=0;i<nw;i++){
        int j=i+ws; if(j>=nw) break;
        uint64_t v=x[j]>>bs;
        if(bs && j+1<nw) v|=x[j+1]<<(64-bs);
        x[i]|=v;
    }
}
// bit i becomes OR of bits i..i+82 (doubling 1,2,4,8,16,32 covers 0..63, then 19 -> 0..82)
static inline void dil(LB& x){for(int s:{1,2,4,8,16,32,19}) shor(x,s);}

// One private chain of a copied panel: levels 0..m-1 (depths L+1..k40).
// good[j]: node j's own time mask (reader in bank). off[j] (j<m-1): AND of the
// masks of node j's children other than the chain child (all ones if none).
// cont: AND of the children masks of node m-1 (all ones if none).
// slot[q][i]: slot of the requested coordinate at copy level m-3+q at time i.
struct Chain {
    int m=0;
    std::vector<LB> good,off;
    LB cont;
    std::array<std::vector<unsigned char>,3> slot;
};
using Key=int; // (r38*83+r39)*83+r40
// Primary: decompose by reader triple. Returns U (times of level 0, both chains).
struct Triples {
    std::unordered_map<Key,LB> a38;          // per triple: times at level m-3
    std::map<std::pair<int,int>,LB> a39;     // (r39,r40): times at level m-2
    std::map<int,LB> a40;                    // r40: times at level m-1
};
static Triples triples(const Chain& C,int n,const std::array<char,83>& bank){
    Triples T;
    int nw=(n+63)/64;
    std::array<std::array<LB,83>,3> S;
    for(int q=0;q<3;q++) for(int r=0;r<83;r++) S[q][r].assign(nw,0);
    for(int q=0;q<3;q++) for(int i=0;i<n;i++){int r=C.slot[q][i]; if(bank[r]) lset(S[q][r],i);}
    int m=C.m;
    LB base=C.cont; dil(base);
    for(int r40=0;r40<83;r40++) if(bank[r40]){
        LB a=base; land(a,S[2][r40]); land(a,C.good[m-1]);
        if(!lany(a)) continue;
        T.a40[r40]=a;
        LB b1=a; land(b1,C.off[m-2]); dil(b1);
        for(int r39=0;r39<83;r39++) if(bank[r39]){
            LB c=b1; land(c,S[1][r39]); land(c,C.good[m-2]);
            if(!lany(c)) continue;
            T.a39[{r39,r40}]=c;
            LB b2=c; land(b2,C.off[m-3]); dil(b2);
            for(int r38=0;r38<83;r38++) if(bank[r38]){
                LB d=b2; land(d,S[0][r38]); land(d,C.good[m-3]);
                if(lany(d)) T.a38[(r38*83+r39)*83+r40]=std::move(d);
            }
        }
    }
    return T;
}
// back chain from level m-3 to level 0; levels[j] receives the mask at level j if non-null
static LB backChain(const Chain& C,LB x,std::vector<LB>* levels=nullptr){
    int m=C.m;
    if(levels){levels->assign(m,LB()); (*levels)[m-3]=x;}
    for(int j=m-4;j>=0;j--){
        land(x,C.off[j]); dil(x); land(x,C.good[j]);
        if(levels) (*levels)[j]=x;
    }
    return x;
}
static LB coupledU(const Chain& A,const Chain& B,int n,const std::array<char,83>& bank,long* ntriples=nullptr){
    int nw=(n+63)/64;
    LB U(nw,0);
    Triples TA=triples(A,n,bank),TB=triples(B,n,bank);
    long cnt=0;
    for(auto& [k,ma]:TA.a38){
        auto it=TB.a38.find(k);
        if(it==TB.a38.end()) continue;
        cnt++;
        LB ua=backChain(A,ma),ub=backChain(B,it->second);
        land(ua,ub); lor(U,ua);
    }
    if(ntriples) *ntriples=cnt;
    return U;
}

// Independent checker: 2-D bit matrix over (time of chain A, time of chain B).
// Rows i = time of A, bit j = time of B. Equal-reader relation at the copy levels.
static LB coupled2D(const Chain& A,const Chain& B,int n,const std::array<char,83>& bank){
    int nw=(n+63)/64,m=A.m;
    std::vector<LB> S(n,LB(nw,0));
    auto eqLevel=[&](int lvl,std::vector<LB>& out,const std::vector<LB>& prev,bool first){
        // out[i] = (prev-derived row i) AND eq(i,.) ; first: prev ignored
        int q=lvl-(m-3);
        std::array<LB,83> col;
        for(int r=0;r<83;r++) col[r].assign(nw,0);
        for(int j=0;j<n;j++){int r=B.slot[q][j]; if(bank[r] && lget(B.good[lvl],j)) lset(col[r],j);}
        for(int i=0;i<n;i++){
            int r=A.slot[q][i];
            if(!bank[r] || !lget(A.good[lvl],i)){std::fill(out[i].begin(),out[i].end(),0);continue;}
            if(first) out[i]=col[r];
            else{ for(int w=0;w<nw;w++) out[i][w]=prev[i][w]&col[r][w]; }
        }
    };
    // level m-1
    LB ca=A.cont,cb=B.cont; dil(ca); dil(cb);
    eqLevel(m-1,S,S,true);
    for(int i=0;i<n;i++){
        if(!lget(ca,i)){std::fill(S[i].begin(),S[i].end(),0);continue;}
        land(S[i],cb);
    }
    for(int lvl=m-2;lvl>=0;lvl--){
        // children of level lvl sit at the next time: mask by off, then dilate both axes
        for(int i=0;i<n;i++){
            if(!lget(A.off[lvl],i)){std::fill(S[i].begin(),S[i].end(),0);continue;}
            land(S[i],B.off[lvl]);
        }
        for(int s:{1,2,4,8,16,32,19}) for(int i=0;i+s<n;i++) lor(S[i],S[i+s]);
        for(int i=0;i<n;i++) dil(S[i]);
        if(lvl>=m-3) eqLevel(lvl,S,S,false);
        else for(int i=0;i<n;i++){
            if(!lget(A.good[lvl],i)){std::fill(S[i].begin(),S[i].end(),0);continue;}
            land(S[i],B.good[lvl]);
        }
    }
    LB U(nw,0);
    for(int i=0;i<n;i++) if(lget(S[i],i)) lset(U,i);
    return U;
}
