#include "prefix.hpp"
#include "positions.hpp"

// No fixed period is required. The radius is measured on all 82 slots.
using Mask=__uint128_t;
inline Mask flag(int i){return Mask(1)<<i;}
struct Center {
    Deck standard{};
    int radius;
    Center(Bits bits,int radius):radius(radius) {
        for(int i=1;i<=82;i++) standard[i]=bits(i);
    }
};
I binom[83][4]{};
I volume[83][4]{};
void counts() {
    for(int n=0;n<=82;n++) {
        binom[n][0]=volume[n][0]=1;
        for(int j=1;j<=3;j++) {
            binom[n][j]=binom[n][j-1]*(n-j+1)/j;
            // Partition completions according to the final unseen direction.
            volume[n][j]=n?volume[n-1][j]+volume[n-1][j-1]:1;
            assert(volume[n][j]==accumulate(binom[n],binom[n]+j+1,I(0)));
        }
    }
}

struct Data {
    array<I,1100> hist{};
    I total=0,leaves=0,bars=0;
    int stop=0;
    void record(int t,I amount,bool bar=false) {
        hist[t]+=amount;
        stop=max(t,stop);
        total+=amount;
        bars+=bar?amount:0;
        ++leaves;
    }
    void add(const Data &x) {
        for(int i=0;i<=x.stop;i++) hist[i]+=x.hist[i];
        total+=x.total;leaves+=x.leaves;bars+=x.bars;stop=max(stop,x.stop);
    }
    bool agrees(const Data &x) const {
        return total==x.total && bars==x.bars && stop==x.stop &&
            equal(hist.begin(),hist.begin()+stop+1,x.hist.begin());
    }
};
struct Problem {
    const Packet &p;
    const Table &q;
    int deck,frame,rev,width;
    const Center &c;
    int size;
    void witness(Mask changed,bool all) const {
        int n=0;
        bool used[83]{};
        for(int panel=0;panel<(all?(int)p.panels.size():1);panel++) {
            auto d=p.start(deck,frame,panel);
            Text wire(p.panels[panel].begin(),p.panels[panel].begin()+frame);
            for(int j=frame;j<(int)p.panels[panel].size();j++) {
                int r=find(d.begin(),d.begin()+p.n,p.panels[panel][j])-d.begin();
                assert(r && r<p.n);
                n+=!used[r];
                used[r]=true;
                wire.push_back(d[r]);
                swap(d[0],d[r]);
                auto prev=d;
                int dir=c.standard[r]^int((changed>>r)&1);
                for(int i=1;i<p.n;i++) {
                    int x=i,y=q[rev?p.n-1-r:r-1][i-1]+1;
                    if(dir) swap(x,y);
                    d[x]=prev[y];
                }
            }
            assert(wire==p.panels[panel]);
        }
        assert(n<=width);
    }
};
struct Binding {
    const Problem &s;
    const Lists &m;
    Tree &t;
    Data out{};
    U value[83]{};
    void visit(int i,int unused,int remain) {
        auto e=t.edges[i];
        const State &d=t.after[e.parent];
        int r=(const U*)memchr(d.v,e.glyph,83)-d.v;
        if(!r || (!value[r] && unused==s.p.n-1-s.width)) {
            out.record(e.when,volume[unused][remain],!r);
            return;
        }
        if(i+1==t.size) {
            out.record(0,volume[unused][remain]);
            return;
        }
        if(value[r]) {
            t.after[i]=m.move(d,r,value[r]-1);
            visit(i+1,unused,remain);
        } else {
            for(int delta=0;delta<=(remain>0);delta++) {
                int dir=s.c.standard[r]^delta;
                value[r]=dir+1;
                t.after[i]=m.move(d,r,dir);
                visit(i+1,unused-1,remain-delta);
            }
            value[r]=0;
        }
    }
    void run() {
        t.after[0]=aslist(s.p.start(s.deck,s.frame));
        visit(1,s.p.n-1,s.c.radius);
        assert(out.total==volume[s.p.n-1][s.c.radius]);
    }
};

