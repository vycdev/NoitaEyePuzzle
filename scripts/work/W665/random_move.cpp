// F. Uniform over distinct far single-exchange spellings vs cut tuples.
// Rebuild whole strings from the edge tails. Score every overlapping quad.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int ABC=26, G=26*26*26, Q=G*26;
int numerator[Q],denominator[G];
int64_t cost[Q];
int vertex(const string &x,int i,int d){
    return d==1? x[i]-'A':(x[i]-'A')*26+(x[i+1]-'A');
}
struct Score {
    int q[128];
    int64_t total=0;
    int len;
    explicit Score(const string &x):len(int(x.size())-3){
        int w=0;
        for(int j=0;j<int(x.size());++j){
            w=(w%G)*ABC+x[j]-'A';
            if(j>=3){
                q[j-3]=w;
                total+=cost[w];
            }
        }
    }
};
using Digits=vector<uint32_t>;
Digits product(const Score &x,const Score &y){
    Digits z(1,1);
    for(int j=0;j<x.len;++j){
        uint64_t f=uint64_t(numerator[x.q[j]])*denominator[y.q[j]/ABC], carry=0;
        for(auto &k:z){
            carry+=f*k;
            k=uint32_t(carry);
            carry>>=32;
        }
        if(carry) z.push_back(uint32_t(carry));
    }
    reverse(z.begin(),z.end());
    return z;
}
int compare(const Score &x,const Score &y){
    if(abs(x.total-y.total)>2*x.len) return x.total>y.total?1:-1;
    auto a=product(x,y),b=product(y,x);
    if(a.size()!=b.size()) return a.size()>b.size()?1:-1;
    return (a>b)-(a<b);
}
int main(){
    int max_count;
    cin>>max_count;
    vector<int64_t> logs(max_count+1);
    for(auto &z:logs) cin>>z;
    fill_n(numerator,Q,1);
    fill_n(denominator,G,26);
    string x;
    for(int r=1;r<=16;++r){
        cin>>x;
        for(int j=3;j<int(x.size());++j){
            int q=vertex(x,j-3,2)*676+vertex(x,j-1,2);
            ++numerator[q];
            ++denominator[q/ABC];
        }
    }
    assert(max_count<65536);
    for(int i=0;i<Q;++i){
        assert(numerator[i]<=max_count && denominator[i/ABC]<=max_count);
        cost[i]=logs[numerator[i]]-logs[denominator[i/ABC]];
    }
    while(cin>>x){
        int n=int(x.size());
        assert(n>=4 && n<=128);
        Score source(x);
        for(int d:{1,2}){
            vector<int> at[676];
            for(int q=0;q<=n-d;++q) at[vertex(x,q,d)].push_back(q);
            unordered_map<string,int> seen;
            // Pairs of repeats with interleaved positions. Order loops by
            // the two inner boundaries, not by first and third cuts.
            for(int j=1;j<n-d;++j) for(int k=j;k<n-d;++k){
                auto &left=at[vertex(x,k,d)], &right=at[vertex(x,j,d)];
                if(left.front()>=j || right.back()<=k) continue;
                for(int i:left){
                    if(i>=j) break;
                    for(int l:right){
                        if(l<=k || 4*(l-i)<n) continue;
                        string y=x;
                        auto dst=y.begin()+i;
                        dst=copy(x.begin()+k,x.begin()+l,dst);
                        dst=copy(x.begin()+j,x.begin()+k,dst);
                        copy(x.begin()+i,x.begin()+j,dst);
                        int changes=0;
                        for(int h=i;h<l;h++) changes+=x[h]!=y[h];
                        if(4*changes>=n) ++seen[y];
                    }
                }
            }
            int unique[3]={},weighted[3]={};
            for(auto &entry:seen){
                int code=1+compare(source,Score(entry.first));
                ++unique[code]; weighted[code]+=entry.second;
            }
            for(int z:unique) cout<<z<<" ";
            for(int z:weighted) cout<<z<<" ";
            cout<<"\n";
        }
        if(double(clock())/CLOCKS_PER_SEC>=599.) return 2;
    }
    cerr<<"native CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
