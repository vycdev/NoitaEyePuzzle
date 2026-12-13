// Count minimal known words by grouping runs of consecutive discoveries.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using ll=long long;
constexpr int MAX=10;
int fact[MAX], N, n, d, x[MAX], c[MAX], p[MAX], W[MAX][8];
bool trace;
ll tested;
struct Report {
    ll count=0;
    vector<int> first;
    int high=0;
    void record(int m, ll ways) {
        if (m>high) {
            high=m;
            count=0;
            first.clear();
            for(int i=0;i<n;++i) first.push_back(x[p[i]]);
        }
        if(m==high) count+=ways;
    }
};
Report r;
vector<pair<vector<int>,int>> patterns;

void gen(int i, int last, int block, int used,int ways,int bound) {
    if (used+n-i<d) return;
    if(i==n) {
        if(!trace && (block || bound<=r.high && r.high<8)) return;
        patterns.emplace_back(vector<int>(p,p+n),ways*fact[block]);
        return;
    }
    for(int j=0;j<d;++j) {
        p[i]=j;
        if(c[j]) {
            ++c[j];
            gen(i+1,-1,0,used,ways*fact[block],bound*used);
            --c[j];
        } else if(j>last) {
            ++c[j];
            gen(i+1,j,block+1,used+1,ways,bound);
            --c[j];
        }
    }
}

// For emission compare pre-update ranks. For trace record post-update
// insertion ranks. Together with the previous order this specifies the next.
void evaluate(int mult) {
    for(auto &entry:patterns) {
        if(++tested>500000000) { cout<<"CAP"<<endl; exit(0); }
        int code[8]={};
        fill(c,c+d,0);
        for(int i=0;i<n;++i) {
            int u=p[i]=entry.first[i];
            if(trace) ++c[u];
            if(c[u]) {
                int rank[8]={};
                for(int v=0;v<d;++v) if(v!=u && c[v])
                    for(int b=0;b<8;++b)
                        rank[b]+=(c[v]*W[v][b]+(v<u)>c[u]*W[u][b]);
                for(int b=0;b<8;++b) code[b]=code[b]*d+rank[b];
            }
            if(!trace) ++c[u];
        }
        int m=1;
        for(int b=1;b<8;++b) {
            int j=0;
            while(j<b && code[j]!=code[b]) ++j;
            m+=j==b;
        }
        r.record(m,ll(mult)*entry.second);
    }
}
map<int,pair<vector<int>,int>> subsets;
void choose(int i, int low,int key) {
    if(i==d) {
        auto &v=subsets[key];
        if(!v.second) v.first.assign(x,x+d);
        ++v.second;
        return;
    }
    for(int j=low;j<=N-d+i;++j) {
        x[i]=j;
        choose(i+1,j+1,key*9+j%9);
    }
}
void search(){
    r=Report{};
    for(n=1;n<=9;++n) {
        r.count=0;
        for(d=1;d<=n;++d) {
            if(d==n && n<=8) {
                // Achievable with consecutive residues 1,...,n (cuts
                // for b=1..8). Enumerate n=8 if still relevant.
                if(n<8) {
                    for(int j=0;j<n;++j) p[j]=j,x[j]=j+1;
                    r.record(trace?n:1,0);
                    continue;
                }
            }
            patterns.clear();
            fill(c,c+d,0);
            gen(0,-1,0,0,1,1);
            if(patterns.empty()) continue;
            subsets.clear();
            choose(0,0,0);
            for(auto &kv:subsets) {
                copy(kv.second.first.begin(),kv.second.first.end(),x);
                for(int j=0;j<d;++j) for(int b=0;b<8;++b) W[j][b]=1+(x[j]+b+1)%9;
                evaluate(kv.second.second);
            }
        }
        cout<<N<<" "<<trace<<" "<<n<<" "<<r.high<<" "<<(r.high==8?r.count:0)<<" "<<tested;
        for(int v:r.first) cout<<" "<<v;
        cout<<endl;
        if(r.high==8) break;
    }
}
int main() {
    fact[0]=1;
    for(int i=1;i<MAX;i++) fact[i]=fact[i-1]*i;
    for(int size:{26,29}) {
        N=size;
        tested=0;
        for(bool mode:{true,false}) { trace=mode; search(); }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
