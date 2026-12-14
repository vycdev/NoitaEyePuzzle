// Minimum union of closed neighborhoods of exactly k vertices.
// A second route enumerates right-side vertex sets with common
// non-neighbors, reading adjacency from columns instead of rank sets.
#include "ordinal.hpp"
#include <ctime>
#include <string>
using namespace std;
using Set=__uint128_t;

inline Set bit(int i){return Set(1)<<i;}
inline int count(Set x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
inline int first(Set x){return U(x) ? __builtin_ctzll(x) : 64+__builtin_ctzll(x>>64);}
using Family=vector<Set>;

struct UnionSearch {
    int n,depth;
    List best;
    Family row;
    U nodes=0;
    UnionSearch(const Rows& ts,int k):n(ts.size()),depth(k),best(k+1,n),row(n){
        for(int i=0;i<n;++i){
            row[i]=bit(i);
            for(int j=0;j<n;++j)
                for(int t:ts[i]) if(binary_search(ts[j].begin(),ts[j].end(),t)){
                    row[i]|=bit(j); break;
                }
        }
        // Keep original column numbering. Only the enumeration order changes.
        sort(row.begin(),row.end(),[](Set x,Set y){
            return count(x)==count(y) ? x<y : count(x)<count(y);
        });
    }
    void dfs(int start,int d,Set seen){
        ++nodes;
        if((nodes&0xffffff)==0 && double(clock())/CLOCKS_PER_SEC>=295) exit(7);
        for(int i=start;i<n;i++){
            Set u=seen|row[i];
            int m=count(u);
            best[d]=min(best[d],m);
            // Every extension has at least m in its closed union.
            if(d<depth && m<best[depth]) dfs(i+1,d+1,u);
        }
    }
};

struct Separation {
    Set all;
    Family ok;
    U nodes=0;
    Separation(const Rows& ts):all(bit(ts.size())-1),ok(ts.size(),all){
        // a and b can be on opposite sides iff distinct and never simultaneous.
        Set incidence[1024]{};
        for(int i=0;i<int(ts.size());i++){
            ok[i]^=bit(i);
            for(int t:ts[i]) incidence[t]|=bit(i);
        }
        for(Set mask:incidence)
            for(Set v=mask;v;v&=v-1) ok[first(v)]&=~mask;
    }
    bool search(Set candidates,Set common,int k,int l){
        ++nodes;
        if((nodes&0xffffff)==0 && double(clock())/CLOCKS_PER_SEC>=295) exit(7);
        if(k==0 || l==0) return true;
        Set side[2]={candidates,common};
        int size[2]={k,l};
        // Peel vertices without enough partners on the other side.
        for(int j=0;j<2;j++){
            for(Set f=side[j];f;f&=f-1){
                int i=first(f);
                if(count(ok[i]&side[j^1])<size[j^1]) side[j]^=bit(i);
            }
            if(count(side[j])<size[j]) return false;
        }
        int j=count(side[1])-l<count(side[0])-k;
        if(size[j]==1){
            for(Set f=side[j];f;f&=f-1)
                if(count(ok[first(f)]&side[j^1])>=size[j^1]) return true;
            return false;
        }
        if(j && k>1) return search_fixed(side[1],side[0],l,k);
        return search_fixed(side[0],side[1],k,l);
    }
    bool search_fixed(Set a,Set b,int k,int l){
        // No element already removed from a can re-enter a later.
        while(count(a)>=k){
            int i=first(a);
            a&=a-1;
            if(search(a,b&ok[i],k-1,l)) return true;
        }
        return false;
    }
    int maximize(int k,int hi){
        int lo=0;
        hi=min(hi,int(ok.size())-k);
        while(lo<hi){
            int mid=(lo+hi+1)/2;
            if(search(all,all,k,mid)) lo=mid;
            else hi=mid-1;
        }
        return lo;
    }
};

int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    int n,k;
    while(cin>>n>>k){
        auto rows=read_rows(n);
        assert(k<=n && n<=82);
        if(string(argv[1])=="union"){
            UnionSearch g(rows,k);
            g.dfs(0,1,0);
            cout<<g.nodes;
            for(int i=1;i<=k;i++) cout<<' '<<g.best[i]-i+1;
        }else{
            Separation h(rows);
            int hi=n;
            List out;
            for(int i=1;i<=k;i++){
                hi=h.maximize(i,hi);
                out.push_back(n-hi-i+1);
            }
            cout<<h.nodes;
            for(int v:out) cout<<' '<<v;
        }
        cout<<endl;
    }
}
