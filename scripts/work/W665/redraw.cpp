// Stream all B twins for integer replay. Reads untempered MT19937
// state from Python. Loop erasure by tracing final pointers.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

class Stream {
    uint32_t s[624];
    int i=0;
    uint32_t next(){
        uint32_t z=(s[i]&0x80000000u)|(s[(i+1)%624]&0x7fffffffu);
        uint32_t y=s[i]=s[(i+397)%624]^(z>>1)^((z&1)?0x9908b0dfu:0);
        i=(i+1)%624;
        y^=y>>11;
        y^=(y<<7)&0x9d2c5680u;
        y^=(y<<15)&0xefc60000u;
        return y^(y>>18);
    }
public:
    Stream(){for(auto &u:s) cin>>u;}
    int pick(int n){
        assert(n>0);
        int x;
        do{x=next()>>__builtin_clz(unsigned(n));}while(x>=n);
        return x;
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string x;
    while(cin>>x){
        Stream rng;
        int n=int(x.size());
        for(char &a:x) a-='A';
        int root=x.back();
        vector<int> out[26], active;
        for(int i=0;i<n-1;++i){
            auto &o=out[int(x[i])];
            if(o.empty()) active.push_back(x[i]);
            o.push_back(i);
        }
        vector<int> sorted=active;
        sort(sorted.begin(),sorted.end());
        string block;
        block.reserve(n*1024);
        for(int b=0;b<1024;++b){
            bool done[26]={};
            done[root]=true;
            int last[26],steps=0;
            last[root]=-1;
            for(int u:sorted){
                int v=u;
                while(!done[v]){
                    assert(++steps<=200000);
                    last[v]=out[v][rng.pick(out[v].size())];
                    v=x[last[v]+1];
                }
                v=u;
                while(!done[v]){
                    done[v]=true;
                    v=x[last[v]+1];
                }
            }
            int order[26][128], top[26]={};
            for(int u:active){
                int *row=order[u];
                if(u!=root) row[top[u]++]=last[u];
                for(int j:out[u]) if(j!=last[u]) row[top[u]++]=j;
                int h=(u!=root);
                for(int k=top[u]-h;k>1;--k)
                    swap(row[h+k-1],row[h+rng.pick(k)]);
            }
            int v=x.front();
            block.push_back('A'+v);
            for(int j=1;j<n;++j){
                assert(top[v]>0);
                v=x[order[v][--top[v]]+1];
                block.push_back('A'+v);
            }
            assert(v==root);
        }
        cout<<block<<flush;
    }
}
