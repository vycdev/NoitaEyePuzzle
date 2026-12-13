#include <algorithm>
#include <vector>
#include <cassert>
using namespace std;

// Recheck every type directly in every touched word. Span indices are
// independent of sign identities. No carried domains or candidate assignment.
struct Piece{
    int len;
    int a[11];
    int freq(int t) const{return count(a,a+len,t);}
};
struct State{
    int m,*y;
    vector<vector<Piece>> blocks;
    const Piece *slot[150];
    int start[150];
    int depth=0;
    long long edges=0;
#ifdef ALL_PANELS
    int prior[150];
#endif
    bool possible(int j){
        int pos[150],qty[150],n=0;
#ifdef ALL_PANELS
        for(int k=j;k>=0;k=prior[k]){
#else
        for(int k=j;k>=0;k--)if(y[k]==y[j]){
#endif
            if(n && start[pos[n-1]]==start[k])++qty[n-1];
            else{pos[n]=k;qty[n++]=1;}
        }
        if(n==1 && qty[0]==1)return true;
        const Piece &p=*slot[j];
        for(int h=0;h<p.len;h++){
            int b=0;
            while(b<n && slot[pos[b]]->freq(p.a[h])>=qty[b])++b;
            if(b==n)return true;
        }
        return false;
    }
    void visit(int i,int j){
        if(i==(int)blocks.size() || depth==m)return;
        for(auto &p:blocks[i]){
            int k=j;
            ++edges;
#ifdef ALL_PANELS
            if(over(edges))return;
#endif
            for(;k<j+p.len && k<m;++k){
                if(k<0)continue;
                start[k]=i;
                slot[k]=&p;
                if(!possible(k))break;
                depth=max(depth,k+1);
            }
            if(k==j+p.len && k<m && (j>=0 || k>0))visit(i+1,k);
        }
    }
};
extern "C" int checkflex(int n,int *lengths,int *letters,int m,int *y,long long *stats){
    State s;
    s.m=m;s.y=y;
#ifdef ALL_PANELS
    limited=false;
    for(int k=0;k<m;++k){
        int p=k-1;
        while(p>=0 && y[p]!=y[k])--p;
        s.prior[k]=p;
    }
#endif
    for(int i=0;i<n;i++){
        Piece p{};
        int len=lengths[i];
        assert(len<=20);
        for(int j=0;j<len/2;++j){
            int a=letters[j],b=letters[len-1-j];
            p.a[p.len++]=100*max(a,b)+min(a,b);
        }
        s.blocks.push_back({p});
        if(len%2){
            p.a[p.len++]=-1-letters[len/2];
            s.blocks.back().push_back(p);
        }
        if(i+1<n)s.blocks.push_back({Piece{},Piece{1,{-100}}});
        letters+=len;
    }
    for(int i=0;i<(int)s.blocks.size();++i){
        int l=s.blocks[i].back().len;
        for(int j=1-l;j<=0;++j)s.visit(i,j);
    }
    stats[0]=s.edges;stats[1]=s.depth;
#ifdef ALL_PANELS
    if(limited)return -1;
#endif
    return s.depth==m;
}
