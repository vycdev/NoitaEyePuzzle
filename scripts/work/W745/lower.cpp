#define main w724_propagate_main
#include "propagate.cpp"
#undef main
int main(){
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    int ranges=0,sweeps=0,starts=0,found=0;
    for(auto& s:list){
        if(seconds()>150) return 2;
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        Tree tree(m,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        for(int i=0,j;i<int(s.times.size());i=j){
            j=i+1;
            while(j<int(s.times.size()) && s.times[j]-s.times[j-1]==1)j++;
            Proof u(tree,s.times[i],s.times[j-1]);
            Allowed d;d.fill(fill83);
            int conflict=0;
            for(int pass=0;pass<40;pass++){
                sweeps++;
                if(!narrow(tree,bank,d,u.arrival,conflict))break;
            }
            ranges++;
            starts+=j-i;
            if(conflict)found+=j-i;
        }
    }
    cout<<"ranges "<<ranges<<" starts "<<starts<<" rejected "<<found
        <<" sweeps "<<sweeps<<" physical_intervals "<<auditCount<<" cpu "<<seconds()<<endl;
    assert(starts==95382 && found==starts && ranges==2327);
}
