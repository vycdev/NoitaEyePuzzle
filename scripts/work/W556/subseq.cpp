// Two existence proofs for an increasing subsequence, without naming any glyphs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr uint64_t cap=500000000;
struct capped {};
struct Left {
    string t;
    vector<int> v;
    vector<vector<int>> next;
    vector<int> aligned;
    int n,m;
    uint64_t calls=0,prunes=0;
    Left(string s,vector<int> w):t(s),v(w),next(w.size()),aligned(w.size(),-1),n(w.size()),m(s.size()) {
        for(int i=0;i<n;++i) for(int j=i+1;j<n;++j) if(v[i]==v[j]) next[i].push_back(j);
    }
    // aligned[k] identifies an earlier source position tied to future window cell k.
    // Greedy suffix ignores all conflicts internal to that suffix, so a miss proves failure.
    bool visit(int i,int j) {
        if(++calls>cap) throw capped();
        if(j==m) return true;
        if(n-i<m-j) return false;
        int b=j;
        for(int a=i;a<n && b<m;++a) {
            if(aligned[a]<0 || t[aligned[a]]==t[b]) ++b;
            else if(n-1-a<m-b) {++prunes;return false;}
        }
        // Earliest possible match dominates skipping when it adds no obligation.
        for(;i<=n-m+j;++i){
            if(aligned[i]>=0 && t[aligned[i]]!=t[j]) continue;
            if(aligned[i]>=0 || next[i].empty()) return visit(i+1,j+1);
            for(int k:next[i]) aligned[k]=j;
            if(visit(i+1,j+1)) return true;
            for(int k:next[i]) aligned[k]=-1;
        }
        return false;
    }
};
using Mask=__uint128_t;
struct Right {
    int m,n;
    vector<Mask> allowed,eq;
    vector<vector<int>> prev;
    uint64_t calls=0,prunes=0;
    Right(string s, vector<int> w):m(s.size()),n(w.size()),allowed(n,~Mask(0)),eq(m),prev(n) {
        assert(m<128);
        for(int i=0;i<m;++i) for(int j=0;j<m;++j) if(s[i]==s[j]) eq[i]|=Mask(1)<<j;
        for(int i=0;i<n;++i) for(int j=0;j<i;++j) if(w[i]==w[j]) prev[i].push_back(j);
    }
    bool visit(int a,int b){
        if(++calls>cap) throw capped();
        if(!b) return true;
        if(a<b) return false;
        // Bit r represents a realizable prefix length in the relaxed subproblem.
        // Skip or append one position, respecting only constraints from the fixed right side.
        Mask frontier=1;
        for(int k=0;k<a;k++) frontier|=(frontier&allowed[k])<<1;
        if(!(frontier>>b&1)){++prunes;return false;}
        --a;
        if(allowed[a]>>(b-1)&1){
            auto old=allowed[a];
            for(int k:prev[a]) allowed[k]&=eq[b-1];
            if(visit(a,b-1)) return true;
            for(int k:prev[a]) allowed[k]=old;
            // Taking a free cell cannot restrict the remaining positions.
            if(prev[a].empty() || old==eq[b-1]) return false;
        }
        return visit(a,b);
    }
};
int main(){
    string s;
    int n;
    while(cin>>s>>n){
        vector<int> w(n);
        for(auto& k:w)cin>>k;
        Left l(s,w);
        Right r(s,w);
        int x=-1,y=-1;
        try{x=l.visit(0,0);}catch(capped&){}
        cout<<x<<" "<<l.calls<<" "<<l.prunes<<" "<<flush;
        try{y=r.visit(n,s.size());}catch(capped&){}
        cout<<y<<" "<<r.calls<<" "<<r.prunes<<endl;
    }
}
