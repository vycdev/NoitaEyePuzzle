// Compute the entire PM displacement exactly on each primary input.
// The preimage table is constructed independently by Python, without CRT.
#define COUPLED
#include "position.cpp"
#include <fstream>
#include <array>
using namespace std;
constexpr U order=P-1;
U power(U a,U b){
    W r=1;
    while(b){
        if(b&1)r=r*a%P;
        b>>=1;a=W(a)*a%P;
    }
    return r;
}
struct Factor{
    U n,q,weight;
    unordered_map<U,U> table;
    Factor(U m):n(m),q(order/m){
        U root=power(16807,q),z=1;
        for(U i=0;i<n;++i){
            assert(table.emplace(z,i).second);
            z=W(z)*root%P;
        }
        assert(z==1);
        U u=1;
        while((u*q)%n!=1)++u;
        weight=u*q;
    }
    W contribution(U s)const{
        return W(weight)*table.at(power(s,q));
    }
};
const array<Factor,7> factors={2,9,7,11,31,151,331};
U logarithm(U s){
    W value=0;
    for(const auto& factor:factors)value+=factor.contribution(s);
    return value%order;
}
int main(int argc,char **argv){
    assert(argc==2 && 2u*9*7*11*31*151*331==order);
    ofstream out(argv[1],ios::binary);
    U n;cin>>n;
    unordered_multimap<U,pair<U,U>> index;
    vector<U> targets(n);
    for(auto& t:targets)cin>>t;
    U anchor=logarithm(targets.front());
    for(U q=0;q<n;q++){
        U z=logarithm(targets[q]);
        assert(power(16807,z)==targets[q]);
        for(int i=0;i<28;++i){
            U d=i<10?i:(i<19?82*(i-9):83*(i-18));
            index.emplace((anchor+order-z+d)%order,make_pair(q,d));
        }
    }
    int tag,x,y;W lo,hi;
    while(cin>>tag>>x>>y>>lo>>hi){
        for(W w=lo;w<hi;++w){
            U state0=state(hashxy(w,x,y),w);
            U delta=(anchor+order-logarithm(state0))%order;
            assert(W(power(16807,delta))*state0%P==targets.front());
            out.write(reinterpret_cast<const char*>(&delta),sizeof(delta));
            auto range=index.equal_range(delta);
            for(auto it=range.first;it!=range.second;++it){
                auto [q,d]=it->second;
                assert(W(power(16807,d))*state0%P==targets[q]);
                cout<<tag<<" "<<q<<" "<<w<<" "<<x<<" "<<y<<" "<<state0<<" "<<d<<"\n";
            }
        }
    }
    out.close();assert(out.good());
}
