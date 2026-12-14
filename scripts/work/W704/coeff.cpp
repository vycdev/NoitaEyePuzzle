// Count-difference search. Each recursive call tests a completed subset
// and partitions all remaining extensions by their first repair.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <string>
using namespace std;
using U=__uint128_t;
inline int pop(U b) {return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
inline int low(U b) {return (uint64_t)b?__builtin_ctzll(b):64+__builtin_ctzll(b>>64);}
inline string digits(U x) {
    string s;
    do {s.push_back('0'+x%10);x/=10;} while(x);
    reverse(s.begin(),s.end());
    return s;
}
struct E {
    int x,prev;
    array<int,83> count;
};
struct Proof {
    long limit=50000000,nodes=0,dead=0,same=0;
    int n,m,p,mode;
    bool limited=false;
    vector<vector<int>> panels;
    vector<E> events;
    vector<U> cache;
    array<long,84> freq{},strict{};
    U mass=0,by_same=0;
    // key encodes both visit and actual deletion; validity timestamps
    // are unique per inspected subset.
    vector<long> stamp;
    vector<int> first;
    U bit(int i) const {return U(1)<<i;}
    void read() {
        panels.resize(m);
        vector<int> rank(n,-1);
        for(auto& row:panels) {
            int length;cin>>length;
            row.resize(length);
            for(int& x:row) cin>>x;
        }
        int next=0;
        for(int i=0;;i++) {
            bool done=true;
            for(auto& row:panels) if(i<int(row.size())) {
                done=false;
                if(rank[row[i]]<0) rank[row[i]]=next++;
            }
            if(done) break;
        }
        for(int& z:rank) if(z<0) z=next++;
        assert(next==n);
        for(auto& row:panels) {
            E e{};
            e.prev=p<0?n:rank[p];
            for(int& x:row) {
                e.x=rank[x];
                x=int(events.size());
                events.push_back(e);
                e.count[e.x]++;
                e.prev=e.x;
            }
        }
        cache.resize(events.size()*events.size());
        stamp.resize((n+1)*(events.size()+1));
        first.resize(stamp.size());
    }
    U change(int i,int j) {
        auto& msk=cache[i*events.size()+j];
        if(!msk) {
            auto& a=events[i];auto& b=events[j];
            if(a.prev!=b.prev || !mode) msk=bit(a.prev)|bit(b.prev);
            for(int x=0;x<n;x++) if(a.count[x]!=b.count[x]) msk|=bit(x);
            msk|=bit(n);
        }
        return msk;
    }
    bool exact(U g) const {
        vector<int> table(stamp.size(),-1);
        for(auto& row:panels) {
            int j=0;
            for(int id:row) {
                auto& e=events[id];
                if(!(g&bit(e.x))) continue;
                if(e.x==e.prev) return false;
                int key=j++*(n+1)+((g&bit(e.prev))?e.prev:n);
                if(table[key]!=-1 && table[key]!=e.x) return false;
                table[key]=e.x;
            }
        }
        return true;
    }
    void prove(U g,U free) {
        if(nodes>=limit) {limited=true;return;}
        ++nodes;
        int best=n+1;
        U options=free;
        bool identical=false;
        for(auto& row:panels) {
            int j=0;
            for(int id:row) {
                auto& e=events[id];
                if(!(g&bit(e.x))) continue;
                int removed=(g&bit(e.prev))?e.prev:n;
                if(mode && e.x==e.prev) {
                    options=0;best=0;
                    break;
                }
                int key=j++*(n+1)+removed;
                if(!mode && removed!=n) continue;
                if(stamp[key]!=nodes) {
                    stamp[key]=nodes;
                    first[key]=id;
                } else if(events[first[key]].x!=e.x) {
                    U repair=change(id,first[key])&free;
                    int width=pop(repair);
                    if(width<best) {
                        identical=e.prev==events[first[key]].prev && e.prev!=n;
                        best=width;
                        options=repair;
                        if(!width) break;
                    }
                }
            }
            if(!best) break;
        }
        U chunk=bit(pop(free^options));
        mass+=chunk;
        if(best>n) {
            freq[pop(g)]++;
            if(mode||exact(g)) strict[pop(g)]++;
        } else {
            if(!best) ++dead;
            if(identical) {++same;by_same+=chunk;}
        }
        while(options&&!limited) {
            U b=options&(-options);
            free^=b;
            options^=b;
            prove(g|b,free);
        }
    }
    void run() {
        read();
        prove(0,bit(n)-1);
        if(!limited) assert(mass==bit(n));
        cout<<limited<<" "<<nodes<<" "<<dead<<" "<<digits(mass)<<" "<<same<<" "<<digits(by_same);
        for(int i=0;i<=n;++i) cout<<" "<<freq[i]<<" "<<strict[i];
        cout<<endl;
    }
};
int main(){
    while(true) {
        Proof s;
        if(!(cin>>s.n>>s.m>>s.p>>s.limit>>s.mode)) return 0;
        s.run();
    }
}
