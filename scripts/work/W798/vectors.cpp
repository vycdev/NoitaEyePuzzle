// Practice only. Exact number of legal switch vectors on seen letters,
// first with free readers, then with the true full placement.
#include "search.cpp"
struct Total {
    long long all=0, pinned=0;
    unsigned any=0, every=~0u;
    void add(long long n,long long m,unsigned yes,unsigned flexible) {
        all+=n;
        pinned+=m;
        any|=yes|flexible;
        every&=yes;
    }
};

struct Practice : Job {
    const Byte *slots;
    Wide actual=0;
    Total &total;
    Practice(const Job &j,const Byte *r,Total &result):Job(j),slots(r),total(result) {
        for(int i=0;i<p.a;++i) actual|=bit(r[i]);
    }
};

// Physical implementation. Unresolved decisions at a leaf never changed
// any later printed card. Count their full subcube except for constraints
// on the landing of the just-printed card.
struct Partial : Practice {
    using Practice::Practice;
    struct Record {
        int8_t read[30];
        unsigned yes=0,known=0;
        Wide readers=0,ban=0;
        Record(){memset(read,-1,sizeof read);}
    };
    void finish(Record &r) {
        bool fixed=!(actual&r.ban);
        unsigned free=0;
        for(int a=0;a<p.a;++a) if(r.read[a]>=0) {
            if(slots[a]!=r.read[a]) fixed=false;
            if (!(r.known>>a&1)) free|=1u<<a;
        }
        // Only a switch whose own print lands on an endpoint can add
        // a new exclusion. All others can change independently.
        unsigned special=0;
        for(unsigned q=free;q;q&=q-1) {
            int a=__builtin_ctz(q), d=p.dest[r.read[a]];
            if(d==p.lo[a] || d==p.hi[a]) special|=1u<<a;
        }
        unsigned ordinary=free^special;
        long long mult=1LL<<__builtin_popcount(ordinary);
        for(unsigned u=special;;u=(u-1)&special) {
            Wide ban=r.ban;
            for(unsigned q=u;q;q&=q-1) {
                int a=__builtin_ctz(q);
                ban|=bit(p.exchange(a,p.dest[r.read[a]]));
            }
            if(transfer(p.n,p.a,p.s,r.readers,ban))
                total.add(mult,fixed && !(actual&ban)?mult:0,r.yes|u,ordinary);
            if(!u) break;
        }
    }
    void run(int h,int t,Deck deck,Record r) {
        if(!t) copy_n(p.b,p.n,deck.begin());
        for(;t<len[h];++t) {
            int c=text[h][t], z=find(deck.begin(),deck.begin()+p.n,p.w[h][t])-deck.begin();
            if(r.read[c]==-1) {
                if(z==p.s[z] || (r.ban&bit(z)) ||
                   (r.readers&(bit(z)|bit(p.dest[z])|bit(p.s[z])))) return;
                r.read[c]=z;
                r.readers|=bit(z);
            } else if(r.read[c]!=z) return;
            if(t+1==len[h]) break;
            Deck copy=deck;
            for(int j=0;j<p.n;++j) deck[j]=copy[p.s[j]];
            int l=p.lo[c], b=p.hi[c];
            unsigned mark=1u<<c;
            if(!(r.known&mark)) {
                if (!memchr(p.w[h]+t+1,deck[l],len[h]-1-t) &&
                    !memchr(p.w[h]+t+1,deck[b],len[h]-1-t)) continue;
                r.known|=mark;
                Wide forbidden=bit(p.exchange(c,p.dest[z]));
                if(!(forbidden&r.readers)) {
                    Record child=r;
                    child.yes|=mark;
                    child.ban|=forbidden;
                    Deck changed=deck;
                    swap(changed[l],changed[b]);
                    run(h,t+1,changed,child);
                }
            } else if (r.yes&mark) swap(deck[l],deck[b]);
        }
        if(!h) run(1,0,{},r);
        else finish(r);
    }
};

// Branch on both switch values at first use, even on the last letter.
// Force the reader by an inverse trajectory. At a leaf count one iff
// all remaining readers fit in the unblocked runs of the cycles.
struct Early : Practice {
    using Practice::Practice;
    int assigned[30];
    bool capacity(Wide removed,int needed) const {
        if(!needed) return true;
        Wide seen=0;
        for(int j=0;j<p.n;++j) if(!(seen&bit(j))) {
            int i=j,m=0,cut=-1;
            do {
                seen|=bit(i);
                if(removed&bit(i)) cut=i;
                ++m;
                i=p.s[i];
            } while(i!=j);
            if(cut<0) needed-=m/2;
            else {
                bool prev=false;
                for(i=p.s[cut];i!=cut;i=p.s[i]) {
                    prev=!prev && !(removed&bit(i));
                    if(prev) --needed;
                }
            }
            if(needed<=0) return true;
        }
        return false;
    }
    void walk(int k,unsigned on,Wide used,Wide out,int needed,bool equal) {
        for(;k<len[0]+len[1];++k) {
            int h=k>=len[0], t=k-len[0]*h;
            int c=text[h][t], r=p.start[p.w[h][t]];
            for(int j=0;j<t;++j) {
                r=p.dest[r];
                int a=text[h][j];
                if(on>>a&1) r=p.exchange(a,r);
            }
            if(assigned[c]>=0) {
                if(assigned[c]!=r) return;
                continue;
            }
            if(p.s[r]==r || (out&bit(r))) return;
            assigned[c]=r;
            equal=equal && (slots[c]==r);
            used|=bit(r);
            out|=bit(r)|bit(p.s[r])|bit(p.dest[r]);
            --needed;
            walk(k+1,on,used,out,needed,equal);
            int after=p.exchange(c,p.dest[r]);
            if(!(used&bit(after)))
                walk(k+1,on|(1u<<c),used,out|bit(after),needed,equal && !(actual&bit(after)));
            assigned[c]=-1;
            return;
        }
        if(equal || capacity(out,needed)) total.add(1,equal,on,0);
    }
};

extern "C" void vectors(const Byte *spec,const Byte *x,const Byte *y,int u,int v,
                        const Byte *actual,int e,long long *out) {
    Problem p(spec);
    Job j{p,{x,y},{u,v}};
    Total total;
    if(e) {
        Early b(j,actual,total);
        fill_n(b.assigned,p.a,-1);
        b.walk(0,0,0,0,p.a,true);
    } else {
        Partial b(j,actual,total);
        b.run(0,0,{},{});
    }
    assert(total.all>=total.pinned && total.pinned>=1);
    out[0]=total.all;
    out[1]=total.pinned;
    out[2]=total.any;
    out[3]=total.every;
}
