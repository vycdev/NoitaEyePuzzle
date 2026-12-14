// Mask-accelerated bounded Levenshtein checks. Each word must have a
// complete source alignment before it can enter the returned counts.
#define W696_LIBRARY
#include "edit.cpp"

// This switch is defined only for the separate free-spacing executable.
#ifdef W696_FREE_SPACES
constexpr bool free_spaces = true;
#else
constexpr bool free_spaces = false;
#endif

#ifdef W696_SPLICE
constexpr bool spliced=true;
#else
constexpr bool spliced=false;
#endif

struct Lexicon : Index {
    vector<Mask> sets;
    Lexicon(string x,int l):Index(x,l) {
        for(auto node:nodes) {
            Mask z=0;
            for(int j=node.start;j<node.end;++j) z|=1u<<edges[j].c;
            sets.push_back(z);
        }
    }
    inline Mask letters(int v) const {
        if(v>=0) return sets[v];
        int i=-1-v;
        return i==N ? 0u : (1u<<text[i]);
    }
    inline int next(int v,int c) const {
        if(v<0) return v-1;
        return edges[nodes[v].start+__builtin_popcount(sets[v]&((1u<<c)-1))].child;
    }
};

// Inverse position transport. Keep the unprocessed wire in its current
// coordinates. At the final edit, look one character ahead before doing
// the full transport. The last demanded action still belongs to t-1.
struct Front : Trace {
    const Lexicon& x;
    const Table& b;
    Deck pos[49]{}, inv[83]{};
    int rot[83][30]{};
    Front(const Lexicon& book,const Table& b,const string& ct,int e,const Cuts *seed=nullptr)
        :Trace(int(ct.size()),e), x(book), b(b) {
        if(seed) bound=*seed;
        for(int i=0;i<length;++i) pos[0][i]=find(b.deck.begin(),b.deck.begin()+b.m,U(ct[i]))-b.deck.begin();
        for(int s=0;s<b.m;++s) {
            for(int k=0;k<b.m;++k) inv[k][s]=(b.iq[s]+b.m-k)%b.m;
            for(int a=0;a<b.n;++a) rot[s][a]=(b.iq[s]+b.m-b.site[a])%b.m;
        }
        pos[1]=pos[0];
        int a=b.byslot[pos[0][0]];
        if(a>=0) advance(x.root,0,e,0,1u<<a);
    }
    inline Mask allowed(int prev,int slot) const {
        int k=bound[prev];
        return k<0?b.mask[prev][b.iq[slot]]:b.fixed[b.iq[slot]][k];
    }
    inline void emit(int v,int t,int e,int p,int c) {
        word[t]=c;
        if(!t) {
            if(!visit(1,e)) advance(v,1,e,c,allowed(c,pos[0][1]));
            return;
        }
        int prior=bound[p];
        int k=rot[pos[t][t]][c];
        bound[p]=k;
        if(!visit(t+1,e)) {
            const auto &move=inv[k];
            int ns=move[pos[t][t+1]];
            Mask ok=allowed(c,ns);
            Mask exact=x.letters(v);
            if(free_spaces) exact|=1u<<(b.n-1);
            if(ok && (e || (exact&ok))) {
                pos[t+1][t+1]=ns;
                for(int j=t+2;j<length;++j) pos[t+1][j]=move[pos[t][j]];
                advance(v,t+1,e,c,ok);
            }
        }
        bound[p]=prior;
    }
    void advance(int v,int t,int e,int p,Mask valid) {
        if(!valid) return;
        if(free_spaces) {
            Mask space=1u<<(b.n-1);
            if(valid&space) emit(v,t,e,p,b.n-1);
            valid&=~space;
            if(!valid) return;
        }
        Mask present=x.letters(v);
        for(Mask h=present&valid;h;h&=h-1) {
            int c=__builtin_ctz(h);
            emit(x.next(v,c),t,e,p,c);
        }
        if(!e) return;
        if(spliced) {
            // Spend one break after a nonempty prefix without resetting
            // the cut constraints, deck, or identity of the last reader.
            if(t && v!=x.root) advance(x.root,t,e-1,p,valid);
            return;
        }
        for(Mask h=valid;h;h&=h-1) emit(v,t,e-1,p,__builtin_ctz(h));
        Index::Edge tmp;
        for(auto [child,c]:x.children(v,tmp)) {
            // A leading deletion is redundant when every start is eligible.
            if(t) advance(child,t,e-1,p,valid);
            for(Mask h=valid&~(1u<<c);h;h&=h-1) emit(child,t,e-1,p,__builtin_ctz(h));
        }
    }
};

