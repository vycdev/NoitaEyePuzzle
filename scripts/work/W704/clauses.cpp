// Static ordering. A clause forbids selected x,y under equal deletion
// inputs when the difference of two prefix counts evaluates to zero.
#include <vector>
#include <array>
#include <string>
#include <iostream>
#include <algorithm>
#include <cassert>
using namespace std;
using U=__uint128_t;
inline U bit(int i){return U(1)<<i;}
inline int high(U v) {return v>>64?127-__builtin_clzll(v>>64):63-__builtin_clzll(v);}
inline int pop(U b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
string dec(U v) {
    string s;
    do {s.push_back('0'+v%10);v/=10;} while(v);
    reverse(s.begin(),s.end());
    return s;
}
struct Event {int card,pred,panel;array<int,83> coeff;};
struct Clause {
    U required,absent,plus,minus;
    int a,b;
};
struct Search {
    int n,m,p,mode;
    long limit,calls=0,tests=0;
    bool limited=false;
    vector<vector<int>> wire;
    vector<Event> ev;
    array<vector<Clause>,83> checks;
    array<long,84> hist{};
    U mass=0;
    long num=0;

    void build() {
        wire.resize(m);
        for(auto& row:wire) {
            int k;cin>>k;
            row.resize(k);
            for(int& v:row) cin>>v;
        }
        array<int,84> rank;
        rank.fill(-1);
        int next=0;
        for(int i=0;;i++) {
            bool end=true;
            for(int r=m-1;r>=0;--r) if(i<int(wire[r].size())) {
                end=false;
                int x=wire[r][i];
                if(rank[x]<0) rank[x]=next++;
            }
            if(end) break;
        }
        for(int x=0;x<n;x++) if(rank[x]<0) rank[x]=next++;
        assert(next==n);
        for(int r=0;r<m;r++) {
            Event e{};
            e.panel=r;
            e.pred=p<0?n:rank[p];
            for(int x:wire[r]) {
                e.card=rank[x];
                ev.push_back(e);
                e.pred=e.card;
                ++e.coeff[e.card];
            }
        }
        for(int i=0;i<int(ev.size());i++) {
            auto& a=ev[i];
            if(mode && a.pred==a.card) {
                // A disallows emission of the deleted label.
                checks[a.card].push_back({bit(a.card),0,0,0,i,i});
                ++num;
            }
            for(int j=0;j<i;j++) {
                auto& b=ev[j];
                if(a.panel==b.panel || a.card==b.card) continue;
                U in=bit(a.card)|bit(b.card);
                U out=(a.pred==b.pred && mode)?0:(bit(a.pred)|bit(b.pred)) & (bit(n)-1);
                if(in&out) continue;
                U plus=0,minus=0;
                bool unit=true;
                for(int x=0;x<n;x++) {
                    int d=a.coeff[x]-b.coeff[x];
                    if(d>0) plus|=bit(x);
                    if(d<0) minus|=bit(x);
                    if(d>1||d< -1) unit=false;
                }
                int level=high(in|out|plus|minus);
                checks[level].push_back({in,out,plus,minus,unit?-1:i,j});
                ++num;
            }
        }
        for(auto& list:checks) {
            stable_sort(list.begin(),list.end(),[](auto& a,auto& b){
                return pop(a.plus|a.minus)<pop(b.plus|b.minus);
            });
        }
    }

    bool rejects(const Clause& c,U selected) {
        if((selected&c.required)!=c.required || (selected&c.absent)) return false;
        U a=c.plus&selected,b=c.minus&selected;
        if(!a || !b) return a==b;
        if(c.a<0) return pop(a)==pop(b);
        int sum=0;
        U v=a|b;
        while(v) {
            int i=high(v);
            sum+=ev[c.a].coeff[i]-ev[c.b].coeff[i];
            v^=bit(i);
        }
        return sum==0;
    }
    void visit(int depth,U selected) {
        if(calls==limit) {limited=true;return;}
        ++calls;
        if(depth) for(const auto& c:checks[depth-1]) {
            ++tests;
            if(rejects(c,selected)) {
                mass+=bit(n-depth);
                return;
            }
        }
        if(depth==n) {
            ++mass;
            hist[pop(selected)]++;
        } else {
            visit(depth+1,selected);
            if(!limited) visit(depth+1,selected|bit(depth));
        }
    }
    void run() {
        build();
        visit(0,0);
        if(!limited) assert(mass==bit(n));
        cout<<limited<<" "<<calls<<" "<<num<<" "<<tests<<" "<<dec(mass);
        for(int i=0;i<=n;i++) cout<<" "<<hist[i];
        cout<<endl;
    }
};
int main(){
    while(true) {
        Search s;
        if(!(cin>>s.n>>s.m>>s.p>>s.limit>>s.mode)) return 0;
        s.run();
    }
}
