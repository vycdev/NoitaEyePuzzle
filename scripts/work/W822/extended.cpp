#include "prefix.hpp"
#include "positions.hpp"

struct Class {
    int length=0,k=0;
    Text group;
    vector<Deck> words;
    explicit Class(istream &f) {
        length=read_byte(f);
        k=read_byte(f);
        group.resize(length);
        for(U &v:group) v=read_byte(f);
        words.resize(1<<k);
        for(auto &d:words) for(int r=1;r<=82;r++) d[r]=read_byte(f);
        for(int x=0;x<(1<<k);x++) for(int r=1;r<=82;r++)
            assert(words[x][r]==(x>>group[(r-1)%length]&1));
    }
    Class():length(3),k(2),group{0,1,0},words(4) {
        for(int j=0;j<4;j++) for(int r=1;r<=82;r++) words[j][r]=j>>group[(r-1)%3]&1;
    }
    Bits expand(int i) const {
        Word w=0;
        for(int t=0;t<length;t++) w|=Word(words[i][t+1])<<t;
        return {length,w};
    }
};
struct WordCounts {
    I n=0,leaves=0,bars=0,e1=0,joint=0;
    int last=0;
    array<I,1100> hist{};
    void show(int L) const {
        cout<<" "<<L<<","<<n<<","<<leaves<<","<<bars<<","<<e1<<","<<joint<<","<<last;
        for(int i=0;i<=last;i++) cout<<","<<hist[i];
    }
};

I tree_scan(Search &scan,const Deck &d,const Class &c,Result *out) {
    scan.tree.after[0]=aslist(d);
    scan.results=out;
    scan.full=(1u<<c.k)-1;
    for(int r=1;r<=82;r++) scan.residue[r]=c.group[(r-1)%c.length];
    I before=scan.finished,leaves=scan.leaves;
    scan.visit(1,0,0,0,{});
    assert(scan.finished-before==(1<<c.k));
    return scan.leaves-leaves;
}

// Scan every fully expanded word independently, in raw panel order.
Result flat(const Positions &m,const Packet &p,State init,int frame,const Deck &a,int limit) {
    int t=0,width=0;
    Result z;
    bool seen[83]{};
    for(auto &v:p.panels) {
        State pos=init;
        for(int j=frame;j<(int)v.size();j++) {
            ++t;
            int r=pos.v[v[j]];
            if(!seen[r]) {
                seen[r]=true;
                ++width;
                if((!r || width==28) && !z.over27) z.over27=t;
                if((!r || width==31) && !z.over30) z.over30=t;
                if(!r || width>limit) {
                    z.end=t;
                    z.slot=r;
                    return z;
                }
            }
            pos=m.advance(pos,r,a[r]);
        }
    }
    return z;
}

void controls(const vector<Table> &v,const vector<Class> &cases) {
    Packet p{};
    p.n=4;
    p.initial[0]={0,1,2,3};
    p.panels={{0,0,0},{0,0}};
    Table q{};
    Class c;
    int tests=0,possible=0;
    for(int i=0;i<3;i++) for(int j=0;j<3;j++) q[i][j]=(i+j+1)%3;
    for(int rev:{0,1}) {
        Lists m(q,rev,4);
        Positions pos(q,rev,4);
        for(int s=0;s<1024;s++) {
            int x=s;
            for(auto &t:p.panels) for(U &g:t) {g=x%4;x/=4;}
            Tree tree(p,0);
            for(int width:{1,2,3}) {
                Search scan{m,tree,width};
                Result row[4];
                tree_scan(scan,p.initial[0],c,row);
                for(int w=0;w<4;w++) {
                    auto z=flat(pos,p,pos.reset(p,0,0),0,c.words[w],width);
                    assert(z==row[w] && z==pos.check(p,0,0,c.expand(w),width));
                    ++tests;
                    possible+=!z.end;
                }
            }
        }
    }
    ifstream f("extra_plants",ios::binary);
    for(int i=0;i<48;i++) {
        int wi=read_byte(f),rev=read_byte(f),deck=read_byte(f),frame=read_byte(f);
        int group=read_byte(f),x=read_byte(f);
        x+=256*read_byte(f);
        Packet t;
        t.read(f);
        auto &q=v[wi];
        auto &cls=cases[group];
        Lists m(q,rev);
        Positions pos(q,rev);
        Tree tree(t,frame);
        Search scan{m,tree,37};
        vector<Result> row(cls.words.size());
        tree_scan(scan,t.start(deck,frame),cls,row.data());
        assert(!row[x].end);
        Text reads;
        assert(!pos.check(t,deck,frame,cls.expand(x),37,&reads).end);
        replay(q,rev,t,deck,frame,cls.expand(x),reads);
        for(int j=0;j<(int)cls.words.size();j++)
            assert(row[j]==flat(pos,t,pos.reset(t,deck,frame),frame,cls.words[j],37));
    }
    assert(f.get()==-1);
    cout<<"test "<<tests<<" "<<possible<<" 48"<<endl;
}

int main() {
    auto banks=tables();
    vector<Class> cases;
    ifstream in("classes",ios::binary);
    for(int i=0;i<4;i++) cases.emplace_back(in);
    assert(in.get()==-1);
    controls(banks,cases);
    Timer a(600),b(600);
    for(int num=1;num<=17;num++) {
        if(num==17) {a=Timer(1500);b=Timer(1500);}
        int id=num%17;
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        array<WordCounts,4> tally{};
        for(auto &q:banks) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            b.start();
            Positions pos(q,rev);
            b.stop();
            for(int deck:{0,1}) for(int frame:{1,3}) {
                a.start();
                Tree tree(p,frame);
                Search scan{m,tree,37};
                auto start=p.start(deck,frame);
                a.stop();
                for(int k=0;k<4;k++) {
                    auto &cls=cases[k];
                    auto &s=tally[k];
                    a.start();
                    vector<Result> row(cls.words.size());
                    s.leaves+=tree_scan(scan,start,cls,row.data());
                    a.stop();
                    b.start();
                    State init=pos.reset(p,deck,frame);
                    for(int j=0;j<(int)cls.words.size();j++) {
                        auto z=flat(pos,p,init,frame,cls.words[j],37);
                        assert(z==row[j]);
                        ++s.n;
                        ++s.hist[z.end];
                        s.last=max(s.last,int(z.end));
                        s.bars+=z.end&&!z.slot;
                        s.joint+=!z.end;
                        if(!z.end || z.end>p.panels[0].size()-frame) {
                            ++s.e1;
                            Text reads;
                            auto bits=cls.expand(j);
                            assert(z==pos.check(p,deck,frame,bits,37,&reads));
                            replay(q,rev,p,deck,frame,bits,reads);
                        }
                    }
                    b.stop();
                }
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu;
        for(int i=0;i<4;i++) tally[i].show(cases[i].length);
        cout<<endl;
    }
}
