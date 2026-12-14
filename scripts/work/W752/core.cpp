#include "sum.hpp"
#include "audit.hpp"
using namespace sum752;

void explain(const vector<Wide>& d){
    Wire cells;
    for(int k=0;k<pairs;k++)if(d[k]!=physical::fill83)cells.push_back(k);
    int rectangles=0,bad=0;
    for(int i=0;i<83;i++)for(int j=0;j<i;j++){
        vector<Wide> differences;
        for(int b=1;b<83;b++){
            Wide a=d[83*i+b],c=d[83*j+b];
            if(a==physical::fill83 || c==physical::fill83)continue;
            Wide support=0;
            for(int x=0;x<83;x++)if(a>>x&1)
                for(int y=0;y<83;y++)if(c>>y&1)support|=Wide(1)<<((x-y+83)%83);
            for(auto e:differences){rectangles++;bad+=!(e&support);}
            differences.push_back(support);
        }
    }
    auto fails=[](const vector<Wide>& domains){
        audit752::Audit a(82,0,0,30);
        a.counts=domains;
        bool change=false;
        return !a.pathsOK(change);
    };
    bool graph=fails(d);
    int size=0;
    if(graph){
        auto reduced=d;
        for(int k:cells){
            reduced[k]=physical::fill83;
            if(!fails(reduced)){size++;reduced[k]=d[k];}
            assert(cpu()<29.9);
        }
        assert(fails(reduced));
        for(int k:cells)if(reduced[k]!=physical::fill83){
            auto next=reduced;
            next[k]=physical::fill83;
            assert(!fails(next));
        }
    }
    cout<<" cells "<<cells.size()<<" rectangles "<<rectangles<<" empty_rectangles "<<bad
        <<" matrix_empty "<<graph<<" reduced_cells "<<size;
}
int main(){
    Record rec;
    auto b=loadBlocks()[24];
    constexpr int t=338790;
    assert(b.id==3 && b.dr==-1 && b.lo==49 && b.step==25);
    physical::Machine m(b.dr);
    auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
    Phase phase(rec,b.dr);
    auto mask=phase.membership(b.lo,37,b.step);
    Orbit o(tapeOf(rec,b.dr),ticks);
    int visits=0;
    auto fails=[&](int limit,int panels,bool detail){
        assert(cpu()<29.9);
        auto lines=rec.lines;
        for(int i=0;i<9;i++)
            lines[i].resize(min(int(lines[i].size()),3+((panels>>i&1)?limit:0)));
        physical::Tree tr(m,b.id,lines);
        tr.back(bank);
        audit752::Audit c(82,t,t,30);
        c.physicalTree(tr,t,t,bank);
        assert(c.stable()); // W745 fixed an independent pair witness here
        auto pairsOnly=c.counts;
        bool empty=!c.possible();
        visits++;
        if(detail){
            Problem q(o,requests(rec,b.id,lines),mask);
            Add solver(q,t,t,30);
            assert(solver.propagate());
            for(int k=0;k<pairs;k++)assert(solver.domain[k]==pairsOnly[k]);
            assert(solver.close()!=empty);
            cout<<"cap "<<limit<<" panels "<<panels<<" rejected "<<empty;
            explain(pairsOnly);
            cout<<" audits "<<c.audits<<endl;
        }
        return empty;
    };
    int full=0;
    for(auto& line:rec.lines)full=max(full,int(line.size())-3);
    assert(fails(full,511,true));
    int first=1;
    while(first<full && !fails(first,511,false))first++;
    assert(!fails(first-1,511,true));
    assert(fails(first,511,true));
    int set=511;
    for(int i=0;i<9;i++)if(fails(first,set^(1<<i),false))set^=1<<i;
    assert(fails(first,set,true));
    for(int i=0;i<9;i++)if(set>>i&1)assert(!fails(first,set^(1<<i),false));
    cout<<"queries "<<visits<<" cpu "<<cpu()<<endl;
}
