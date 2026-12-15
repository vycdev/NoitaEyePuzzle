// Fast repetition of the joint test with independent component and run checks.
#include "limit.cpp"
#include <utility>
#include <vector>
#include <array>
#include <numeric>
namespace {
constexpr int pitch=160,slots=9*pitch;
using Edge=std::pair<int,int>;
struct Join {
    Byte card[slots]={};
    std::vector<Edge> equal,unequal;
    int label[slots],next[slots],head[slots];
    int root(int v) {
        while(v!=label[v]) {label[v]=label[label[v]];v=label[v];}
        return v;
    }
    void merge() {
        std::iota(label,label+slots,0);
        for(auto [i,j]:equal) {
            int u=root(i),v=root(j);
            label[u]=v;
        }
        for(int i=0;i<slots;i++)label[i]=root(i);
    }
    void graph() {
        std::array<int,slots> edges;
        edges.fill(-1);
        std::vector<Edge> adj;
        for(auto [i,j]:equal){
            adj.emplace_back(j,edges[i]);edges[i]=int(adj.size())-1;
            adj.emplace_back(i,edges[j]);edges[j]=int(adj.size())-1;
        }
        std::fill_n(label,slots,-1);
        int stack[slots];
        for(int start=0;start<slots;start++) if(label[start]<0) {
            int k=0;
            label[start]=start;
            if(edges[start]<0) continue;
            stack[k++]=start;
            while(k>0) {
                int i=stack[--k];
                for(int t=edges[i];t>=0;t=adj[t].second){
                    int j=adj[t].first;
                    if(label[j]==-1){label[j]=start;stack[k++]=j;}
                }
            }
        }
    }
    bool different(int i,int j)const{
        for(auto [u,v]:unequal) if((label[i]==label[u] && label[j]==label[v])||
            (label[i]==label[v] && label[j]==label[u]))return true;
        return false;
    }
    bool test(bool second) {
        std::vector<std::array<int,3>> gaps;
        for(;;) {
            gaps.clear();
            if(second)graph();else merge();
            for(auto [i,j]:unequal)if(label[i]==label[j])return false;
            auto size=equal.size();
            std::fill_n(head,slots,-1);
            for(int j=0;j<slots;j++){
                next[j]=head[label[j]];
                head[label[j]]=j;
                for(int i=next[j];i>=0;i=next[i]) {
                    assert(i>0);
                    if(label[i-1]==label[j-1])continue;
                    int n=1;
                    while(label[i+n]==label[j+n])n++;
                    const Byte*x=card+i,*y=card+j;
                    if(second) {
                        for(int a=1;a<n;a++)for(int b=0;b<a;b++)
                            if((x[a]==x[b])!=(y[a]==y[b]))return false;
                    }else if(prefix(x,y,n,1)!=n) return false;
                    if(x[n]<83 && y[n]<83 && !differs(x,y,n))
                        equal.emplace_back(i+n,j+n);
                    else if(label[i+n+1]==label[j+n+1])
                        gaps.push_back({i,j,n});
                }
            }
            if(equal.size()==size)break;
        }
        for(auto [i,j,n]:gaps) {
            int t=n+1;
            while(label[i+t]==label[j+t])t++;
            const Byte*x=card+i,*y=card+j;
            if(!different(i+n,j+n) && prefix(x,y,t,1)==t) continue;
            if(!second){
                if(!Bridge().possible(x,y,t,n))return false;
            }else{
                // At least two labels must be unused on each side.
                Mapping a,b;
                a.add(x,y,n);
                b.add(x+n+1,y+n+1,t-n-1);
                int ca=0,cb=0;
                for(int k=0;k<83;k++){
                    ca+=a.f[k]<0 && b.f[k]<0;
                    cb+=a.g[k]<0 && b.g[k]<0;
                }
                assert(ca>=2 && cb>=2);
                if(forbidden(a,b,x[n],y[n],83)>2)return false;
            }
        }
        return true;
    }
};
}
extern "C" int consistent(const Byte*body,const Byte*lens,int first,const Byte*choices,int count) {
    Join s;
    std::fill_n(s.card,slots,255);
    for(int p=0;p<9;p++){
        std::copy(body+first-1,body+lens[p],s.card+p*pitch+first);
        body+=lens[p];
        for(int q=0;q<p;q++)for(int c=first;c<=std::min(lens[p],lens[q]);c++){
            int i=pitch*q+c,j=pitch*p+c;
            if(s.card[i]!=s.card[j]) {s.unequal.emplace_back(i,j);break;}
            s.equal.emplace_back(i,j);
        }
    }
    for(int k=0;k<count;k++,choices+=5) {
        int i=pitch*choices[0]+choices[1],j=pitch*choices[2]+choices[3];
        for(int h=0;h<44;h++)
            (h+1==choices[4]?s.unequal:s.equal).emplace_back(i+h,j+h);
    }
    auto size=s.equal.size();
    bool yes=s.test(false);
    s.equal.resize(size);
    assert(yes==s.test(true));
    return yes;
}