// Independently index the supplied actions by the card slot where each
// reader looks after that gather. Keep action ids and compose their actual
// inverses only on the next requested card, not on the whole wire.
struct Back : Trace {
    const Lexicon& x;
    const Table& b;
    Mask any[31][83]{};
    Mask used[83][83]{};
    int which[83][30]{},base[49]{},history[49]{},chosen[31]{};
    Back(const Lexicon& x,const Table& b,const string& ct,int e,const Cuts *seed=nullptr)
        :Trace(int(ct.size()),e),x(x),b(b) {
        for(int i=0;i<length;++i) {
            while(b.deck[base[i]]!=U(ct[i])) ++base[i];
        }
        fill(chosen,chosen+31,-1);
        if(seed) for(int r=0;r<b.n;++r) if((*seed)[r]>=0) {
            bound[r]=(*seed)[r];
            chosen[r]=b.id_of[bound[r]];
            assert(chosen[r]>=0 && b.dom[r][chosen[r]]);
        }
        for(int a=0;a<b.n;++a) {
            any[b.n][b.site[a]]|=1u<<a;
            for(int h=0;h<b.M;++h) {
                int s=b.action[h][b.site[a]];
                which[s][a]=h;
                used[h][s]=1u<<a;
                for(int p=0;p<b.n;++p) if(b.dom[p][h]) any[p][s]|=1u<<a;
            }
        }
        walk(x.root,0,e,b.n,base[0]);
    }
    void align(int v,int t,int e,int a,int slot) {
        if(spliced) {
            // Greedy segmentation. Only restart when continuation fails.
            if(x.letters(v)&(1u<<a)) walk(x.next(v,a),t+1,e,a,slot);
            else if(e && (x.letters(x.root)&(1u<<a)))
                walk(x.next(x.root,a),t+1,e-1,a,slot);
            return;
        }
        if(!e) {
            if(x.letters(v)&(1u<<a)) walk(x.next(v,a),t+1,0,a,slot);
            return;
        }
        walk(v,t+1,e-1,a,slot); // insertion
        Index::Edge tmp;
        for(auto [child,c]:x.children(v,tmp)) {
            walk(child,t+1,e-int(a!=c),a,slot);
            align(child,t,e-1,a,slot); // deletion before the emitted character
        }
    }
    void walk(int v,int t,int e,int p,int slot) {
        if(visit(t,e)) return;
        int old=chosen[p];
        Mask m=old<0?any[p][slot]:used[old][slot];
        if(!e) m&=x.letters(v)|(free_spaces ? (1u<<(b.n-1)) : 0u);
        if(!m) return;
        int next=base[t+1];
        for(int i=1;i<t;++i) next=b.backward[history[i]][next];
        for(;m;m&=m-1) {
            int a=__builtin_ctz(m);
            word[t]=a;
            int ns=next;
            if(t) {
                int h=which[slot][a];
                history[t]=chosen[p]=h;
                bound[p]=b.k_of[h];
                ns=b.backward[h][next];
            }
            if(free_spaces && a==b.n-1) walk(v,t+1,e,a,ns);
            else align(v,t,e,a,ns);
        }
        if(t) {
            chosen[p]=old;
            bound[p]=old<0?-1:b.k_of[old];
        }
    }
};

