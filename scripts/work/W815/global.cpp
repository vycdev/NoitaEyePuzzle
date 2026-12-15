// All placements or supplied ones, without the six-group selector.
#include "variants.hpp"
using namespace std;
namespace {
struct Place {int p,c; const Byte* row;};
struct Edge {Mask mask[90]={},src=0;};
struct Hit {
    int best=0, witnesses[3][4]={};
    void emit(int grade,int* cut) {
        while(best<grade) {
            copy(cut,cut+4,witnesses[best]); ++best;
        }
    }
};
// If repeatedly deleting the first right conflict fails with two cuts,
// no split into three bijective runs is possible.
bool cheap(const Byte* x,const Byte* y,int n){
    Byte a[83]={},b[83]={};
    int used=0;
    for(int i=0;i<n;i++) {
        int u=x[i],v=y[i];
        if((a[u]&&a[u]!=v+1)||(b[v]&&b[v]!=u+1)){
            if(++used>2) return false;
            memset(a,0,sizeof(a)); memset(b,0,sizeof(b));
        } else {
            a[u]=v+1; b[v]=u+1;
        }
    }
    return true;
}
void build(Edge& e,const Byte* x,const Byte* y,int n,int alt,Mask allowed) {
    if(!alt && !cheap(x,y,n)) return;
    Byte flags[90*90];
    table(x,y,n,alt,flags);
    for(Mask i=allowed;i;i&=i-1){
        int a=bit(i);
        for(Mask j=allowed;j;j&=j-1){
            int b=bit(j);
            if(flags[a*(n+1)+b]==2) e.mask[a]|=Mask(1)<<b;
        }
        if(e.mask[a]) e.src|=Mask(1)<<a;
    }
}
Hit evaluate(const Byte* row, int n,int alt,const Edge& ab,const Edge& ac,const Edge& ad,
             const Edge& bc,const Edge& bd,const Edge& cd){
    Hit h;
    for(Mask t=ab.src & ac.src & ad.src;t;t&=t-1){
        int a=bit(t);
        for(Mask m=ab.mask[a]&bc.src&bd.src;m;m&=m-1){
            int b=bit(m);
            Mask end=ad.mask[a]&bd.mask[b];
            if(!end) continue;
            for(Mask v=ac.mask[a]&bc.mask[b]&cd.src;v;v&=v-1){
                int c=bit(v);
                for(Mask u=end&cd.mask[c];u;u&=u-1){
                    int cuts[4]={a-1,b-1,c-1,bit(u)-1};
                    int status=(alt?graph:joint)(row,n,cuts,true);
                    h.emit(status==5?3:status==4?2:1,cuts);
                    if(h.best==3) return h;
                }
            }
        }
    }
    return h;
}
}
extern "C" int supplied(const Byte* row,int n,int alt,int left,int* witness){
    assert(n>=28 && n<=70);
    Mask allowed=(Mask(1)<<(n+1))-1;
    if(left>=0) allowed&=~(((Mask(1)<<28)-1)<<(left+1));
    Edge e[6];
    int k=0;
    for(int i=0;i<4;i++) for(int j=i+1;j<4;j++){
        build(e[k],row+i*n,row+j*n,n,alt,allowed);
        if(!e[k++].src) return 0;
    }
    Hit h=evaluate(row,n,alt,e[0],e[1],e[2],e[3],e[4],e[5]);
    memcpy(witness,h.witnesses,sizeof(h.witnesses));
    return h.best;
}

extern "C" int global_scan(const Byte* input,const int* lengths,int n,int alt,int capacity,
                           int* out,int* totals){
    assert(n>=28 && n<=70);
    vector<Place> loc;
    vector<vector<int>> adj;
    const Byte* cur=input;
    for(int p=0;p<9;p++){
        for(int c=50;c+n<=lengths[p];c++) loc.push_back({p,c,cur+c});
        cur+=lengths[p];
    }
    if(alt) reverse(loc.begin(),loc.end());
    int size=loc.size(),num=0;
    adj.resize(size);
    vector<vector<int>> index(size,vector<int>(size,-1));
    vector<Edge> edges;
    for(int a=0;a<size;a++) for(int b=a+1;b<size;b++){
        if(loc[a].p==loc[b].p || loc[a].c==loc[b].c) continue;
        totals[0]++;
        Edge e;
        build(e,loc[a].row,loc[b].row,n,alt,(Mask(1)<<(n+1))-1);
        if(e.src){
            index[a][b]=edges.size();
            edges.push_back(e);
            adj[a].push_back(b);
            totals[1]++;
        }
    }
    auto edge=[&](int a,int b)->const Edge&{return edges[index[a][b]];};
    Byte row[4*MAXN];
    for(int a=0;a<size;a++) for(int b:adj[a]) for(int c:adj[b]){
        if(index[a][c]<0) continue;
        totals[2]++;
        for(int d:adj[c]){
            if(index[a][d]<0 || index[b][d]<0) continue;
            totals[3]++;
            int v[]={a,b,c,d};
            for(int i=0;i<4;i++) memcpy(row+i*n,loc[v[i]].row,n);
            Hit h=evaluate(row,n,alt,edge(a,b),edge(a,c),edge(a,d),edge(b,c),edge(b,d),edge(c,d));
            if(!h.best) continue;
            if(++num>capacity) return -1;
            *out++=h.best;
            for(int i:v) {*out++=loc[i].p; *out++=loc[i].c;}
            memcpy(out,h.witnesses,sizeof(h.witnesses));
            out+=12;
        }
    }
    return num;
}
