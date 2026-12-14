// Carry local PM through panel boundaries. Track two slot masks, and pins
// (slot to exact ordinal) on the observed portion of the included mask.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <string>
using namespace std;
using U=__uint128_t;
inline U bit(int i){return U(1)<<i;}
inline int high(U v) {return v>>64?127-__builtin_clzll(v>>64):63-__builtin_clzll(v);}
inline int low(U v){return (uint64_t)v?__builtin_ctzll(v):64+__builtin_ctzll(v>>64);}
inline int pop(U b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
string dec(U v) {
    string s;
    do {s.push_back('0'+v%10);v/=10;} while(v);
    reverse(s.begin(),s.end());
    return s;
}
U choose[84][84];

struct Search {
    bool mixed=false, origins=false,reset_only=false;
    vector<bool> first;
    int n,m,p,seed,offset,skip,lo,hi,k;
    long limit,calls=0;
    bool limited=false;
    vector<int> obs,prev;
    vector<array<int,2>> draws;
    int rank[85]{};
    U count=0;
    // Store slot i as bit i+1. Pins 0 and n+1 are sentinels.
    inline U between(int a,int b) const {return bit(b)-bit(a+1);}
    inline bool gap(int a,int b,U must,U may) const {
        int d=rank[b]-rank[a]-1;
        U mid=between(a,b);
        return d>=pop(must&mid) && d<=pop(may&mid);
    }
    void complete(U must,U may,U pins) {
        U mult=1;
        int a=0;
        while(a<=n) {
            int b=low(pins&-bit(a+1));
            U mid=between(a,b);
            int need=rank[b]-rank[a]-1-pop(must&mid);
            int free=pop((may^must)&mid);
            assert(0<=need && need<=free);
            mult*=choose[free][need];
            a=b;
        }
        count+=mult;
    }
    void go(int pos,int t,U must,U may,U pins) {
        if(++calls>limit) {limited=true;return;}
        for(;pos<int(obs.size());pos++) {
            int x=obs[pos];
            U bx=bit(x);
            if(!(may&bx)) continue;
            int y=prev[pos];
            bool removed=must&bit(y);
            if(removed && (x==y || k==1)) {
                if(must&bx) return;
            }
            int expected=draws[t][removed]+(removed && y<x);
            if(pins&bx) {
                if((removed && (x==y || k==1)) || rank[x]!=expected) return;
                t+=(!skip || k-removed>1);
                continue;
            }
            int a=high(pins&(bx-1)), b=low(pins&-bx);
            if(!(must&bx) && gap(a,b,must,may^bx)) {
                go(pos+1,t,must,may^bx,pins);
                if(limited) return;
            }
            if(removed && (x==y || k==1)) return;
            rank[x]=expected;
            if(!gap(a,x,must,may) || !gap(x,b,must,may)) return;
            must|=bx;
            pins|=bx;
            t+=(!skip || k-removed>1);
        }
        complete(must,may,pins);
    }
    // At most four distinct indices per most recent boundary.
    struct Phases {
        int t[36],size=0;
        void add(int v) {
            for(int i=0;i<size;i++) if(t[i]==v) return;
            assert(size<36);
            t[size++]=v;
        }
    };
    void follow(int pos,int start,Phases ts,U must,U may,U pins) {
        if(++calls>limit) {limited=true;return;}
        for(;pos<int(obs.size());pos++) {
            if(first[pos]) {
                if(reset_only) ts.size=0;
                ts.add(start);
                if(origins) {
                    ts.add(0);
                    if(offset==2) {ts.add(1);ts.add(start+1);}
                }
            }
            int x=obs[pos],y=prev[pos];
            U bx=bit(x);
            if(!(may&bx)) continue;
            bool del=must&bit(y);
            int inc=(!skip || k-del>1);
            if(pins&bx) {
                if(del && (x==y || k==1)) return;
                int count=0;
                for(int l=0;l<ts.size;l++) {
                    int t=ts.t[l];
                    if(draws[t][del]+(del && y<x)==rank[x]) ts.t[count++]=t+inc;
                }
                if(!count) return;
                ts.size=count;
                continue;
            }
            int a=high(pins&(bx-1)), b=low(pins&-bx);
            if(!(must&bx) && gap(a,b,must,may^bx)) {
                follow(pos+1,start,ts,must,may^bx,pins);
                if(limited) return;
            }
            if(del && (x==y || k==1)) return;
            uint64_t used=0;
            for(int l=0;l<ts.size;l++) if(!(used>>l&1)) {
                rank[x]=draws[ts.t[l]][del]+(del && y<x);
                if(!gap(a,x,must,may) || !gap(x,b,must,may)) continue;
                Phases child;
                for(int j=l;j<ts.size;j++) if(draws[ts.t[l]][del]==draws[ts.t[j]][del]) {
                    used|=1ULL<<j;
                    child.add(ts.t[j]+inc);
                }
                follow(pos+1,start,child,must|bx,may,pins|bx);
                if(limited) return;
            }
            return;
        }
        complete(must,may,pins);
    }
    void begin_search(int start,U must,U may,U pins) {
        if(mixed) {
            Phases ts;
            ts.add(start);
            follow(0,start,ts,must,may,pins);
        } else go(0,start,must,may,pins);
    }
    void init(int start,U must,U may,U pins) {
        if(!p || !(bit(p)&may) || (bit(p)&must)) {
            begin_search(start,must,may,pins);
            return;
        }
        for(int b:{0,1}) {
            U yes=must|(b?bit(p):0), maybe=may^(b?0:bit(p));
            int i=high(pins&(bit(p)-1)),j=low(pins&-bit(p));
            if(gap(i,j,yes,maybe)) begin_search(start,yes,maybe,pins);
            if(limited) return;
        }
    }
    void run() {
        p++;
        for(int i=0;i<m;i++) {
            int z,x,y=p;
            cin>>z;
            bool head=true;
            while(z--) {
                first.push_back(head);
                head=false;
                cin>>x;
                obs.push_back(++x);
                prev.push_back(y);
                y=x;
            }
        }
        assert(cin && n<=83);
        for(k=lo;k<=hi;k++) {
            count=calls=0;limited=false;
            draws.clear();
            long s=seed;
            for(int t=0;t<int(obs.size())+n+1;t++) {
                s=16807*s%2147483647;
                draws.push_back({int(((k-1)*s+1073741823)/2147483647),
                                 int(((k-2)*s+1073741823)/2147483647)});
            }
            rank[0]=-1;
            rank[n+1]=k;
            U ends=1|bit(n+1);
            if(offset) {
                for(int i=1;i<=n-k+1 && !limited;i++) {
                    rank[i]=0;
                    init(i-1,bit(i),bit(n+1)-bit(i),ends|bit(i));
                }
            } else init(0,0,bit(n+1)-2,ends);
            cout<<k<<" "<<limited<<" "<<min(calls,limit)<<" "<<dec(count)<<"\n";
        }
        cout.flush();
    }
};
int main(int argc,char** argv){
    for(int i=0;i<=83;++i) {
        choose[i][i]=choose[i][0]=1;
        for(int j=1;j<i;j++) choose[i][j]=choose[i-1][j-1]+choose[i-1][j];
    }
    while(true) {
        Search s;
        s.mixed=argc>1;
        s.origins=argc>1 && string(argv[1])=="origins";
        s.reset_only=argc>1 && string(argv[1])=="reset";
        if(!(cin>>s.n>>s.m>>s.p>>s.seed>>s.offset>>s.skip>>s.lo>>s.hi>>s.limit)) return 0;
        s.run();
    }
}
