#include "physical.hpp"
using namespace physical;

int main(){
    Machine fw(1),bw(-1);
    input(fw);
    int n;cin>>n;assert(n==16);
    int events=0,returns=0;
    for(int i=0;i<n;i++){
        Setting s;
        int w,t,L;
        cin>>s.dr>>s.id>>s.step>>s.lo>>w>>t>>L;
        const Machine& m=s.dr==1?fw:bw;
        List counts(83);
        for(int &c:counts) cin>>c;
        auto bank=s.bank(w);
        int f=1+2*(s.id/2);
        Rows lines(9,List(f+L));
        for(auto& line:lines) for(int& c:line) cin>>c;
        Tree tree(m,s.id,lines);
        tree.back(bank);
        assert((tree.a[0].future[t/82]>>(t%82))&1);
        Proof check(tree,t,t);
        for(int r=1;r<=82;r++) for(auto e:check.forced[r]){
            assert((e.counts>>counts[r])&1);
            returns++;
        }
        for(auto& line:lines){
            Deck d=moveCards(m.start(s.id,line),m.warm[t]);
            int u=t;
            for(int j=f;j<int(line.size());j++){
                int r=where(d,line[j]);
                assert(bank[r]);
                swap(d[0],d[r]);
                d=moveCards(d,m.image[u%82][counts[r]]);
                u=(u+counts[r])%P;
                events++;
            }
        }
    }
    cout<<"plants "<<n<<" events "<<events<<" forced "<<returns<<" cpu "<<seconds()<<endl;
}
