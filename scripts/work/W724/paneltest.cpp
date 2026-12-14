#include "search.hpp"
#define main control_main
#include "test.cpp"
#undef main
#include "physical.hpp"
int main(){
    int tests=0,yes=0,rejected=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{4,2},{3,0},{2,1},{1,1}};
        if(dr<0) reverse(tape.begin(),tape.end());
        Orbit orbit(tape,period(tape));
        for(auto bank:vector<Wire>{{1,3},{1,2,4},{2,3,4}}){
            Blocks b;
            for(int i=0;i<5;i++){
                b[i].assign(1,0);
                for(int t=0;t<orbit.P;t++)
                    if(count(bank.begin(),bank.end(),orbit.rank(i,t))) b[i][0]|=Word(1)<<t;
            }
            for(int z=0;z<256;z++){
                Packet packet;
                int u=z;
                for(int k=0;k<4;k++){
                    packet[0].push_back(1+u%4);u/=4;
                }
                Problem q(orbit,packet,b);
                Wire row=glyphs(packet[0],5);
                for(int t=0;t<orbit.P;t++){
                    bool ex=exhaustive({row},tape,t,bank);
                    bool reject=!member(q.good[0],t) || !Bound(q,t,t).prune();
                    assert(!ex || !reject);
                    assert(Search(q,orbit.fresh(),t,60).run()==(ex?YES:NO));
                    tests++;yes+=ex;rejected+=reject;
                }
            }
        }
    }
    cout<<"tiny "<<tests<<' '<<yes<<' '<<rejected<<endl;
    Record rec;
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forward(1),backward(-1);
    int panels=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,w,t,L;cin>>dr>>id>>step>>lo>>w>>t>>L;
        auto b=(dr==1?pos:neg).membership(lo,w,step);
        auto& m=dr==1?forward:backward;
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank(w);
        int start=1+2*(id/2);
        for(int p=0;p<9;p++){
            Domains supplied{};
            Wire c(83),line(L+start);
            for(int r=0;r<=82;r++){
                cin>>c[r];supplied[r]=Wide(1)<<c[r];
            }
            for(int& v:line) cin>>v;
            assert(cin);
            Packet packet;
            packet[0]=coordinates(rec,line,start,id%2,false);
            Problem q(dr==1?fw:bw,packet,b);
            assert(member(q.good[0],t) && Bound(q,t,t).prune());
            assert(Search(q,supplied,t,100).run()==YES);
            physical::Tree tree(m,id,{line});
            tree.back(bank);
            assert(tree.roots().size() && (tree.a[0].future[t/82]>>(t%82))&1);
            physical::Proof proof(tree,t,t);
            auto d=physical::moveCards(m.start(id,line),m.warm[t]);
            int tick=t;
            for(int j=start;j<int(line.size());j++){
                int r=physical::where(d,line[j]);
                assert(bank[r]);
                swap(d[0],d[r]);
                d=physical::moveCards(d,m.image[tick%82][c[r]]);
                tick=(tick+c[r])%ticks;
            }
            panels++;
        }
    }
    cout<<"panels "<<panels<<" cpu "<<cpu()<<endl;
}
