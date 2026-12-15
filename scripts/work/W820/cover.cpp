// Anonymous orders. Bounds may be loose: the recursive steps never
// substitute a subclique at another size or assume monotone feasibility.
#include "graphs.hpp"
#include <stdexcept>
using namespace std;

struct Stop {};
struct Search {
    int n,L;
    bool reverse;
    U work=0, cap;
    vector<Graph> graphs;
    vector<Mask> path;
    int pre=0,post=0,lower=0;
    Search(const Case& a,bool rev,U budget):n(a.n),L(a.L),reverse(rev),cap(budget),graphs(L+1){
        Mask local=0,live=0;
        Claims first(a);
        Pairs other(a);
        for(int m=2;m<=L;m++){
            auto &g=graphs[m];
            g=reverse ? other.make(m) : first.make(m);
            local|=g.live;
            if(reverse)Pairs::prune(g,m);else g.peel(m);
            live|=g.live;
            for(int y=0;y<n;y++)g.adj[y]&=g.live;
        }
        pre=n-countbits(local);post=n-countbits(live);
    }
    void tick(){ if(work>=cap)throw Stop(); ++work; }
    // Relax every vertex's domain of allowed sizes to [1,max_size].
    // Greedy by weakest capacity vs suffix DP splitting consecutive blocks.
    int bound(List sorted_caps)const{
        int k=sorted_caps.size();
        if(!reverse){
            int out=0;
            for(int i=0;i<k;i+=sorted_caps[i])++out;
            return out;
        }
        List suffix(k+1);
        for(int i=k-1;i>=0;i--){
            suffix[i]=1+suffix[i+1];
            for(int j=2;j<=min(sorted_caps[i],k-i);j++)
                suffix[i]=min(suffix[i],1+suffix[i+j]);
        }
        return suffix[0];
    }
    bool extend(Mask pool,int left,Mask group,const Graph& g,Mask ranks,int a,const List& order){
        tick();
        if(!left){
            path.push_back(group);
            if(cover(ranks^group,a-1))return true;
            path.pop_back();
            return false;
        }
        for(int r:order){
            if(!(pool&bit(r)))continue;
            if(countbits(pool)<left)return false;
            pool^=bit(r);
            if(extend(pool&g.adj[r],left-1,group|bit(r),g,ranks,a,order))return true;
        }
        return false;
    }
    bool cover(Mask ranks,int a){
        tick();
        int nleft=countbits(ranks);
        if(nleft==a){
            if(ranks==bit(n)-1)lower=n;
            for(Mask f=ranks;f;f&=f-1)path.push_back(bit(first(f)));
            return true;
        }
        if(a<=0||a>nleft)return false;
        int limit=min(L,nleft-a+1);
        int size[82]{}, degree[82]{};
        List order;
        for(Mask f=ranks;f;f&=f-1){
            int r=first(f);
            size[r]=1;
            order.push_back(r);
        }
        Mask movable=0;
        for(int m=2;m<=limit;m++){
            const Graph& g=graphs[m];
            Mask remaining=g.live&ranks;
            if(countbits(remaining)<m)continue;
            for(Mask f=remaining;f;f&=f-1){
                int r=first(f);
                int d=countbits(g.adj[r]&remaining);
                if(d<m-1) continue;
                size[r]=m; degree[r]+=d; movable|=bit(r);
            }
        }
        sort(order.begin(),order.end(),[&](int i,int j){
            if(size[i]!=size[j])return size[i]<size[j];
            if(degree[i]!=degree[j])return degree[i]<degree[j];
            return reverse ? i>j : i<j;
        });
        List sizes;
        for(int r:order)sizes.push_back(size[r]);
        int lo=bound(sizes);
        if(ranks==bit(n)-1)lower=lo;
        if(lo>a)return false;
        if(movable!=ranks){
            auto pos=path.size();
            for(Mask f=ranks^movable;f;f&=f-1)path.push_back(bit(first(f)));
            if(cover(movable,a-(nleft-countbits(movable))))return true;
            path.resize(pos);
            return false;
        }
        int y=order.front();
        if(reverse){
            // Choose the least connected vertex rather than smallest capacity.
            for(int r:order)if(degree[r]<degree[y])y=r;
        }
        for(int m=size[y];m>=2;m--){
            auto &g=graphs[m];
            if(!(g.live&bit(y)))continue;
            Mask pool=g.adj[y]&ranks;
            if(countbits(pool)>=m-1 && extend(pool,m-1,bit(y),g,ranks,a,order))return true;
        }
        path.push_back(bit(y));
        if(cover(ranks^bit(y),a-1))return true;
        path.pop_back();
        return false;
    }
};

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    U budget;
    while(cin>>budget && read(a)){
        int A=a.n-a.L+1;
        Search s(a,false,budget),t(a,true,budget);
        assert(s.pre==t.pre && s.post==t.post && s.graphs==t.graphs);
        auto go=[&](Search& run){
            try{return int(run.cover(bit(a.n)-1,A));}catch(Stop&){return -1;}
        };
        int i=go(s),j=go(t);
        assert(s.lower==t.lower && (i==j || min(i,j)<0));
        int verdict=i==1 || j==1 ? 1 : min(i,j);
        cout<<s.pre<<' '<<s.post<<' '<<s.lower<<' '<<verdict<<' '<<s.work<<' '<<t.work;
        if(verdict==1){
            const auto &path=i==1?s.path:t.path;
            assert(int(path.size())==A);
            for(auto v:path)cout<<' '<<U(v)<<' '<<U(v>>64);
        }
        cout<<'\n';
    }
}
