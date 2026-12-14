// Simultaneous test of every split. Prefix projection compares each
// cross-panel pair at the moment its later visit becomes determined.
#include <vector>
#include <array>
#include <chrono>
#include <cassert>
#include <string>
#include <iostream>
using namespace std;
using Clock=chrono::steady_clock;
using U=__uint128_t;
inline U bit(int x){return U(1)<<x;}
inline int count(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
string display(U x) {
    string s;
    do {s.push_back('0'+x%10);x/=10;} while(x);
    return string(s.rbegin(),s.rend());
}
struct Live {
    U lo=~U(0),hi=~U(0);
    static U mask[9][9][2];
    bool conflict(int i,int j) {
        lo&=mask[i][j][0];hi&=mask[i][j][1];
        return lo|hi;
    }
};
U Live::mask[9][9][2];
struct Parity {
    int same[9],other[9]{};
    Parity(){for(int i=0;i<9;i++) same[i]=1<<i;}
    bool conflict(int i,int j) {
        if(same[i]>>j&1) return false;
        if(other[i]>>j&1) return true;
        int a=same[i]|other[j],b=same[j]|other[i];
        for(int w=a;w;w&=w-1) {int r=__builtin_ctz(w);same[r]=a;other[r]=b;}
        for(int w=b;w;w&=w-1) {int r=__builtin_ctz(w);same[r]=b;other[r]=a;}
        return true;
    }
};
struct Ptr {int at[9]{},v[9]{};};
template<class T>
struct Solver {
    int n,m,p;
    long limit,calls=0;
    int bound=83;
    bool capped=false;
    vector<vector<int>> wire;
    int x[9][160],d[9][160];
    long sizes[84]{};
    U mass=0,labels=0;
    Clock::time_point deadline;

    void search(U selected,U free,Ptr pos,T graph) {
        if(calls==limit || (!(calls%65536)&& Clock::now()>deadline)) {
            capped=true;return;
        }
        ++calls;
        if(count(selected)>bound) {
            mass+=bit(count(free));
            return;
        }
        int fewest=300,decision=-1;
        for(int i=0;i<m;i++) {
            int& j=pos.at[i];int& t=pos.v[i];
            auto& row=wire[i];
            for(;j<int(row.size());j++) {
                int y=row[j];
                if(free&bit(y)) {
                    if(t<fewest) {fewest=t;decision=y;}
                    break;
                }
                if(!(selected&bit(y))) continue;
                int a=j?row[j-1]:p;
                if(a==y) goto fail;
                int del=a<0 || !(selected&bit(a))?-1:a;
                x[i][t]=y;d[i][t]=del;
                for(int r=0;r<m;r++) if(t<pos.v[r] && d[r][t]==del &&
                         x[r][t]!=y && !graph.conflict(i,r)) goto fail;
                ++t;
            }
        }
        if(decision<0 && free) {
            for(int i=0;i<n;i++) if(bit(i)&free) {decision=i;break;}
        }
        if(decision<0) {
            ++sizes[count(selected)];
            if(count(selected)>1) labels|=selected;
            ++mass;
        } else {
            U b=bit(decision);
            search(selected,free^b,pos,graph);
            if(!capped) search(selected|b,free^b,pos,graph);
        }
        return;
        fail:
        mass+=bit(count(free));
    }
    void run() {
        deadline=Clock::now()+chrono::seconds(600);
        wire.resize(m);
        for(auto& row:wire) {
            int z;cin>>z;assert(z<160);row.resize(z);
            for(auto& u:row) cin>>u;
        }
        U full=bit(n)-1;
        if(p<0) search(0,full,{},{});
        else {
            search(0,full^bit(p),{},{});
            if(!capped) search(bit(p),full^bit(p),{},{});
        }
        if(!capped) assert(mass==bit(n));
        cout<<capped<<" "<<calls<<" "<<display(mass)<<" "<<count(labels);
        for(int k=0;k<=n;k++) cout<<" "<<sizes[k];
        cout<<endl;
    }
};
int main(int argc,char** argv) {
    for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<256;k++) {
        int a=k<<1;
        if(((a>>i)^(a>>j))&1) Live::mask[i][j][k/128]|=bit(k%128);
    }
    while(true) {
        int n,m,p;
        long cap;
        if(!(cin>>n>>m>>p>>cap)) return 0;
        assert(m<=9);
        if(argc>1 && string(argv[1])=="parity") {
            Solver<Parity> s;
            s.n=n;s.m=m;s.p=p;s.limit=cap;s.run();
        } else {
            Solver<Live> s;
            if(argc>1) s.bound=4;
            s.n=n;s.m=m;s.p=p;s.limit=cap;s.run();
        }
    }
}
