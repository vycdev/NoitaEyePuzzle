// B restricted to a stated maximum cardinality. A run starts on a
// nondeletion visit. At the same visit index the run starts must agree.
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <chrono>
#include <string>
using namespace std;
using U=__uint128_t;
inline U bit(int i){return U(1)<<i;}
inline int low(U v){return (uint64_t)v?__builtin_ctzll(v):64+__builtin_ctzll(v>>64);}
inline int pop(U b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
string display(U v) {
    string s;
    do {s.push_back('0'+v%10);v/=10;} while(v);
    reverse(s.begin(),s.end());
    return s;
}
U choose[84][84];
using Clock=chrono::steady_clock;
struct Prefix {
    array<int,9> cursor{},time{};
};
struct Frontier {
    U x,choices;
    bool last,needed;
    int index;
};
struct Search {
    int m,n,p,bound,reverse;
    long limit,calls=0,forced=0,prunes=0;
    vector<vector<U>> wire;
    U all;
    array<U,256> required{};
    int changes[256],used=0;
    array<U,84> freq{};
    U mass=0;
    bool capped=false;
    Clock::time_point deadline;

    void search(Prefix h,U yes,U free) {
        if(calls>=limit || (!(calls%65536) && Clock::now()>deadline)) {
            capped=true;
            return;
        }
        ++calls;
        int original=used;
        int count=pop(yes);
        int room=bound-count;
        int left=pop(free);
        U total=room<0?0:choose[left][min(left,room)];
        if(!total) return;
        U surviving=total;
        int pivot=-1;
        while(true) {
            U in=0,out=0;
            Frontier f[9];
            int a=0,depth=100000;
            pivot=-1;
            for(int r=0;r<m;r++) {
                const auto& row=wire[r];
                int& j=h.cursor[r];
                int& t=h.time[r];
                bool last=(j?row[j-1]:(p<0?0:bit(p)))&yes;
                for(;j<int(row.size()) && !(row[j]&free);j++) {
                    if(row[j]&yes) {
                        if(!last) {
                            if(!required[t]) {
                                required[t]=row[j];
                                changes[used++]=t;
                            } else if(required[t]!=row[j]) goto reject;
                        }
                        ++t;
                        last=true;
                    } else last=false;
                }
                if(j==int(row.size())) continue;
                if(t<depth) {
                    depth=t;
                    pivot=low(row[j]);
                }
                U options=0;
                bool must=false;
                for(size_t k=j;k<row.size();k++) {
                    options|=row[k];
                    if(row[k]&yes) {must=true;break;}
                }
                f[a++]={row[j],options&(free|yes),last,must,t};
            }
            if(pivot<0) {
                int k=pop(yes);
                int remaining=pop(free);
                for(int d=0;d<=min(remaining,bound-k);d++) {
                    U value=choose[remaining][d]-(d?choose[remaining][d-1]:0);
                    freq[k+d]+=value;
                }
                mass+=total;
                break;
            }
            for(int i=0;i<a;i++) {
                auto& w=f[i];
                U allowed=required[w.index]?required[w.index]:all;
                for(int j=0;j<a;j++) if(f[j].index==w.index && !f[j].last && f[j].needed)
                    allowed&=f[j].choices;
                if(!allowed) goto reject;
                if(!w.last) {
                    if(!(allowed&w.x)) out|=w.x;
                    if(w.needed && !(w.choices&allowed&~w.x)) in|=w.x;
                } else if(w.needed && !(w.choices&allowed&~w.x)) in|=w.x;
            }
            if(in&out) goto reject;
            if(!(in|out)) {
                if(!room) out=free;
                else break;
            }
            forced+=pop(in|out);
            yes|=in;free^=in|out;
            room=bound-pop(yes);
            if(room<0) goto reject;
            left=pop(free);
            surviving=choose[left][min(left,room)];
        }
        if(pivot>=0) {
            mass+=total-surviving;
            U x=bit(pivot);
            search(h,yes,free^x);
            if(!capped) search(h,yes|x,free^x);
        }
        while(used>original) required[changes[--used]]=0;
        return;
        reject:
        prunes++;
        mass+=total;
        while(used>original) required[changes[--used]]=0;
    }
    void run() {
        deadline=Clock::now()+chrono::seconds(600);
        wire.resize(m);
        for(auto& row:wire) {
            int k;cin>>k;
            assert(k<256);
            row.resize(k);
            for(auto& v:row) {int x;cin>>x;v=bit(x);}
        }
        if(reverse) std::reverse(wire.begin(),wire.end());
        all=bit(n)-1;
        if(p<0) search({},0,all);
        else {
            search({},0,all^bit(p));
            if(!capped) search({},bit(p),all^bit(p));
        }
        if(!capped) assert(mass==choose[n][bound]);
        cout<<capped<<" "<<calls<<" "<<forced<<" "<<prunes<<" "<<display(mass);
        for(int k=0;k<=bound;k++) cout<<" "<<display(freq[k]);
        cout<<endl;
    }
};
int main(){
    for(int i=0;i<=83;++i) {
        choose[i][i]=choose[i][0]=1;
        for(int j=1;j<i;j++) choose[i][j]=choose[i-1][j-1]+choose[i-1][j];
    }
    for(int i=0;i<=83;i++) for(int j=1;j<=i;j++) choose[i][j]+=choose[i][j-1];
    while(true) {
        Search s;
        if(!(cin>>s.n>>s.m>>s.p>>s.limit>>s.bound>>s.reverse)) return 0;
        assert(s.m<=9 && s.bound<=s.n);
        s.run();
    }
}
