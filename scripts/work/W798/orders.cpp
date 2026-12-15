// Follow-up 3. Every permutation of the pair list, with a bound on
// active letters. Trie transitions are gaps to the last occurrence.
// No candidate names or assignments are returned.
#include "../W714/deck.hpp"
#include "banks.hpp"
#include <ctime>
#include <cstring>

struct OrderTest {
    const Trie &trie;
    int n,a,len,k;
    const Byte *b,*s,*x,*y,*wire;
    int move[83], flip[83], step[83], start[83];
    uint64_t *stats;
    Byte *hits;
    // With FRONTIER, output bit 1 marks offset subtrees still at risk
    // above k. Bit 0 always records actual hits within the bound.
#ifdef FRONTIER
    vector<bool> seen;
#endif
    clock_t begin;
    double budget;
    OrderTest(const Trie &idx,const Byte *q,const Byte *w,int limit,uint64_t *res,Byte *ok,double cap)
        :trie(idx),n(q[0]),a(q[1]),len(idx.depth),k(limit),b(q+2),s(b+n),
         x(s+n),y(x+a),wire(w),stats(res),hits(ok),begin(clock()),budget(cap) {
#ifdef FRONTIER
        seen.resize(idx.nodes.size());
#endif
        memset(move,-1,sizeof move);
        for(int i=0;i<n;++i) step[s[i]]=i,start[b[i]]=i;
        for(int j=0;j<a;++j) {
            move[x[j]]=move[y[j]]=j;
            flip[x[j]]=y[j]; flip[y[j]]=x[j];
        }
    }
    void progress(int t) {
        ++stats[t+1];
        if ((++stats[0]&32767)==0 && double(clock()-begin)/CLOCKS_PER_SEC>=budget) throw 1;
    }
    void omitted([[maybe_unused]] int v) {
#ifdef FRONTIER
        if(!seen[v]) {
            seen[v]=true;
            trie.each(v,[&](int i){hits[i]|=2;});
        }
#endif
    }
    void accept(int v) {
        ++stats[66];
        trie.each(v,[&](int i){hits[i]|=1;});
    }
};

// For each original coordinate z, precompute the next step j>=i when
// the undisturbed card would be in a pair. The positive branch changes
// z to the coordinate of the partner. The negative branch forbids
// only this (reader,pair) assignment in all later card traces.
struct Rotated {
    OrderTest &m;
    int next[65][83], where[65][83], back[65][83];
    unsigned excluded[83]{},used=0;
    int bound[83], last[83]{}, readers[64], activity=0;
    Wide bank=0,unsafe=0;
    Rotated(OrderTest &t):m(t) {
        memset(bound,-1,sizeof bound);
        for(int z=0;z<m.n;++z) {
            next[m.len][z]=m.len;
            where[0][z]=back[0][z]=z;
            for(int j=1;j<=m.len;++j) {
                where[j][z]=m.step[where[j-1][z]];
                back[j][z]=m.s[back[j-1][z]];
            }
            for(int j=m.len-1;j>=0;--j)
                next[j][z]=m.move[where[j+1][z]]<0?next[j+1][z]:j;
        }
    }
    void trace(int v,int t,int i,int z) {
        for(int j=next[i][z]; j<t; j=next[j+1][z]) {
            int r=readers[j],pos=where[j+1][z],p=m.move[pos];
            unsigned mask=1u<<p;
            if (bound[r]<0) {
                if ((used|excluded[r])&mask) continue;
                int landing=m.step[r];
                if(m.move[landing]==p) landing=m.flip[landing];
                if(bank&bit(landing)) continue;
                // The binding persists even when that letter recurs
                // before this t or in a later part of the prefix.
                if (activity==m.k) {m.omitted(v); continue;}
                Wide before=unsafe;
                unsafe|=bit(landing);
                bound[r]=p; used|=mask; ++activity;
                trace(v,t,j+1,back[j+1][m.flip[pos]]);
                --activity; used^=mask; bound[r]=-1; unsafe=before;
                excluded[r]|=mask;
                trace(v,t,j+1,z);
                excluded[r]^=mask;
                return;
            }
            if(bound[r]==p) z=back[j+1][m.flip[pos]];
        }
        m.progress(t);
        int r=where[t][z], prior=last[r];
        if(!prior && ((unsafe&bit(r)) || m.s[r]==r ||
                     (bank&(bit(m.s[r])|bit(m.step[r]))))) return;
        int w=m.trie.edge(v,prior?t+1-prior:0);
        if (!w) return;
        readers[t]=r;
        last[r]=t+1;
        bank|=bit(r);
        if (t+1<m.len) trace(w,t+1,0,m.start[m.wire[t+1]]);
        else if (transfer(m.n,m.a,m.s,bank,unsafe)) m.accept(w);
        last[r]=prior;
        if(!prior) bank^=bit(r);
    }
};

