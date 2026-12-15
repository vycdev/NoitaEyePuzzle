// Two local searches. Shared storage only for sorted prefixes, output and timing.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <cstring>
#include <vector>
#include "../W798/banks.hpp"
using namespace std;
using U = uint8_t;
using Deck = array<U,83>;
using Pattern = array<U,64>;
struct Item {
    Pattern code{};
    int index;
};
struct Index {
    const U *book;
    vector<int> starts;
    vector<Item> rows;
    int a, route, depth;
    Index(const U *text, const int *offsets, int m, int letters, int how, int len)
        :book(text), starts(offsets,offsets+m), a(letters),route(how),depth(len) {
        rows.reserve(m);
        for (int i=0;i<m;i++) {
            Item z{}; z.index=i;
            int names[30]{}, k=0, last[30]{};
            for (int t=0;t<len;t++){
                int x=book[starts[i]+t]; assert(x<a);
                if (!route) {
                    if (x==a-1) z.code[t]=30;
                    else {
                        if (!names[x]) names[x]=++k;
                        z.code[t]=names[x];
                    }
                } else {
                    z.code[t]=x==a-1 ? 65 : last[x] ? t+1-last[x] : 0;
                    last[x]=t+1;
                }
            }
            rows.push_back(z);
        }
        sort(rows.begin(),rows.end(),[](auto &x,auto &y){return x.code<y.code;});
    }
};
using Report = void (*)(int,int,const U*);
struct Timeout {};
struct Output {
    const Index &idx;
    const U *wire;
    U *best;
    Report report;
    int first;
    double end;
    uint64_t *stats;
    vector<uint64_t> seen;
    Output(Index &i,const U *w,U *h,Report cb,int f,double left,uint64_t *s)
      :idx(i),wire(w),best(h),report(cb),first(f),end(double(clock())/CLOCKS_PER_SEC+left),
       stats(s),seen(i.rows.size()) {}
    void visit(int lo,int hi,int t){
        if (((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        if (!t) return;
        // The interval is unique given its left endpoint and depth.
        uint64_t flag=uint64_t(1)<<(t-1);
        if (!(seen[lo]&flag)) {
            seen[lo]|=flag;
            stats[1]++;
            for(int j=lo;j<hi;++j){
                U &v=best[idx.rows[j].index];
                v=max<int>(v,t);
            }
        }
    }
    bool tier(int t)const {return t==first || t==40 || t==64;}
};

// A: inverse card positions. Collapse each word's powers to one signed displacement.
// Scan all pattern children, including incompatible ones, using the cycle test first.
struct Position {
    Output &out;
    int n, step[2];
    Deck invQ{}, powers[257]{};
    int occupied[83]{}, reader[31]{}, action[31]{}, prev[31]{}, phase[64]{};
    Position(Output &o,int N,const U *s,const U *q,int d,int e):out(o),n(N),step{d,e}{
        for (int j=0;j<n;++j) {
            invQ[q[j]]=j; powers[128][j]=j;
        }
        for(int t=1;t<=128;t++) for(int j=0;j<n;j++){
            powers[128+t][j]=s[powers[127+t][j]];
            powers[128-t][s[j]]=powers[129-t][j];
        }
        fill_n(reader,31,-1);
        fill_n(prev,31,-1);
    }
    void visit(int lo,int hi,int t,int start,int sum,const Deck &pos){
        out.visit(lo,hi,t);
        auto &idx=out.idx;
        if(out.tier(t)){
            for(int j=lo;j<hi;j++){
                auto &row=idx.rows[j];
                U table[30]{};
                for(int h=0;h<t;h++){
                    int name=idx.book[idx.starts[row.index]+h], x=row.code[h];
                    table[name]=1+2*reader[x]+action[x];
                }
                out.report(t,row.index,table);
            }
        }
        if(t==idx.depth) return;
        phase[t]=sum;
        int target=pos[out.wire[t]];
        for(int j=lo;j<hi;){
            int k=j, x=idx.rows[k].code[t];
            auto iter=upper_bound(idx.rows.begin()+j,idx.rows.begin()+hi,x,
                                  [t](int v,const Item &r){return v<r.code[t];});
            j=int(iter-idx.rows.begin());
            int old=prev[x];
            if (old>=start) {
                // In the same word, initial slots of repeated emissions must
                // differ by precisely the intervening power along S.
                if (powers[128+sum-phase[old]][pos[out.wire[old]]]!=target) {
                    out.stats[2]++;
                    continue;
                }
            }
            int r=powers[128-sum][target];
            if (reader[x]>=0 ? reader[x]!=r : occupied[r]!=0) {
                out.stats[3]++;
                continue;
            }
            bool fresh=old<0;
            reader[x]=r; occupied[r]=x; prev[x]=t;
            if(x==30) {
                Deck next{};
                for(int c=0;c<n;c++) next[c]=invQ[powers[128-sum][pos[c]]];
                visit(k,j,t+1,t+1,0,next);
            } else if (fresh) {
                for(int a:{0,1}){
                    action[x]=a;
                    visit(k,j,t+1,start,sum+step[a],pos);
                }
            } else visit(k,j,t+1,start,sum+step[action[x]],pos);
            prev[x]=old;
            if(fresh){reader[x]=-1; occupied[r]=0;}
        }
    }
};

// B: force a slot by searching the literal current deck. Its last-use position
// predicts the next gap code. No cycle decomposition or word arithmetic.
struct Literal {
    Output &out;
    int n;
    Deck gather[3]{};
    int recent[83]{}, choice[83]{}, slot[64]{}, space=-1;
    Literal(Output &o,int N,const U *s,const U *q,int d,int e):out(o),n(N) {
        for(int j=0;j<n;++j) gather[2][j]=q[j];
        for(int a=0;a<2;a++) {
            int k=a?e:d;
            for(int j=0;j<n;++j){
                int y=j;
                for(int v=0;v<abs(k);v++) y=k<0?int(find(s,s+n,y)-s):s[y];
                gather[a][j]=y;
            }
        }
    }
    void visit(int l,int h,int t,const Deck &deck){
        out.visit(l,h,t);
        auto &idx=out.idx;
        if(out.tier(t)){
            for(int j=l;j<h;j++){
                int i=idx.rows[j].index;
                U code[30]{};
                const U *p=idx.book+idx.starts[i];
                for(int z=t-1;z>=0;--z) code[p[z]]=1+2*slot[z]+(choice[slot[z]]==1);
                out.report(t,i,code);
            }
        }
        if(t==idx.depth) return;
        int r=0;
        while(deck[r]!=out.wire[t]) ++r;
        int was=recent[r]; slot[t]=r;
        for(int blank=0;blank<=1;blank++){
            if(blank ? (space<0 ? was!=0 : space!=r) : space==r) continue;
            int token=blank?65:was?t+1-was:0;
            auto bound=[&](int limit){
                int a=l,b=h;
                while(a<b){
                    int mid=(a+b)/2;
                    if(idx.rows[mid].code[t]<limit) a=mid+1; else b=mid;
                }
                return a;
            };
            int lo=bound(token),hi=bound(token+1);
            if(lo==hi) {out.stats[3]++; continue;}
            if(blank) space=r;
            recent[r]=t+1;
            int low=blank?2:was?choice[r]:0, high=was||blank?low:1;
            for(int a=low;a<=high;++a) {
                choice[r]=a;
                Deck next{};
                for(int j=0;j<n;++j) next[j]=deck[gather[a][j]];
                visit(lo,hi,t+1,next);
            }
            recent[r]=was;
            if(blank&&!was) space=-1;
        }
    }
};

extern "C" Index *make_index(const U *book,const int *off,int m,int a,int how,int len) {
    return new Index(book,off,m,a,how,len);
}
extern "C" void drop(Index *ix){delete ix;}
extern "C" int run(Index *ix,const U *b,const U *s,const U *q,int n,int d,int e,
                   const U *w,int first,U *best,Report cb,double left,uint64_t *stats) {
    Output output(*ix,w,best,cb,first,left,stats);
    Deck root{};
    try {
        if(ix->route==0) {
            Position a(output,n,s,q,d,e);
            for (int i=0;i<n;++i) root[b[i]]=i;
            a.visit(0,int(ix->rows.size()),0,0,0,root);
        } else {
            copy_n(b,n,root.data());
            Literal v(output,n,s,q,d,e);
            v.visit(0,int(ix->rows.size()),0,root);
        }
    } catch (const Timeout &) {return 1;}
    return 0;
}

// W798's bit representation for a used reader bank. No assumption that
// the whole bank is independent under a single common move.
extern "C" int safe(const U *code,int a,const U *moves,int n){
    Wide bank=0;
    for(int x=0;x<a;++x) if(code[x]) {
        int r=(code[x]-1)/2;
        assert(!(bank&bit(r))); bank|=bit(r);
    }
    for(int x=0;x<a;++x) if(code[x]) {
        int k=x==a-1?2:(code[x]-1)%2;
        const U *m=moves+n*k;
        int r=(code[x]-1)/2, dst=int(find(m,m+n,r)-m);
        if(bank&bit(dst)) return 0;
    }
    return 1;
}
