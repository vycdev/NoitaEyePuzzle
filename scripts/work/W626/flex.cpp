#include <algorithm>
#include <cassert>
#include <vector>
#include <cstdint>
using namespace std;

struct Set {
    int val[11],n=0;
    void add(int v){assert(n<11);val[n++]=v;}
    bool contains(int x) const{
        for(int i=0;i<n;++i)if(val[i]==x)return true;
        return false;
    }
};
struct Bag{
    int len;
    Set avail[11];
    Bag(int n,int *x):len(n){
        assert(n<=10);
        for(int j=0;j<n;++j)
            avail[1+count(x,x+j,x[j])].add(x[j]);
    }
};
struct Solver{
    vector<vector<Bag>> words;
    int m,prev[150],depth=0;
    Set options[150];
    long long nodes=0;
    Solver(int n,int *p,int m,int *y):m(m){
        assert(m<=150);
        for(int i=0;i<n;++i){
            int q=*p++;
            words.emplace_back();
            while(q--){
                int l=*p++;
                words.back().emplace_back(l,p);
                p+=l;
            }
        }
        for(int j=0;j<m;++j){
            int k=j-1;
            while(k>=0 && y[k]!=y[j])--k;
            prev[j]=k;
        }
    }
    bool take(int j,int length,const Bag &b){
        for(int k=j;k<min(m,j+length);++k){
            int p=prev[k],copies=1;
            for(int t=p;t>=j;t=prev[t])copies++;
            const Set &a=b.avail[copies];
            if(p<0)options[k]=a;
            else{
                Set &r=options[k];
                r.n=0;
                for(int h=0;h<options[p].n;++h){
                    int v=options[p].val[h];
                    if(a.contains(v))r.add(v);
                }
                if(!r.n)return false;
            }
            depth=max(depth,k+1);
        }
        return true;
    }
    bool dfs(int i,int j){
        if(j>=m)return true;
        if(i==(int)words.size())return false;
        nodes++;
#ifdef ALL_PANELS
        if(over(nodes))return true;
#endif
        for(auto &b:words[i])
            if(take(j,b.len,b) && dfs(i+1,j+b.len))return true;
        return false;
    }
    bool run(){
        for(int i=0;i<(int)words.size();++i)
            for(auto &b:words[i])
                for(int l=1;l<=b.len;++l)
                    if(take(0,l,b) && dfs(i+1,l))return true;
        return false;
    }
};
extern "C" int flex(int n,int *p,int m,int *y,long long *out){
    Solver s(n,p,m,y);
    bool ok=s.run();
    out[0]=s.nodes;out[1]=s.depth;
#ifdef ALL_PANELS
    if(limited)return -1;
#endif
    return ok;
}
