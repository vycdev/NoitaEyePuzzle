#include "compress.hpp"
#include "effective.hpp"
// Transform only the supplied synthetic fixed-count packets, keeping
// their input readers while changing which idle operations cost a tick.
int main(){
    Record rec;
    Active pos(rec,1),neg(rec,-1);
    Orbit fw(pos.tape,reducedTicks,82),bw(neg.tape,reducedTicks,82);
    physical::Effective pf(1),pb(-1);
    physical::Machine of(1),ob(-1);
    int n;cin>>n;assert(n==16);
    int packets=0,events=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,w,t,L;cin>>dr>>id>>step>>lo>>w>>t>>L;
        Wire c(83);for(int& x:c) cin>>x;
        int f=1+2*(id/2);
        vector<Wire> lines(9,Wire(L+f));
        for(auto& line:lines) for(int& v:line) cin>>v;
        assert(cin);
        auto& a=dr==1?pos:neg;
        auto& o=dr==1?fw:bw;
        auto& m=dr==1?of:ob;
        auto& e=dr==1?pf:pb;
        auto b=a.bank(lo,step,w);
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank(w);
        physical::PhysicalMasks masks;
        physical::allowed(e,bank,masks);
        int start=a.effective(t);
        for(int policy=0;policy<8;policy++){
            Wire charge(82);
            int k=0;
            for(int j=0;j<82;j++) charge[j]=m.image[j][1]!=m.image[j][0] || (policy>>k++&1);
            assert(k==3);
            vector<Wire> test=lines;
            for(int panel=0;panel<9;panel++){
                auto a0=m.start(id,lines[panel]);
                auto orig=physical::moveCards(a0,m.warm[t]);
                auto d=orig;
                int u=t,v=t,j=start;
                for(int h=f;h<f+L;h++){
                    assert(d==physical::moveCards(a0,e.m.warm[j%reducedTicks]));
                    int r=physical::where(orig,lines[panel][h]);
                    assert(bank[r]);
                    test[panel][h]=d[r];
                    swap(orig[0],orig[r]);
                    swap(d[0],d[r]);
                    swap(a0[0],a0[physical::where(a0,d[0])]);
                    int len=c[r];
                    orig=physical::moveCards(orig,m.image[u%82][len]);
                    u=(u+len)%ticks;
                    int paid=0,elapsed=0;
                    while(paid<len){
                        int slot=v++%82;
                        auto& action=m.image[slot][1];
                        elapsed+=action!=m.image[slot][0];
                        paid+=charge[slot];
                        d=physical::moveCards(d,action);
                    }
                    assert(elapsed<=len && len-elapsed<=3);
                    j+=elapsed;
                    events++;
                }
            }
            if(policy==7) assert(test==lines);
            Problem q(o,requests(rec,id,test),b);
            assert(member(q.good[0],start));
            Bound bound(q,start,start,3);
            assert(bound.prune());
            for(int r=1;r<=82;r++) assert(bound.domain[r]>>max(0,c[r]-3)&1);
            physical::Tree tree(e.m,id,test);
            auto roots=physical::history(tree,masks,true);
            assert(roots==maskTimes(q.good[0]));
            packets++;
        }
    }
    cout<<"packets "<<packets<<" events "<<events<<" intervals "<<pf.intervals+pb.intervals<<" cpu "<<cpu()<<endl;
}