// Independent literal steps. Each pair has at most one owner, with
// a set of readers which cannot own it. When a new reader is added,
// check all existing readers' landings against that reader.
struct Owners {
    OrderTest &m;
    int owner[30], contract[83], path[64], active=0, count=0, sites[30];
    Wide cannot[30]{};
    Owners(OrderTest &t):m(t) {
        memset(owner,-1,sizeof owner); memset(contract,-1,sizeof contract);
    }
    int land(int r,int p) {
        int z=m.step[r];
        if(p>=0 && m.move[z]==p) return m.flip[z];
        return z;
    }
    bool legal(int r,int p) {
        int z=land(r,p);
        for(int i=0;i<count;++i) if(sites[i]==z) return false;
        return true;
    }
    void walk(int v,int t,int j,int pos) {
        for (;j<t;++j) {
            pos=m.step[pos];
            int p=m.move[pos], r=path[j];
            if(p<0) continue;
            if(owner[p]==r) pos=m.flip[pos];
            else if(owner[p]<0 && contract[r]<0 &&
                    !(cannot[p]&bit(r)) && legal(r,p)) {
                if(active==m.k) { m.omitted(v); continue; }
                cannot[p]|=bit(r);
                walk(v,t,j+1,pos);
                cannot[p]^=bit(r);
                ++active; owner[p]=r; contract[r]=p;
                walk(v,t,j+1,m.flip[pos]);
                --active; owner[p]=contract[r]=-1;
                return;
            }
        }
        m.progress(t);
        int gap=0;
        for(int i=t-1;i>=0;--i) if(path[i]==pos){ gap=t-i; break; }
        int w=m.trie.edge(v,gap);
        if(!w) return;
        if(!gap) {
            if(count==m.a || m.s[pos]==pos) return;
            for(int i=0;i<count;++i) {
                int r=sites[i];
                if(m.s[pos]==r || m.s[r]==pos || land(r,contract[r])==pos) return;
            }
            sites[count++]=pos;
        }
        path[t]=pos;
        if(t+1<m.len) walk(w,t+1,0,m.start[m.wire[t+1]]);
        else {
            Wide forced=0, forbidden=0;
            for(int i=0;i<count;++i) {
                int r=sites[i];
                forced|=bit(r);
                if(contract[r]>=0) forbidden|=bit(land(r,contract[r]));
            }
            if(components(m.n,m.a,m.s,forced,forbidden)) m.accept(w);
        }
        if(!gap) --count;
    }
};

extern "C" Trie *make_index(const Byte *text,int n,const int *starts,int count,int len) {
    Text book(text,text+n);
    Trie *t=new Trie(Text(),0,len);
    t->link.resize(n,-1);
    t->nodes.reserve(size_t(len)*count+1);
    for(int i=0;i<count;++i) t->add(book,starts[i]);
    return t;
}
extern "C" void drop_index(Trie *t) { delete t; }
extern "C" int arbitrary(Trie *t,const Byte *q,const Byte *w,int k,int e,
                         uint64_t *res,Byte *hits,double seconds) {
    OrderTest m(*t,q,w,k,res,hits,seconds);
    try {
        if(e) Owners(m).walk(0,0,0,m.start[w[0]]);
        else Rotated(m).trace(0,0,0,m.start[w[0]]);
        return 1;
    } catch (int) {return 0;}
}
