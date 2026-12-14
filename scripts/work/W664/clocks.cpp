#define W664_LIBRARY
#include "finish.cpp"
#include "interval.cpp"
#include <map>
#include <vector>
using namespace std;
bool emit=false;
struct Paths {
    Completion a;
    Run b;
    map<unsigned,int> direct,reverse;
    int64_t count=0,replay=0;
    int minimum=100;
    unsigned ex=0;
    int witness[31];
    static void update(map<unsigned,int>&table,unsigned path,int cost){
        auto it=table.emplace(path,cost);
        it.first->second=min(it.first->second,cost);
    }
    void left(int i,int j,int h,int pos,int r,unsigned path) {
        int p=i+j;
        if(p==31) {
            a.best[0]=a.best[1]=0;
            a.check(path);
            if(a.best[1]) {
                ++count;
                int jumps=0,last=-1;
                for(int u=0;u<31;++u) if(a.fixed[a.ids[u]]) {
                    int d=a.fixed[a.ids[u]]-u;
                    if(last>=0 && last!=d) ++jumps;
                    last=d;
                }
                update(direct,path,jumps);
                if(emit) {
                    cout<<path<<' '<<jumps;
                    for(int t=0;t<31;++t) cout<<' '<<a.fixed[a.ids[t]];
                    cout<<'\n';
                }
                if(jumps<minimum) {
                    minimum=jumps;ex=path;
                    copy(a.ex[1].pos,a.ex[1].pos+31,witness);
                }
            }
            return;
        }
        for(int l=0;l<=1;++l) {
            if(l?j==18:i==13) continue;
            int k=l?13+j:i;
            if(a.flag(k)!=(p>0 && a.text[k]==a.text[h] && !a.flag(h))) continue;
            int z=a.fixed[k],d=r;
            if(z) {
                if(z!=a.next[r] || z<=pos) continue;
                ++d;
            } else {
                z=pos+1;
                if(z>=a.next[r]) continue;
            }
            a.ids[p]=k;
            left(i+1-l,j+l,k,z,d,path|(unsigned(l)<<p));
        }
    }
    void right(int i,int j,int limit,int h,int rank,unsigned path) {
        int p=i+j;
        if(!p) {
            if(b.flag(h) || !b.hall(1)) return;
            ++replay;
            int gaps=0,last=0,previous=0;
            for(int u=30;u>=0;--u) if(b.p[b.ids[u]]) {
                int v=b.p[b.ids[u]];
                if(last && last-v>previous-u) ++gaps;
                last=v;previous=u;
            }
            update(reverse,path,gaps);
            return;
        }
        for(int l=1;l>=0;--l) {
            if(l?j==0:i==0) continue;
            int k=l?12+j:i-1;
            if(h>=0 && b.flag(h)!=(b.s[h]==b.s[k] && !b.flag(k))) continue;
            int z=b.p[k]?b.p[k]:limit-1;
            if(z<p || z>=limit) continue;
            if(b.p[k] && b.order[rank]!=k) continue;
            if(!b.p[k] && rank>=0 && z<=b.p[b.order[rank]]) continue;
            b.ids[p-1]=k;
            right(i-1+l,j-l,z,k,rank-(b.p[k]!=0),path|(unsigned(l)<<(p-1)));
        }
    }
    void solve(string text,int m,int rows) {
        a.text=b.s=text;
        a.a=b.a=13;a.n=b.n=31;a.m=b.m=m;
        for(int j=1;j<=m;++j) {cin>>a.w[j];b.w[j]=a.w[j];}
        while(rows--) {
            cin>>a.flags;b.f=a.flags;
            fill(a.blocked,a.blocked+83,false);
            a.disjoint=true;b.used=0;
            int k=0;
            for(int i=0;i<31;++i) {
                int z;cin>>z;
                a.fixed[i]=b.p[i]=z;
                if(!z) continue;
                b.order[k]=i;a.next[k++]=z;
                b.used|=Mask(1)<<b.w[z];a.blocked[a.w[z]]=true;
                for(int j=0;j<i;++j) if(b.p[j]) {
                    if((a.w[z]==a.w[b.p[j]])!=(text[i]==text[j] && b.flag(i)==b.flag(j)))
                        a.disjoint=false;
                }
            }
            if(!a.disjoint) continue;
            sort(b.order,b.order+k,[&](int i,int j){return b.p[i]<b.p[j];});
            sort(a.next,a.next+k);
            a.first=a.next[0];a.last=a.next[k-1];a.next[k]=m+1;
            left(0,0,-1,0,0,0);
            right(13,18,m+1,-1,k-1,0);
            assert(count==replay);
        }
        assert(direct==reverse && !direct.empty());
        if(emit) return;
        cout<<count<<' '<<minimum<<' '<<ex;
        for(int p:witness) cout<<' '<<p;
        cout<<'\n';
        for(auto kv:direct) cout<<kv.first<<' '<<kv.second<<'\n';
    }
};
int main(int argc,char **){
    emit=argc>1;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string text;int m,rows;
    while(cin>>text>>m>>rows) Paths().solve(text,m,rows);
}
