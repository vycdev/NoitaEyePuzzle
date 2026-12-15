#include "lookahead.hpp"

void controls(const Layouts &h,const vector<Table> &v) {
    // All three-symbol outputs, row starts and strides of a six-slot tail.
    Packet tiny{};
    tiny.n=7;
    tiny.initial[0]={0,1,2,3,4,5,6};
    tiny.panels={{0,0,0}};
    Layouts small(true);
    Table q{};
    for(int i=0;i<6;i++) for(int j=0;j<6;j++) q[i][j]=(i+5*j)%6;
    swap(q[1][1],q[1][4]);
    swap(q[3][0],q[3][2]);
    Activity a,b;
    I trials=0,passed=0;
    for(int x=0;x<343;x++) {
        tiny.panels[0]={U(x/49),U(x/7%7),U(x%7)};
        Affine solver(q,small,tiny,0,0);
        Lists m(q,0,7);
        Scatter scatter(q,7);
        for(int i=0;i<6;i++) for(int j=0;j<6;j++) {
            auto out=solver.run(m,scatter,i,j,a,b);
            Origins truth{};
            for(int word=0;word<8;word++) {
                auto d=tiny.initial[0];
                Origins live=small.all;
                for(int t=0;t<3;t++) {
                    int r=find(d.begin(),d.begin()+7,tiny.panels[0][t])-d.begin();
                    if(!r) {live={};break;}
                    live=live&small.bySlot[r];
                    swap(d[0],d[r]);
                    auto old=d;
                    int row=(i*(r-1)+j)%6;
                    for(int u=1;u<=6;u++) {
                        int target=q[row][u-1]+1;
                        if(word>>t&1) d[target]=old[u];
                        else d[u]=old[target];
                    }
                }
                truth=truth|live;
            }
            assert(truth==out);
            NoGather ranks(tiny,0,0);
            assert(list_trial(m,solver,i,j,a)==truth);
            assert(pos_trial(scatter,solver,i,j,b,ranks)==truth);
            trials+=small.all.size();
            passed+=out.size();
        }
    }
    ifstream f("affine_plants",ios::binary);
    for(int j=0;j<96;j++) {
        int w=read_byte(f),deck=read_byte(f),frame=read_byte(f),stride=read_byte(f),offset=read_byte(f);
        int k=read_byte(f),origin=read_byte(f);
        Packet t;
        t.read(f);
        Affine solve(v[w],h,t,deck,frame);
        auto out=solve.run(Lists(v[w],0),Scatter(v[w]),stride,offset,a,b);
        assert(out.at(k)&flag(origin));
        NoGather ranks(t,deck,frame);
        auto l=list_trial(Lists(v[w],0),solve,stride,offset,a);
        auto r=pos_trial(Scatter(v[w]),solve,stride,offset,b,ranks);
        assert(l==r && (l.at(k)&flag(origin)));
    }
    assert(f.get()==-1);
    cout<<"test "<<trials<<" "<<passed<<" 96 "<<a.repeats<<" "<<b.repeats<<endl;
}

int main(int argc,char **argv) {
    auto banks=tables();
    Layouts h;
    controls(h,banks);
    Timer a(600),b(600);
    int first=argc>1?stoi(argv[1]):1;
    for(int round=first;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        Activity l,r;
        vector<Origins> saved(82*82);
        for(auto &q:banks) {
            Lists m(q,0);
            Scatter scatter(q);
            for(int deck:{0,1}) for(int frame:{1,3}) {
                a.start();
                Affine solver(q,h,p,deck,frame);
                for(int stride=0;stride<82;stride++) for(int offset=0;offset<82;offset++) {
                    saved[82*offset+stride]=list_trial(m,solver,stride,offset,l);
                }
                a.stop();
                b.start();
                NoGather ranks(p,deck,frame);
                for(int offset=0;offset<82;offset++) for(int stride=0;stride<82;stride++) {
                    int i=82*offset+stride;
                    auto out=pos_trial(scatter,solver,stride,offset,r,ranks);
                    assert(out==saved[i]);
                    if(!out.empty()) solver.run(m,scatter,stride,offset,l,r);
                }
                b.stop();
            }
        }
        assert(l.longest==r.longest && r.spelled==accumulate(l.passes,l.passes+9,I(0)));
        cout<<id<<" "<<a.cpu<<" "<<b.cpu;
        l.print();
        cout<<" "<<r.calls<<" "<<r.spelled<<endl;
    }
}
