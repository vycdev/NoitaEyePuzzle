#include "domain.hpp"
struct Packing{
    const Problem& q;
    Bound init;
    int attempts=0;
    vector<Wide> groups;
    Packing(const Problem& problem,int l,int h):q(problem),init(q,l,h){}
    Wide conflict(Wide enabled){
        assert(++attempts<200000);
        Bound state=init;
        state.active=enabled;
        if(state.prune()) return 0;
        Wide out=0;
        for(int r=1;r<=q.a.K;r++) if(state.domain[r]!=span(0,q.a.K)) out|=Wide(1)<<r;
        assert(out && !(out&~enabled));
        return out;
    }
    void pack(Wide active,int target,double deadline){
        // Isolated visits give singleton conflicts in a single traversal.
        Domains support=q.a.fresh();
        Bound loose=init;
        for(int v:q.edges){
            int p=q.parent[v];
            assert(loose.revise(v));
            assert(loose.times[v]==init.times[v] && loose.times[p]==init.times[p]);
            int r=q.a.rank(q.x[v],loose.times[p][0].first);
            support[r]&=loose.domain[r];
            loose.domain[r]=span(0,q.a.K);
        }
        for(int r=1;r<=q.a.K;r++) if(!support[r] && (active>>r&1)){
            groups.push_back(Wide(1)<<r);
            active^=Wide(1)<<r;
        }
        while(int(groups.size())<target && cpu()<deadline){
            Wide used=conflict(active);
            if(!used) break;
            // Delete each dispensable constraint. Re-run any extracted
            // subset by itself. A projection failure only is required.
            for(Wide left=used;left;left&=left-1){
                Wide bit=left&-left;
                if((used&bit) && bit!=used){
                    Wide x=conflict(used^bit);
                    if(x) used=x;
                }
            }
            assert(conflict(used));
            groups.push_back(used);
            active^=used;
        }
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    int id=0,target=12;
    for(auto &b:list){
        if(cpu()>deadline) return 2;
        auto& orbit=b.dr==1?fw:bw;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto pkt=requests(rec,b.id,rec.lines);
        Problem q(orbit,pkt,bank);
        checkStarts(q,b.phases);
        Wide active=0;
        for(int i=0;i<37;i++) active|=Wide(1)<<(1+(b.lo-1+i*b.step)%82);
        for(auto [l,h]:clusters(b.phases)){
            if(cpu()>deadline) return 2;
            Packing p(q,l,h);
            p.pack(active,target,deadline);
            assert(!p.groups.empty());
            target=min(target,int(p.groups.size()));
            cout<<id<<' '<<l<<' '<<h<<' '<<p.attempts<<' '<<p.groups.size();
            for(auto x:p.groups) cout<<' '<<Word(x)<<' '<<Word(x>>64);
            cout<<endl;
        }
        id++;
    }
    cout<<"cpu "<<cpu()<<endl;
}
