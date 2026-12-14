#include "effective.hpp"
using namespace physical;
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Effective fw(1),bw(-1);
    auto wires=input(fw.m);
    long long checked=0;
    for(Effective* ec:{&fw,&bw}){
        array<Rows,4> req;
        for(int i=0;i<4;i++) for(auto& line:wires){
            auto d=ec->m.start(i,line);
            List v;
            for(int j=1+2*(i/2);j<int(line.size());j++){
                int r=where(d,line[j]);
                assert(r);
                v.push_back(r);swap(d[0],d[r]);
            }
            req[i].push_back(v);
        }
        PhysicalMasks b;
        for(int step=1;step<=40;step++){
            for(int lo=1;lo<=82;lo++){
                if(seconds()>deadline) return 2;
                Setting s={ec->m.dr,step,lo,0,{}};
                allowed(*ec,s.bank(),b);
                for(int id=0;id<4;id++){
                    int n=independentPhysical(req[id],b);
                    checked++;
                    if(!n) continue;
                    Tree tree(ec->m,id,wires);
                    List times=history(tree,b,false);
                    cout<<ec->m.dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<n;
                    for(int t:times) cout<<' '<<t;
                    cout<<'\n';
                }
            }
            if(step%5==0) cerr<<"effective "<<ec->m.dr<<' '<<step<<' '<<seconds()<<endl;
        }
    }
    cout<<"cpu "<<seconds()<<" checked "<<checked<<" intervals "<<fw.intervals+bw.intervals<<endl;
}
