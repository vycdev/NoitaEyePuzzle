#include <algorithm>
#include <vector>
#include <bitset>
#include <cassert>
using namespace std;
using Domain=bitset<1057>;
using Emit=int(*)(int,int,int,int*);

struct Block{
    int len;
#ifdef MASK_CHECK
    int length;
    const int *text;
#endif
    Domain ok[11];
    Block(int n,const int *letters,int size):len(size){
#ifdef MASK_CHECK
        length=n;text=letters;
#endif
        int f[32]={};
        for(int i=0;i<n;++i)f[letters[i]]++;
        for(int a=0;a<32;a++)if(f[a]){
            if(2*size>n)ok[1].set(1024+a);
            for(int b=a;b<32;++b){
                int copies=(a==b ? f[a]/2 : min(f[a],f[b]));
                for(int c=1;c<=copies;c++)ok[c].set(a*32+b);
            }
        }
    }
};
struct ScanCheck{
    int m,*y,depth=0,first,offset;
    vector<vector<Block>> blocks;
    vector<int> lens;
    int steps[150][150],back[150];
    Domain known[150];
    Emit emit;
    long long edges=0,hits=0;
    bool stopped=false;
#ifdef MASK_CHECK
    const Block *slot[150];
    bool mask(int end);
#endif
    void go(int i,int j){
        if(i==(int)blocks.size() || stopped)return;
        for(auto &b:blocks[i]){
            int k=max(0,j);
            lens[i]=b.len;
            if(j<=0 && j+b.len<=0)continue;
            ++edges;
            while(k<j+b.len && k<m){
#ifdef MASK_CHECK
                slot[k]=&b;
#endif
                known[k]=b.ok[steps[max(0,j)][k]];
                if(back[k]>=0)known[k]&=known[back[k]];
                if(known[k].none())break;
                depth=max(depth,++k);
            }
#ifdef MASK_CHECK
            if(edges>1000000000){stopped=true;return;}
            if((k==m || (k==j+b.len && k/40>max(0,j)/40)) && !mask(k))continue;
#endif
            if(k==m){
                ++hits;
                if(emit(first,offset,i-first+1,&lens[first]))stopped=true;
            }else if(k==j+b.len)go(i+1,k);
            if(stopped)return;
        }
    }
};
extern "C" int recheck(int n,int *lengths,int *letters,int m,int *y,long long *stats,Emit emit){
    ScanCheck c;
    c.m=m;c.y=y;c.emit=emit;
    c.lens.resize(n);
    for(int i=0;i<n;i++){
        int l=lengths[i];
        c.blocks.emplace_back();
        for(int k=(l+1)/2;k>=l/2;--k)c.blocks.back().emplace_back(l,letters,k);
        letters+=l;
    }
    for(int k=0;k<m;++k){
        int prior=-1;
        for(int j=0;j<=k;++j){
            if(j<k && y[j]==y[k])prior=j;
            c.steps[j][k]=count(y+j,y+k+1,y[k]);
        }
        c.back[k]=prior;
    }
    for(c.first=0;c.first<n && !c.stopped;++c.first)
        for(c.offset=0;c.offset<c.blocks[c.first][0].len;++c.offset)c.go(c.first,-c.offset);
    stats[0]=c.edges;stats[1]=c.hits;stats[2]=c.depth;
    return c.stopped;
}
