#include "blocks.hpp"

int geometry() {
    int tests=0;
    for(int n=3;n<=11;n++) {
        // For each allowed reader set, count runs by their rising edges.
        // Mark all its subsets as coverable for the corresponding budget.
        vector<int> min2(1<<n,n),min3(1<<n,n);
        for(int s=1;s<(1<<n);s++) {
            int runs=0;
            for(int j=0;j<n;j++)
                if((s>>j&1) && !(s>>((j+n-1)%n)&1)) ++runs;
            int width=__builtin_popcount(s);
            for(int t=s;t;t=(t-1)&s) {
                if(runs<=2) min2[t]=min(min2[t],width);
                if(runs<=3) min3[t]=min(min3[t],width);
            }
        }
        for(int s=1;s<(1<<n);s++) for(int a=1;a<=n;a++) {
            Shape shape{n,a,n+1-a};
            Gaps gaps(shape);
            vector<Gaps::Delta> trail;
            for(int i=n-1;i>=0;i--) if(s>>i&1) trail.push_back(gaps.insert(i));
            int truth=shape.mask(min2[s],min3[s]);
            assert(gaps.classify()==truth && linear(s,shape)==truth);
            while(!trail.empty()) {gaps.undo(trail.back());trail.pop_back();}
            assert(!gaps.present && !gaps.occupied);
            ++tests;
        }
    }
    return tests;
}

void controls(const vector<Table> &v) {
    auto finite=geometry();
    I tiny=0;
    Work a,b;
    Packet p{};
    p.n=6;
    p.initial[0]={0,1,2,3,4,5};
    p.panels={{0,0,0},{0,0}};
    Table q{};
    for(int i=0;i<5;i++) for(int j=0;j<5;j++) q[i][j]=(i+2*j)%5;
    for(int x=0;x<7776;x++) {
        int y=x;
        for(auto &t:p.panels) for(U &g:t) {g=y%6;y/=6;}
        Tree tree(p,0);
        for(int rev:{0,1}) {
            Shape shape{5,3,2};
            Problem test{p,q,rev,0,0,2,shape};
            Lists m(q,rev,6);
            Positions pos(q,rev,6);
            auto z=BlockLists(test,m,a,tree).solve();
            assert(z==BlockPos(test,pos,b).solve());
            Outcomes brute;
            for(Word w=0;w<32;w++) {
                Text reads;
                pos.check(p,0,0,{5,w},5,&reads);
                if(reads.size()<3) continue;
                Ring used=0;
                for(int t=0;t<(int)reads.size();t++) {
                    used|=bit(2*(reads[t]-1)%5);
                    if(t==2) brute.e1|=linear(used,shape);
                    if(t==4) brute.joint|=linear(used,shape);
                }
            }
            assert(z.e1==brute.e1 && z.joint==brute.joint);
            ++tiny;
        }
    }
    ifstream f("block_plants",ios::binary);
    for(int test=0;test<96;test++) {
        int w=read_byte(f),rev=read_byte(f),d=read_byte(f),frame=read_byte(f);
        int multiplier=read_byte(f),kind=read_byte(f);
        Packet t;
        t.read(f);
        Tree tree(t,frame);
        Problem ex{t,v[w],rev,d,frame,multiplier,{}};
        auto z=BlockLists(ex,Lists(v[w],rev),a,tree).solve();
        auto y=BlockPos(ex,Positions(v[w],rev),b).solve();
        assert(z==y && (z.joint & kind));
    }
    assert(f.get()==-1);
    cout<<"test "<<finite<<" "<<tiny<<" 96"<<endl;
}

int main() {
    auto v=tables();
    controls(v);
    Timer a(600),b(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        Work l,r;
        for(auto &q:v) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            b.start();
            Positions pos(q,rev);
            b.stop();
            for(int d:{0,1}) for(int frame:{1,3}) {
                vector<Outcomes> checks;
                a.start();
                Tree tree(p,frame);
                for(int slope=1;slope<41;slope+=2) {
                    Problem test{p,q,rev,d,frame,slope,{}};
                    checks.push_back(BlockLists(test,m,l,tree).solve());
                }
                a.stop();
                b.start();
                for(int slope=1;slope<41;slope+=2) {
                    Problem test{p,q,rev,d,frame,slope,{}};
                    assert(BlockPos(test,pos,r).solve()==checks[slope/2]);
                }
                b.stop();
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu;
        l.write();
        r.write();
        cout<<endl;
    }
}
