#include <algorithm>
#include <vector>
#include <array>
#include <chrono>
#include <cassert>
using namespace std;
using Bits=__uint128_t;
using Clock=chrono::steady_clock;
static auto origin=Clock::now();
struct Word {
    int len;
    int a[10];
    bool has(int v) const {return find(a,a+len,v)!=a+len;}
};
struct Alias{
    int m,*y;
    vector<vector<Word>> src;
    Bits allowed[1057],masks[150][11];
    long long nodes=0;
    int depth=0;
    bool cap=false;
    bool dfs(int i,int j,const Word &prev){
        depth=max(depth,min(j,m));
        if(j>=m)return true;
        if(i==(int)src.size())return false;
        if(++nodes>200000000 || (!(nodes%1048576) && Clock::now()-origin>chrono::seconds(1200))){
            cap=true;return true;
        }
        for(const auto &w:src[i]){
            if(w.len+j>m)return true; // final clip
            if(!w.len){
                if(dfs(i+1,j,prev))return true;
                continue;
            }
            Bits old[10];
            int pos[10],n=0;
            bool ok=true;
            for(int k=0;k<w.len;k++){
                int t=w.a[k];
                if(k && w.a[k-1]==t)continue;
                if((k+1==w.len || w.a[k+1]!=t) && prev.has(t))continue;
                Bits b=allowed[t]&masks[j][w.len];
                if(!b){ok=false;break;}
                pos[n]=t;old[n++]=allowed[t];allowed[t]=b;
            }
            if(ok && dfs(i+1,j+w.len,w))return true;
            while(n){--n;allowed[pos[n]]=old[n];}
        }
        return false;
    }
    bool run(){
        fill(allowed,allowed+1057,~Bits(0));
        for(int j=0;j<m;j++){
            Bits b=0;
            for(int l=1;l<=10 && j+l<=m;l++){
                assert(y[j+l-1]<83);
                masks[j][l]=b|=Bits(1)<<y[j+l-1];
            }
        }
        for(int i=0;i<(int)src.size();i++)for(const Word &w:src[i])
            for(int l=1;l<=w.len;l++)if(dfs(i+1,l,w))return true;
        return false;
    }
};
extern "C" int alias(int n,int *code,int m,int *y,long long *out){
    Alias s;
    s.m=m;s.y=y;
    for(int i=0;i<n;++i){
        s.src.emplace_back();
        int q=*code++;
        while(q--){
            Word w{};
            w.len=*code++;
            assert(w.len<=10);
            for(int k=0;k<w.len;k++)w.a[k]=*code++;
            sort(w.a,w.a+w.len);
            s.src.back().push_back(w);
        }
    }
    bool hit=s.run();
    out[0]=s.nodes;out[1]=s.depth;
    return s.cap?-1:hit;
}
