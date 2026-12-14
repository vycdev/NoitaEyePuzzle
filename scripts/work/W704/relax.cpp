// Visit number and identity of removed card are the only synchronized inputs.
// c++ -std=c++17 -O3 relax.cpp. Read framed packets from stdin.
#include <iostream>
#include <vector>
#include <array>
#include <set>
#include <algorithm>
#include <string>
#include <cassert>
using namespace std;
using Row=vector<int>;
using Big=__uint128_t;

string decimal(Big x) {
    string s;
    do {s.push_back(char('0'+x%10)); x/=10;} while(x);
    reverse(s.begin(),s.end());
    return s;
}

struct Search {
    bool bare=false;
    int second=0;
    set<Big>* collect=nullptr;
    int n,m,prev;
    vector<Row> panels;
    array<int,84> status{}; // -1 outside, 0 undecided, 1 member
    vector<array<long,84>> stamp;
    vector<array<int,84>> output;
    long calls=0,cap=0,prunes=0;
    Big mass=0;
    array<long,84> counts{};
    bool capped=false;
    // At most m determined prefixes. The rest can depend on unknown bits.
    int inspect() {
        if(prev>=0 && !status[prev]) return prev;
        int next=-1, shortest=1000000, first=1000000;
        int panel=0;
        for(auto& row:panels) {
            int base=((second>>panel++)&1)*int(stamp.size()/2);
            int v=0, last=(prev>=0 && status[prev]>0 ? prev : n);
            int i=0;
            for(int x:row) {
                if(!status[x]) {
                    if(v<shortest || (v==shortest && i<first)) {
                        shortest=v;
                        first=i;
                        next=x;
                    }
                    break;
                }
                if(status[x]>0) {
                    if((!bare || last==n) && (x==last || (stamp[v+base][last]==calls && output[v+base][last]!=x)))
                        return -2;
                    stamp[v+base][last]=calls;
                    output[v+base][last]=x;
                    ++v;
                    last=x;
                } else last=n;
                ++i;
            }
        }
        // Unobserved slots also need explicit enumeration for finite tests.
        if(next<0) for(int x=0;x<n;x++) if(!status[x]) return x;
        return next;
    }
    void visit(int left,int size) {
        if(calls==cap) {capped=true;return;}
        ++calls;
        int x=inspect();
        if(x==-2) {
            mass+=Big(1)<<left;
            ++prunes;
        } else if(x==-1) {
            assert(left==0);
            ++mass;
            ++counts[size];
            if(collect && size>=2) {
                Big g=0;
                for(int x=0;x<n;x++) if(status[x]>0) g|=Big(1)<<x;
                collect->insert(g);
                if(collect->size()>2000000) capped=true;
            }
        } else {
            for(int b:{-1,1}) {
                status[x]=b;
                visit(left-1,size+(b==1));
                if(capped) return;
            }
            status[x]=0;
        }
    }
    void solve() {
        size_t k=0;
        for(auto& row:panels) k=max(k,row.size());
        stamp.resize(2*k);
        output.resize(2*k);
        visit(n,0);
        if(!capped) assert(mass==Big(1)<<n);
    }
    void run() {
        panels.resize(m);
        size_t length=0;
        for(Row& row:panels) {
            int k;
            cin>>k;
            row.resize(k);
            for(int& x:row) cin>>x;
            length=max(length,row.size());
        }
        solve();
        cout<<capped<<" "<<calls<<" "<<prunes<<" "<<decimal(mass);
        for(int i=0;i<=n;++i) cout<<" "<<counts[i];
        cout<<endl;
    }
};

#ifndef PHASES
int main(int argc,char**) {
    while(true) {
        Search s;
        s.bare=(argc>1);
        if(!(cin>>s.n>>s.m>>s.prev>>s.cap)) return 0;
        assert(s.prev<s.n && s.n<=83);
        s.run();
    }
}
#endif
