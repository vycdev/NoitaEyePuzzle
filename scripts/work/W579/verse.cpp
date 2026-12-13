// Parallel panel tests using a bit for each accepting previous-distance pattern.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;

using Row = vector<int>;
int T, N;
vector<Row> readrows(int n) {
    vector<Row> v(n);
    for(auto &r:v) {
        int l; cin>>l; r.resize(l);
        for(int &x:r) cin>>x;
        assert(cin);
    }
    return v;
}

struct Best {
    int len=0, start=0, runo=0, offset=0;
    long long count=0;
    void see(int n,int t,int i,int j) {
        if(n<len) return;
        if(n>len) {
            len=n; start=t; runo=i; offset=j; count=0;
        }
        count++;
    }
    void dump() const {
        cout<<len<<" "<<count<<" "<<start<<" "<<runo<<" "<<offset<<"\n";
    }
};

int main() {
    ios::sync_with_stdio(false);
    int M; cin>>N>>T>>M;
    assert(N<16 && T<=135);
    auto wire=readrows(N),deck=readrows(T),book=readrows(M);
    vector<Best> best(N);
    Best adjacent;
    for(int t=0;t<T;t++) {
        unsigned short accept[136][136]={};
        for(int i=0;i<N;i++) {
            int prev[83]={};
            for(int j=t;j<(int)wire[i].size();j++) {
                int &p=prev[wire[i][j]];
                accept[j-t][p]|=1<<i;
                p=j-t+1;
            }
        }
        // Increasing stamps avoid clearing the occurrence array at every offset.
        int last[83]={}, stamp=0;
        for(int i=0;i<M;i++) {
            auto &v=book[i];
            int L=v.size();
            for(int s=0;s<L;s++) {
                stamp+=T+1;
                unsigned active=accept[0][0];
                int j=0;
                for(;active && j<min(T-t,L-s);j++) {
                    int &h=last[deck[t+j][v[s+j]]];
                    unsigned next=active & accept[j][max(0,h-stamp)];
                    h=stamp+j+1;
                    for(unsigned lost=active^next;lost;lost&=lost-1)
                        best[__builtin_ctz(lost)].see(j,t,i,s);
                    active=next;
                }
                for(;active;active&=active-1)
                    best[__builtin_ctz(active)].see(j,t,i,s);
            }
        }
    }
    for(int i=0;i<M;i++) {
        auto &v=book[i];
        int L=v.size();
        Row lengths(L+1);
        for(int t=T-1;t>=0;t--) {
            for(int j=0;j<L;j++) {
                lengths[j]=1+((t+1<T && j+1<L && deck[t][v[j]]!=deck[t+1][v[j+1]])
                              ? lengths[j+1] : 0);
                adjacent.see(lengths[j],t,i,j);
            }
        }
    }
    for(auto &b:best) b.dump();
    adjacent.dump();
}
