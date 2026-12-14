// Backward subsequence search. Non-singletons first, then assign singleton
// cells directly from right to left inside the remaining intervals.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
struct Search {
    int m,n,exact,t[31],w[160],count[31]{},x[31],best,chosen[31],prior[31];
    int need[31]{},available[160]{},next[31],first=-1;
    vector<int> pos[83];
    bool used[83]{};
    int64_t trials=0;
    using Mask=__uint128_t;
    struct Gap { int i,k,lo,hi; Mask mask; };
    Gap g[16];
    int groups;
    static int bits(Mask x) {
        return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
    }
    bool hall() {
        // Positions of a singleton run are interchangeable. The hardest
        // Hall subset with a given set of participating gaps takes
        // every position in those gaps.
        for(int subset=1;subset<(1<<groups);++subset) {
            Mask available=0; int demand=0;
            for(int z=subset;z;z&=z-1) {
                Gap &v=g[__builtin_ctz(z)];
                available|=v.mask; demand+=v.k;
            }
            if(bits(available)<demand) return false;
        }
        return true;
    }
    void complete() {
        int minStart=max(0,x[n-1]+2-best);
        for(int start=x[first]-first;start>=minStart;--start) {
            groups=0;
            for(int i=first;i<n;++i) if(count[t[i]]>1 && i-prior[i]>1) {
                int a=prior[i],lo=a<0?start:x[a]+1;
                Mask avail=0;
                for(int p=lo;p<x[i];++p) if(!used[w[p]]) avail|=Mask(1)<<w[p];
                g[groups++]={a+1,i-a-1,lo,x[i],avail};
            }
            if(!exact || hall()) {
                for(int i=0;i<groups;++i) {
                    auto &v=g[i];
                    int p=v.i;
                    if(!exact) {
                        for(int j=0;j<v.k;++j) x[p+j]=v.lo+j;
                        continue;
                    }
                    int need=v.k;
                    for(int j=v.lo;j<v.hi && v.k;++j) {
                        Mask bit=Mask(1)<<w[j];
                        if(!(v.mask&bit)) continue;
                        Mask old[16];
                        for(int h=0;h<groups;++h) {
                            old[h]=g[h].mask;
                            g[h].mask&=~bit;
                        }
                        --v.k;
                        if(hall()) x[p++]=j;
                        else {
                            ++v.k;
                            for(int h=0;h<groups;++h) g[h].mask=old[h];
                        }
                    }
                    assert(p==v.i+need);
                }
                best=x[n-1]-x[0]+1;
                copy(x,x+n,chosen);
                return;
            }
            if(first==0) break;
        }
    }
    void visit(int j,int ceiling) {
        if(best==n) return;
        if(j<0) {
            ++trials;
            if(x[n-1]-x[first]+first+1<best) complete();
            return;
        }
        int lo=j;
        if(j<n-1) lo=max(lo,x[n-1]+2-best+j);
        if(ceiling<lo) return;
        int k=prior[j];
        auto place=[&](int p){
            if(p<lo || p>ceiling || available[p]<need[j]) return;
            x[j]=p;
            visit(k,p-(j-k));
        };
        if(next[j]>=0) {
            for(int p:pos[w[x[next[j]]]]) place(p);
        } else {
            for(int p=ceiling;p>=lo;--p) {
                if(exact && used[w[p]]) continue;
                used[w[p]]=true;
                place(p);
                used[w[p]]=false;
            }
        }
    }
    void run(){
        assert(n<=31 && m<=160);
        for(int j=0;j<n;++j) { cin>>t[j]; ++count[t[j]]; }
        for(int i=0;i<m;++i) {
            cin>>w[i];
            available[i]=pos[w[i]].size();
            pos[w[i]].push_back(i);
        }
        int last=-1,seen[31]{};
        for(int j=0;j<n;++j) {
            prior[j]=last; next[j]=-1;
            need[j]=seen[t[j]]++;
            for(int k=j+1;k<n;++k) if(t[k]==t[j]) {next[j]=k;break;}
            if(count[t[j]]>1) {
                last=j;
                if(first<0) first=j;
            }
        }
        assert(last==n-1);
        best=m+1;
        visit(n-1,m-1);
        cout<<trials;
        if(best<=m) for(int j=0;j<n;++j) cout<<' '<<chosen[j]+1;
        cout<<'\n';
    }
};
int main(){
    for(;;) {
        Search s;
        if(!(cin>>s.m>>s.n>>s.exact)) break;
        s.run();
    }
}