int distance_to_book(const string& w,const Index& x) {
    if(spliced) {
        vector<int> dp(w.size()+1,999);
        dp[0]=0;
        for(size_t i=0;i<w.size();++i) if(dp[i]<999)
            for(size_t j=i+1;j<=w.size();++j) {
                if(x.text.find(w.substr(i,j-i))==string::npos) break;
                dp[j]=min(dp[j],dp[i]+1);
            }
        return dp.back()-1;
    }
    vector<int> row(w.size()+1);
    iota(row.begin(),row.end(),0);
    int best=int(w.size());
    for(int i=0;i<x.N;++i) {
        int diag=0;
        for(size_t j=1;j<=w.size();++j) {
            int old=row[j];
            row[j]=min({old+1,row[j-1]+1,diag+int(w[j-1]!=x.text[i])});
            diag=old;
        }
        best=min(best,row.back());
    }
    return best;
}
void replay_hits(const Hits& hits,const Table& b,const Index& x,const string& ct) {
    for(auto &[w,o]:hits) {
        Deck d=b.deck;
        for(size_t t=0;t<w.size();++t) {
            int p=w[t];
            assert(d[b.site[p]]==U(ct[t]));
            if(t+1==w.size()) continue;
            int k=o.binding[p];
            assert(k>=0 && b.id_of[k]>=0 && b.dom[p][b.id_of[k]]);
            Deck tmp=d;
            for(int j=0;j<b.m;++j) d[j]=tmp[b.action[b.id_of[k]][j]];
        }
        string letters=w;
        if(free_spaces) letters.erase(remove(letters.begin(),letters.end(),char(b.n-1)),letters.end());
        assert(distance_to_book(letters,x)==o.cost);
    }
}

#ifndef W696_JOINT
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m,n,L,packets;
    while(cin>>m>>n>>L>>packets) {
        Lexicon x(unpack(),L);
        for(int i=0;i<packets;++i) {
            Table b{};
            b.m=m; b.n=n;
            int e;
            cin>>e>>b.safe>>b.M;
            read(b.deck,m);
            read(b.site,n);
            read(b.Q,m);
            for(int h=0;h<b.M;++h) read(b.action[h],m);
            b.init();
            Hits pool[2];
            for(int side=0;side<2;++side) {
                auto ct=unpack(),expected=unpack();
                assert(int(ct.size())+e<=L && ct.size()<=48);
                Front f(x,b,ct,e);
                Back p(x,b,ct,e);
                assert(f.hits==p.hits && f.best==p.best);
                if(U(expected[0])!=90) assert(f.hits.count(expected));
                replay_hits(f.hits,b,x,ct);
                cout<<f.best<<' '<<f.nodes<<' '<<p.nodes<<' '<<f.hits.size()<<' '<<fingerprint(f.hits)<<' ';
                if(spliced) {
                    array<int,3> counts{};
                    for(auto &entry:f.hits) ++counts.at(entry.second.cost);
                    for(auto c:counts) cout<<c<<' ';
                }
                pool[side].swap(f.hits);
            }
            Count checks=0, pairs=0;
            array<int,3> splitCounts{};
            int best=999;
            bool cap=false;
            for(auto &[u,a]:pool[0]) {
                for(auto &[v,c]:pool[1]) {
                    if(checks==2000000){cap=true;break;}
                    ++checks;
                    bool allowed=agree(a,c,n);
                    // Independent union-size criterion.
                    map<int,int> merged;
                    bool ok=true;
                    for(auto z:{a,c}) for(int r=0;r<n;++r) if(z.binding[r]>=0) {
                        auto w=merged.emplace(r,z.binding[r]);
                        if(w.first->second!=z.binding[r]) ok=false;
                    }
                    assert(ok==allowed);
                    if(allowed) {
                        if(spliced) ++splitCounts.at(max(a.cost,c.cost));
                        ++pairs;
                        best=min(best,a.cost+c.cost);
                    }
                }
                if(cap) break;
            }
            if(spliced) for(int z:splitCounts) cout<<z<<' ';
            cout<<checks<<' '<<pairs<<' '<<best<<' '<<cap<<'\n'<<flush;
        }
    }
}
#endif
