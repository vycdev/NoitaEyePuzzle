#include "tapes.hpp"
#define main unused_origins_main
#include "../W704/origins.cpp"
#undef main

constexpr int P=2147483647;
struct Outcome {
    int error=-1, rejects=0, longest=0;
    bool operator==(const Outcome& b) const {
        return error==b.error && rejects==b.rejects && longest==b.longest;
    }
};

// Exact Park-Miller under the supplied reset. Compare by projected visits.
Outcome forward(const Packet& rows,int prev,const Row& pool,Group g,
                int state,int off,int budget) {
    Outcome a;
    int k=int(pool.size());
    if(off) for(int i=0;i<pool[0];++i) state=16807LL*state%P;
    int flat=0;
    for(const Row& r:rows) {
        int s=state;
        for(int j=0;j<int(r.size());++j) {
            int x=r[j];
            if(!has(g,x)) continue;
            int b=j?r[j-1]:prev;
            if(x==b) {a.error=flat+j;return a;}
            int d=0;
            while(true) {
                if(d==budget) {a.error=-2;return a;}
                s=16807LL*s%P;
                ++d;
                a.longest=max(a.longest,d);
                int y=pool[((k-1LL)*s+P/2)/P];
                if(y==b) {++a.rejects;continue;}
                if(y!=x) {a.error=flat+j;return a;}
                break;
            }
        }
        flat+=int(r.size());
    }
    return a;
}

// Independent projection by sorted occurrence lists, using raw Schrage
// states and remainder rounding from W704/origins.cpp via weights.cpp.
struct Occ {
    int row,label,bar;
};
struct Index {
    array<Row,83> where;
    vector<Occ> all;
    Row visits;
    Index(const Packet& rows,int prev) {
        for(int i=0;i<int(rows.size());i++) {
            int p=prev;
            for(int x:rows[i]) {
                where[x].push_back(int(all.size()));
                all.push_back({i,x,p});
                p=x;
            }
        }
    }
    void merge(const Row& group) {
        visits.clear();
        for(int x:group) visits.insert(visits.end(),where[x].begin(),where[x].end());
        sort(visits.begin(),visits.end());
    }
    Outcome replay(const Row& group,int seed,int off,int limit) {
        Outcome b;
        int panel=-1,s=0;
        if(off) for(int j=0;j<group.front();++j) seed=step(seed);
        for(int pos:visits) {
            auto [i,x,y]=all[pos];
            if(panel!=i) {s=seed;panel=i;}
            if(x==y) {b.error=pos;break;}
            int count=0,z;
            do {
                if(count>=limit) {b.error=-2;return b;}
                s=step(s);
                z=group[draw(s,int(group.size()))];
                ++count;
                b.longest=max(b.longest,count);
                b.rejects+=(z==y);
            } while(z==y);
            if(x!=z) {b.error=pos;break;}
        }
        return b;
    }
};

struct Hist {
    array<long,84> pass{};
    Row failures;
    long caps=0,retries=0;
    int most=0;
    void put(int k,Outcome b) {
        if(b.error==-2) ++caps;
        else if(b.error==-1) ++pass[k];
        else ++failures.at(b.error);
        most=max(most,b.longest);
        retries+=b.rejects;
    }
    void show(int n) const {
        cout<<caps<<" "<<most<<" "<<retries;
        for(int i=1;i<=n;++i) cout<<" "<<pass[i];
        for(int f:failures) cout<<" "<<f;
        cout<<"\n";
    }
};

struct Census {
    Packet rows;
    int n,prev,seed,budget;
    Product product;
    Languages regex;
    Index index;
    array<Hist,2> counts;
    array<long,84> freePass{};
    long checks=0;
    bool probe=false, requireFree=false;
    Census(const Packet& r,int a,int b,int c,int d):rows(r),n(a),prev(b),seed(c),budget(d),index(r,b) {
        for(auto& h:counts) h.failures.resize(index.all.size());
    }
    void test(Group g) {
        Row pool;
        for(Group z=g;z;z&=z-1) pool.push_back(least(z));
        ++checks;
        int k=int(pool.size());
        product.project(rows,prev,g);
        bool ok=product.check();
        assert(ok==regex.test(rows,prev,g,bit(n)-1));
        assert(ok || !requireFree);
        freePass[k]+=ok;
        if(probe) cout<<ok;
        index.merge(pool);
        for(int off:{0,1}) {
            Outcome a=forward(rows,prev,pool,g,seed,off,budget);
            Outcome b=index.replay(pool,seed,off,budget);
            assert(a==b && (ok || a.error!=-1));
            counts[off].put(k,a);
            if(probe) cout<<" "<<a.error<<" "<<a.rejects<<" "<<a.longest;
        }
        if(probe) cout<<"\n";
    }
    void small(Group g,int start,int remaining) {
        if(g) test(g);
        if(remaining) for(int i=start;i<n;i++) small(g|bit(i),i+1,remaining-1);
    }
    void show() const {
        cout<<checks;
        for(int i=1;i<=n;i++) cout<<" "<<freePass[i];
        cout<<"\n";
        for(auto& h:counts) h.show(n);
    }
};

#ifndef LIB734
// mode 0 = prefix search, 1 = run-language search, 2 = intervals,
// 3 = bounded subsets, 4 = explicit probes (decimal low and high halves).
int main() {
    ios::sync_with_stdio(false);
    int mode,n,m,p,s,hi,budget;
    long cap;
    while(cin>>mode>>n>>m>>p>>s>>hi>>cap>>budget) {
        assert(n>0 && n<=83 && m<=9 && m>=1 && hi<=n && p<n && s>0 && s<P);
        Packet rows(m);
        for(auto& r:rows) {
            int k;cin>>k;
            assert(k>=0 && k<65536);
            r.resize(k);
            for(auto& x:r) {cin>>x;assert(x>=0 && x<n);}
        }
        Census c(rows,n,p,s,budget);
        if(mode<2) {
            Prefix a;
            Ordered b;
            Totals& t=mode?b.out:a.out;
            t.high=hi;t.limit=cap;
            c.requireFree=true;
            t.accept=[&](Group g){c.test(g);};
            if(!mode) {
                a.n=n;a.m=m;a.prev=p;a.panels=rows;
                a.walk(n,0);
            } else {
                b.n=n;b.prev=p;b.rows=rows;
                b.solve();
            }
            t.show(n);
        } else if(mode==2) {
            for(int i=0;i<n;++i) for(int j=i+1;j<=n;++j) c.test(bit(j)-bit(i));
        } else if(mode==3) c.small(0,0,hi);
        else {
            assert(mode==4);
            c.probe=true;
            for(long i=0;i<cap;i++) {
                uint64_t lo,high;
                cin>>lo>>high;
                c.test((Group(high)<<64)|lo);
            }
        }
        if(!c.probe) c.show();
        cout.flush();
    }
}
#endif
