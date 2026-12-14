#include "graphs.hpp"
void controls(){
    for(int n:{2,3}){
        Graph g(pairs,physical::fill83);
        for(int i=0;i<n;i++){
            g[B*i+i]=1;g[B*i+(i+1)%n]=(i==0?2:1);
        }
        for(bool scalar:{false,true}){
            auto a=scan(g,!scalar,scalar);
            assert(a.cycles==1 && a.bad==1 && a.shortest==2*n && rejects(g));
        }
    }
    Graph g(pairs,physical::fill83);
    g[1]=g[2]=g[3]=1;
    g[B+1]=3;g[B+2]=6;g[B+3]=5;
    auto h=scan(g,true,false);
    assert(h.cycles==3 && h.bad==0 && rejects(g));
}
void print(const string& label,CycleStats s){
    cout<<label<<" vertices "<<s.vertices<<" edges "<<s.edges<<" walks "<<s.walks
        <<" examined_cycles "<<s.cycles<<" nonfull "<<s.nonfull<<" bad "<<s.bad
        <<" shortest_bad "<<s.shortest<<" longest_bad "<<s.longest<<" capped "<<s.cap<<endl;
}
int main(){
    controls();
    Record rec;
    auto b=loadBlocks()[24];
    physical::Machine m(b.dr);
    auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
    physical::Tree tr(m,b.id,rec.lines);
    tr.back(bank);
    audit752::Audit c(82,338790,338790,20);
    c.physicalTree(tr,338790,338790,bank);
    assert(c.stable() && rejects(c.counts));
    Graph d=c.counts;
    for(int k=0;k<pairs;k++)if(d[k]!=physical::fill83){
        d[k]=physical::fill83;
        if(!rejects(d))d[k]=c.counts[k];
    }
    auto core=scan(d,false,true);
    auto reduced=scan(d,true,false);
    print("core",core);print("core_pruned",reduced);
    assert(core.edges==22 && core.bad==reduced.bad && core.nonfull==reduced.nonfull);
    print("whole_pruned",scan(c.counts,true,false));
    cout<<"controls 3 cpu "<<cpu()<<endl;
}