// A prefix with j exceptional discovery ordinals is followed to its end
// under the default rule. Spawn a descendant only at the next exception.
// Every resulting combination has one unique last exception (or none).
struct Ordinals {
    const Problem &s;
    const Positions &m;
    State initial;
    Data out{};
    explicit Ordinals(const Problem &s,const Positions &m):s(s),m(m),initial(m.reset(s.p,s.deck,s.frame)) {}
    void extend(State pos,int panel,int at,int clock,Mask seen,Mask changed,int count,int cost) {
        for(;panel<(int)s.p.panels.size();panel++,pos=initial,at=s.frame) {
            auto &v=s.p.panels[panel];
            for(;at<(int)v.size();at++) {
                int r=pos.v[v[at]];
                ++clock;
                if(!(seen&flag(r))) {
                    if(!r || count==s.width) {
                        finish(clock,count,cost,changed,!r);
                        return;
                    }
                    if(clock==s.size) {
                        finish(0,count,cost,changed,false);
                        return;
                    }
                    seen|=flag(r);
                    ++count;
                    if(cost<s.c.radius) {
                        State child=m.advance(pos,r,1-s.c.standard[r]);
                        extend(child,panel,at+1,clock,seen,changed|flag(r),count,cost+1);
                    }
                }
                pos=m.advance(pos,r,s.c.standard[r]^int((changed>>r)&1));
            }
        }
        finish(0,count,cost,changed,false);
    }
    void finish(int t,int used,int cost,Mask changed,bool bar) {
        I amount=0;
        for(int j=0;j<=s.c.radius-cost;j++) amount+=binom[s.p.n-1-used][j];
        out.record(t,amount,bar);
        if(!t || t>(int)s.p.panels[0].size()-s.frame) s.witness(changed,!t);
    }
    void run() {
        extend(initial,0,s.frame,0,0,0,0,0);
        assert(out.total==volume[s.p.n-1][s.c.radius]);
    }
};

void controls(const vector<Table> &v,const vector<Center> &modes) {
    I tiny=0,possible=0;
    Packet p{};
    p.n=5;
    p.initial[0]={0,1,2,3,4};
    p.panels={{0,0,0},{0,0}};
    Table q{};
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) q[i][j]=(i+1+j)%4;
    for(int rev:{0,1}) {
        Lists m(q,rev,5);
        Positions pos(q,rev,5);
        for(int x=0;x<3125;x++) {
            int y=x;
            for(auto &t:p.panels) for(U &g:t) {g=y%5;y/=5;}
            Tree tree(p,0);
            for(int d=0;d<=3;d++) {
                Center ctr({4,6},d);
                Problem test{p,q,0,0,rev,3,ctr,5};
                Binding a{test,m,tree};
                Ordinals b(test,pos);
                a.run();b.run();
                Data brute;
                for(Word w=0;w<16;w++) if(__builtin_popcount(w^6)<=d) {
                    auto z=pos.check(p,0,0,{4,w},3);
                    brute.record(z.end,1,z.end && !z.slot);
                    ++tiny;
                    possible+=!z.end;
                }
                assert(brute.agrees(a.out) && brute.agrees(b.out));
            }
        }
    }
    ifstream f("exception_plants",ios::binary);
    for(int i=0;i<80;i++) {
        int w=read_byte(f),rev=read_byte(f),deck=read_byte(f),frame=read_byte(f),mode=read_byte(f);
        Packet t;
        t.read(f);
        int n=0;
        for(auto &v:t.panels) n+=v.size()-frame;
        Tree tree(t,frame);
        Problem test{t,v[w],deck,frame,rev,37,modes[mode],n};
        Lists m(v[w],rev);
        Positions pos(v[w],rev);
        Binding a{test,m,tree};
        Ordinals b(test,pos);
        a.run();b.run();
        assert(a.out.agrees(b.out) && a.out.hist[0]>0);
    }
    assert(f.get()==-1);
    cout<<"test "<<tiny<<" "<<possible<<" 80"<<endl;
}
int main() {
    counts();
    auto v=tables();
    vector<Center> modes={Center({1,0},3),Center({1,1},3)};
    for(auto &k:keywords()) modes.emplace_back(k.bits,2);
    for(int i=0;i<10;i++) for(int j=0;j<i;j++) {
        int d=0;
        for(int k=1;k<=82;k++) d+=modes[i].standard[k]!=modes[j].standard[k];
        assert(d>modes[i].radius+modes[j].radius);
    }
    controls(v,modes);
    Timer a(600),b(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        array<Data,10> reports{};
        I e1[10]{};
        for(auto &q:v) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            b.start();
            Positions pos(q,rev);
            b.stop();
            for(int frame:{1,3}) {
                a.start();
                Tree tree(p,frame);
                int n=0;
                for(auto &v:p.panels) n+=v.size()-frame;
                a.stop();
                for(int deck:{0,1}) for(int k=0;k<10;k++) {
                    Problem test{p,q,deck,frame,rev,37,modes[k],n};
                    a.start();
                    Binding x{test,m,tree};
                    x.run();
                    a.stop();
                    b.start();
                    Ordinals y(test,pos);
                    y.run();
                    b.stop();
                    assert(x.out.agrees(y.out));
                    reports[k].add(x.out);
                    auto &h=x.out.hist;
                    e1[k]+=h[0]+accumulate(h.begin()+1+p.panels[0].size()-frame,h.end(),I(0));
                }
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu;
        int k=0;
        for(auto &row:reports) {
            cout<<" "<<row.total<<","<<row.leaves<<","<<row.bars<<","<<e1[k++]<<","<<row.hist[0]<<","<<row.stop;
            if(!id) for(int i=1;i<=row.stop;i++) cout<<","<<row.hist[i];
        }
        cout<<endl;
    }
}
