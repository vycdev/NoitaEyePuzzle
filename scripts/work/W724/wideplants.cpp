#include "domain.hpp"
#include "physical.hpp"
int main(){
    Record rec;
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forward(1),backward(-1);
    int even=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,w,t,L;cin>>dr>>id>>step>>lo>>w>>t>>L;
        Wire c(83);for(int& x:c) cin>>x;
        vector<Wire> lines(9,Wire(L+1+2*(id/2)));
        for(auto& line:lines) for(int& v:line) cin>>v;
        assert(cin);
        int width=step%2?39:41;
        if(width==41){lo=1+(lo-1)%2;step=2;even++;}
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,width,step);
        Problem q(dr==1?fw:bw,pkt,b);
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank(width);
        physical::Tree tree(dr==1?forward:backward,id,lines);
        tree.back(bank);
        checkStarts(q,tree.roots());
        assert(member(q.good[0],t));
        Bound pass(q,t,t);
        assert(pass.prune());
        for(int r=1;r<=82;r++) assert(pass.domain[r]>>c[r]&1);
    }
    cout<<"plants "<<n<<" parity "<<even<<" cpu "<<cpu()<<endl;
}
