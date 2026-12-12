// Enumerate shared machines up to relabelling and reflection. Input nine panels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using M=uint64_t;
int pc(M x){return __builtin_popcountll(x);}
M bit(int i){return M(1)<<i;}
struct Event {int prev,t; vector<int> last;};
struct Panel {
    vector<int> flags,labels;
    vector<Event> hits, fresh;
    void read(bool replay){
        int n; cin>>n; assert(n>0 && n<=192);
        vector<int> row(n),last(256,-1);
        for(int t=0;t<n;t++){
            int g; cin>>g; row[t]=g;labels.push_back(g);
            Event e{last[g],t,{}};
            if(replay){
                bool seen[256]={};
                for(int j=t-1;j>e.prev;j--)if(!seen[row[j]]){
                    seen[row[j]]=true;e.last.push_back(j);
                }
            }else for(int j:last)if(j>e.prev)e.last.push_back(j);
            flags.push_back(e.prev!=-1);
            (e.prev==-1?fresh:hits).push_back(e);
            last[g]=t;
        }
    }
} panel[9];

struct Stamp{
    M x[3]={};
    void add(int j){x[j/64]|=bit(j%64);}
    Stamp operator|(Stamp b)const{return {{x[0]|b.x[0],x[1]|b.x[1],x[2]|b.x[2]}};}
    int count(Stamp b)const{return pc(x[0]&b.x[0])+pc(x[1]&b.x[1])+pc(x[2]&b.x[2]);}
};
constexpr int S=5, W=512;
int m,cap,nw,go[2*S],act[9][S][192],roots[9],order[]={5,4,7,2,6,8,3,0,1};
bool replay;
M forced[9][S][W],graphs=0,weight=0,steps[10]={},leaves=0;
vector<pair<vector<int>,vector<int>>> perms;
int depth(int p){return min(p,82-p);}

void prepare(int p,int r){
    int *a=act[p][r],s=r,t=0;
    for(int f:panel[p].flags){
        int j=2*s+f; a[t++]=j; s=go[j];
    }
    M *out=forced[p][r];
    fill(out,out+nw,0);
    if(!replay){
        int d[W];
        for(auto &e:panel[p].hits){
            int coef[2*S]={};
            for(int j:e.last)--coef[a[j]];
            d[0]=int(e.last.size());
            coef[a[e.prev]]+=82-d[0];
            out[0]|=bit(depth(d[0]));
            for(int w=1;w<nw;w++){
                d[w]=d[w&(w-1)]+coef[__builtin_ctz(w)];
                out[w]|=bit(depth(d[w]));
            }
        }
    }else{
        Stamp by[2*S],b[W];
        for(int j=0;j<t;j++)by[a[j]].add(j);
        for(int w=1;w<nw;w++)b[w]=b[w&(w-1)]|by[__builtin_ctz(w)];
        for(auto &e:panel[p].hits){
            Stamp relevant;
            for(int j:e.last)relevant.add(j);
            for(int w=0;w<nw;w++){
                int k=b[w].count(relevant);
                int fromEnd=w>>a[e.prev]&1?k:int(e.last.size())-k;
                out[w]|=bit(depth(fromEnd));
            }
        }
    }
}

#ifdef ALL
#ifdef CLOCK_TEST
#include "parity.h"
#else
#include "direction.h"
#endif
#endif

bool finish(int w,M bank){
    ++leaves;
    vector<pair<int,int>> gaps;
    for(int p=0;p<9;p++){
        auto a=act[p][roots[p]];
        for(auto &e:panel[p].fresh){
            int b=0;
            for(int j:e.last)b+=w>>a[j]&1;
            int f=int(e.last.size())-b;
            int l=min(f,b),h=min({41,82-b,82-f});
            if(!(bank&(bit(h+1)-bit(l))))gaps.push_back({h,l});
        }
    }
    sort(gaps.begin(),gaps.end());
    for(auto [h,l]:gaps)if(!(bank&(bit(h+1)-bit(l))))bank|=bit(h);
    if(pc(bank)>cap)return false;
#ifdef ALL
    stats(w,bank);
    return false;
#endif
    cout<<"Y "<<bank;
    for(int j=0;j<2*m;j++)cout<<" "<<(go[j]+m*((w>>j)&1));
    for(int r:roots)cout<<" "<<r;
    cout<<endl;
    return true;
}

// Revisit only branches with feasible return demand while adding panels.
// Prepare each panel's masks at most once per graph.
int ready;
bool explore(int k,int w,M bank){
    ++steps[k];
    if(k==9)return finish(w,bank);
    int p=order[k];
    if(k==ready){
        for(int r=0;r<m;r++)prepare(p,r);
        ++ready;
    }
    for(int r=0;r<m;r++){
        M v=bank|forced[p][r][w];
        if(pc(v)>cap)continue;
        // States that visit the same sequence of transition cells after
        // the first step and emit the same first side are interchangeable.
        bool duplicate=false;
        for(int j=0;j<r;j++)if(go[2*j]==go[2*r] && !(((w>>(2*j))^(w>>(2*r)))&1)){
            duplicate=true;break;
        }
#ifndef ALL
        if(duplicate)continue;
#else
        (void)duplicate;
#endif
        roots[p]=r;
        if(explore(k+1,w,v))return true;
    }
    return false;
}

bool enumerate(int i){
    if(i<2*m){
        for(int x=0;x<m;x++){
            go[i]=x;
            if(enumerate(i+1))return true;
        }
        return false;
    }
    int stabilizer=0;
    for(auto &[perm,inv]:perms){
        int j=0;
        for(;j<2*m;j++){
            int pos=j^int(replay);
            int lhs=perm[go[2*inv[pos/2]+pos%2]],rhs=go[pos];
            // Compare the renamed graph in new row order.
            if(lhs!=rhs){
                if(lhs<rhs)return false;
                break;
            }
        }
        if(j==2*m)++stabilizer;
    }
    graphs++;weight+=perms.size()/stabilizer;
#ifdef ALL
    mult=2*perms.size()/stabilizer;
#endif
    ready=0;
    for(int w=0;w<nw;w++)if(explore(0,w,0))return true;
    return false;
}
int main(int argc,char**argv){
    assert(argc==4);
    m=atoi(argv[1]);cap=atoi(argv[2]);replay=atoi(argv[3]);
    assert(m>=1&&m<=S);nw=1<<(2*m-1);
    for(auto &p:panel)p.read(replay);
    if(replay){swap(order[0],order[1]);swap(order[2],order[3]);}
    vector<int> a(m);iota(a.begin(),a.end(),0);
    do{vector<int> inv(m);for(int j=0;j<m;j++)inv[a[j]]=j;perms.push_back({a,inv});}while(next_permutation(a.begin(),a.end()));
    bool success=enumerate(0);
    M total=1;for(int j=0;j<2*m;j++)total*=m;
    if(!success)assert(weight==total);
#ifdef ALL
    summary();
#endif
    cout<<"C "<<graphs<<" "<<weight<<" "<<leaves;
    for(auto x:steps)cout<<" "<<x;
    cout<<endl;
}
