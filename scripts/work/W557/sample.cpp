#include "common.hpp"
#include <random>
using U=uint64_t;
struct RNG{
    mt19937_64 g;
    void seed(ifstream&f){
        uint32_t v[8]={};
        for(auto &x:v)for(int j=0;j<4;j++)x=(x<<8)+f.get();
        assert(f);
        seed_seq s(begin(v),end(v));g.seed(s);
    }
    int pick(int n){
        // Uniform index by high part of a 64 by 32 bit product, rejecting
        // the residual incomplete range for exact equiprobability.
        __uint128_t p=__uint128_t(g())*n;
        if(U(p)<U(n)){
            U lim=(0-U(n))%n;
            while(U(p)<lim)p=__uint128_t(g())*n;
        }
        return int(p>>64);
    }
};
int main(){
    load();
    ifstream f(D+"power"),seeds(D+"seeds",ios::binary);
    ofstream out(D+"powerN",ios::binary),log(O+"attempts.tsv");
    log<<"packet truth proposals max_per_panel\n";
    RNG g;
    for(int k=0;k<48;k++){
        vector<V> data(9),ordered;
        for(auto &q:data){
            int r,a,l;f>>r>>a>>l;q.resize(l);
            for(int &x:q)f>>x;
        }
        ordered=data;for(auto &q:ordered)sort(q.begin(),q.end());
        U attempts=0,high=0;
        for(int j=1;j<=999;j++){
            g.seed(seeds);
            for(int p=0;p<9;p++){
                auto &q=data[p];int n=q.size();U trials=0;
                for(;;){
                    int last=head,i=0;trials++;
                    for(;i<n;i++){
                        swap(q[i],q[i+g.pick(n-i)]);
                        if(q[i]==last)break;
                        last=q[i];
                    }
                    if(i==n)break;
                }
                high=max(high,trials);attempts+=trials;
                V v=q;sort(v.begin(),v.end());
                assert(v==ordered[p]&&q[0]!=head&&adjacent_find(q.begin(),q.end())==q.end());
                for(int x:q)out.put(x);
            }
        }
        log<<k/2+1<<' '<<k%2<<' '<<attempts<<' '<<high<<endl;
        if(k%8==7)cout<<k<<" "<<elapsed()<<endl;
    }
    assert(seeds.peek()==EOF&&out);
}
