#ifndef NODE_LIMIT
#define NODE_LIMIT 500000000
#endif
#include <algorithm>
#include <cassert>
#include <vector>
#include <cstdint>
using namespace std;

using Emit=int(*)(int,int,int,int*);
struct Pool{
    uint32_t one,two;
    bool single;
};
struct Word{
    Pool avail[11];
    int lo,hi;
#ifdef PACK_PREFIX
    int length,*letters;
#endif
    Word(int n,int *x):lo(n/2),hi((n+1)/2){
        assert(n<=20);
#ifdef PACK_PREFIX
        length=n;letters=x;
#endif
        for(int k=1;k<=hi;++k){
            Pool &a=avail[k];
            a={0,0,k==1 && n%2==1};
            for(int j=0;j<n;++j){
                int f=count(x,x+n,x[j]);
                if(f>=k)a.one|=1u<<x[j];
                if(f>=2*k)a.two|=1u<<x[j];
            }
        }
    }
};
struct Scan{
    vector<Word> words;
    int m,prev[150],depth=0,first,offset;
    Pool kept[150];
    vector<int> path;
    long long nodes=0,hits=0;
    bool capped=false;
    Emit emit;
    bool take(int j,int length,int size,const Word &w){
        for(int k=j;k<min(m,j+length);++k){
            int p=prev[k],copies=1;
            for(int t=p;t>=j;t=prev[t])copies++;
            Pool a=w.avail[copies];
            a.single &= (size==w.hi);
            if(p>=0){
                a.one&=kept[p].one;
                a.two&=kept[p].two;
                a.single &=kept[p].single;
            }
            if(!a.one || !(a.single || a.two || (a.one&(a.one-1))))return false;
            kept[k]=a;
            depth=max(depth,k+1);
        }
        return true;
    }
#ifdef PACK_PREFIX
    bool capacity(int limit,int end);
#endif
    void dfs(int i,int j){
        if(capped)return;
#ifdef PACK_PREFIX
        if((j>=m || j/32>(j-path[i-1])/32) && !capacity(min(j,m),i))return;
#endif
        if(j>=m){
            hits++;
            capped=emit(first,offset,i-first,&path[first])!=0;
            return;
        }
        if(i==(int)words.size())return;
        if(++nodes>NODE_LIMIT){capped=true;return;}
        auto &w=words[i];
        for(int l=w.lo;l<=w.hi;++l){
            path[i]=l;
            if(take(j,l,l,w))dfs(i+1,j+l);
        }
    }
    void run(){
        path.resize(words.size());
        for(first=0;first<(int)words.size() && !capped;++first){
            auto &w=words[first];
            for(int l=w.lo;l<=w.hi;++l){
                path[first]=l;
                for(offset=0;offset<l;++offset)
                    if(take(0,l-offset,l,w))dfs(first+1,l-offset);
            }
        }
    }
};
extern "C" int combine(int n,int *lengths,int *letters,int m,int *y,long long *out,Emit emit){
    Scan s;
    s.m=m;s.emit=emit;
    assert(m<=150);
    for(int i=0;i<n;++i){
        s.words.emplace_back(lengths[i],letters);
        letters+=lengths[i];
    }
    for(int j=0;j<m;++j){
        int p=j-1;
        while(p>=0 && y[p]!=y[j])--p;
        s.prev[j]=p;
    }
    s.run();
    out[0]=s.nodes;out[1]=s.hits;out[2]=s.depth;
    return s.capped;
}
