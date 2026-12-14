#include "search.hpp"
#include <set>
struct Catalog {
    int n,A;
    Mask full,ds,near[83];
    set<Mask> sets;
    long long nodes=0;
    int high(Mask m){return (m>>64)?127-__builtin_clzll(m>>64):63-__builtin_clzll(m);}
    Mask rotate(Mask x,int r){return ((x<<r)&full)|(x>>(n-r));}
    bool possible(Mask sites,int need){
        if(countbits(sites)<need)return false;
        while(need>0 && sites){
            Mask ends=sites&~(sites<<1);
            need-=countbits(ends);
            sites&=~(ends|(ends<<1));
        }
        return need<=0;
    }
    void save(Mask T){
        Mask least=T;
        for(Mask m=T;m;m&=m-1)least=min(least,rotate(T,n-first(m)));
        sets.insert(least);
    }
    void gaps(Mask T,int lo,int stop,int maxgap,Mask free){
        nodes++;
        if(!free){
            if(countbits(T)>=A && stop-lo<=maxgap)save(T);
            return;
        }
        Mask candidates=free&(bit(stop)-1)&~(bit(lo+1)-1);
        if(!possible(candidates,A-countbits(T)))return;
        while(candidates){
            int x=first(candidates);
            if(x-lo>maxgap)break;
            candidates^=bit(x);
            gaps(T|bit(x),x,stop,maxgap,free&~(near[x]|bit(x)));
        }
    }
    void pivot(Mask T,Mask P,Mask X){
        nodes++;
        if(!P){
            if(!X && countbits(T)>=A)save(T);
            return;
        }
        if(!possible(P,A-countbits(T)))return;
        int pivot_site=first(P|X);
        Mask branch=(near[pivot_site]|bit(pivot_site))&P;
        while(branch){
            int v=first(branch);
            branch^=bit(v);
            P^=bit(v);
            pivot(T|bit(v),P&~near[v],X&~near[v]);
            X|=bit(v);
        }
    }
    void run(){
        int k;
        while(cin>>n>>A>>k){
            full=bit(n)-1;ds=0;
            for(int i=0;i<k;i++){int d;cin>>d;ds|=bit(d)|bit(n-d);}
            for(int i=0;i<n;i++)near[i]=rotate(ds,i);
            sets.clear();nodes=0;
            for(int g=3;g<=n-2*(A-1);g++){
                int x=n-g;
                if(ds&bit(x))continue;
                Mask root=bit(x)|1;
                gaps(root,0,x,g,full&~(near[0]|near[x]|root));
            }
            auto check=sets;
            auto steps=nodes;
            sets.clear();nodes=0;
            pivot(1,full&~(near[0]|1),0);
            assert(check==sets);
            cout<<sets.size()<<" "<<steps<<" "<<nodes<<"\n";
            for(Mask m:sets)cout<<uint64_t(m>>64)<<" "<<uint64_t(m)<<"\n";
            cout.flush();
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);Catalog c;c.run();
}
