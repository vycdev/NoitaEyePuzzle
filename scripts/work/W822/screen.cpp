#include "prefix.hpp"
#include "positions.hpp"

// Emit compact histograms and stream the matched decisions to the driver
// for hashing. No anonymous assignments or paths in the saved receipts.
struct Group {
    I n=0,e1=0,both=0,bars=0;
    map<int,I> hist;
    void see(int end,int size,bool bar) {
        ++n;
        ++hist[end];
        bars+=bar;
        e1+=!end || end>size;
        both+=!end;
    }
    void write(ostream &out,const string &g) const {
        out<<g<<" "<<n<<" "<<e1<<" "<<both<<" "<<bars;
        for(auto [t,k]:hist) out<<" "<<t<<"="<<k;
        out<<"\n";
    }
};
int root(Bits b) {
    for(int p=1;p<b.length;p++) if(b.length%p==0) {
        bool ok=true;
        for(int i=p;i<b.length;i++)
            if(((b.word>>i)^(b.word>>(i%p)))&1) ok=false;
        if(ok) return p;
    }
    return b.length;
}
struct Cell {
    int w,rev,b,frame;
};
int main(int argc,char **argv) {
    assert(argc==4);
    int id=stoi(argv[1]);
    Timer left(stod(argv[2])),right(stod(argv[3]));
    auto banks=tables();
    auto keys=keywords();
    string path="packet"+to_string(id);
    ifstream in(path,ios::binary);
    Packet p;
    p.read(in);
    assert(in.get()==-1);
    ofstream summary("counts.txt");
    I checked=0,visits=0,splits=0,leaves=0;
    vector<Bits> words;
    vector<int> periods;
    for(int L=1;L<=10;L++) for(Word w=0;w<(1u<<L);w++) {
        words.push_back({L,w});
        periods.push_back(root(words.back()));
    }
    for(auto &k:keys) if(k.bits.length>10) {
        words.push_back(k.bits);
        periods.push_back(root(k.bits));
    }
    assert(words.size()==2049);
    Group literal[8][4],shorts[11][11],longs[3],bywidth[3],byarm[2][2][2];
    vector<Text> done;
    // Finish the literal menu first. Every panel tested independently.
    for(int phase=0;phase<=1;phase++) {
        for(int w=0;w<167;w++) for(int rev=0;rev<2;rev++) {
            const Table &q=banks[w];
            left.start();
            Lists m(q,rev);
            left.stop();
            right.start();
            Positions pos(q,rev);
            right.stop();
            for(int b:{0,1}) for(int frame:{1,3}) {
                int size=p.panels[0].size()-frame;
                if(!phase) {
                    for(int k=0;k<8;k++) for(int layout=0;layout<4;layout++) {
                        Bits bits=keys[k].bits;
                        const Text &slots=keys[k].slots[layout];
                        left.start();
                        array<Literal,9> a;
                        Text prefix[9];
                        for(int j=0;j<9;j++)
                            a[j]=literal_lists(m,p,b,frame,j,bits,slots,&prefix[j]);
                        left.stop();
                        right.start();
                        for(int j=0;j<9;j++) {
                            assert(a[j]==pos.literal(p,b,frame,j,bits,slots));
                            Text physical;
                            for(U rank:prefix[j]) physical.push_back(slots[rank]);
                            assert(physical.size()==a[j].t);
                            replay(q,rev,p,b,frame,bits,physical,j);
                            bool ok=a[j].r==255;
                            if(ok) {
                                summary<<"read "<<w<<" "<<rev<<" "<<b<<" "<<frame<<" "<<k<<" "<<layout<<" "<<j;
                                for(U rank:prefix[j]) summary<<" "<<int(rank);
                                summary<<"\n";
                            }
                            literal[k][layout].see(ok?0:a[j].t+1,1000,a[j].r==0);
                        }
                        right.stop();
                        cout.write((const char*)a.data(),sizeof(a));
                    }
                    continue;
                }
                left.start();
                Tree tree(p,frame);
                Search scan{m,tree,37};
                auto d=p.start(b,frame);
                vector<Result> row(words.size());
                int i=0;
                for(int L=1;L<=10;L++) {
                    scan.run(d,L,row.data()+i);
                    i+=1<<L;
                }
                for(;i<(int)words.size();i++) scan.run(d,words[i].length,&row[i],&words[i]);
                visits+=scan.visits;
                splits+=scan.splits;
                leaves+=scan.leaves;
                left.stop();
                right.start();
                for(int j=0;j<i;j++) {
                    auto z=pos.check(p,b,frame,words[j],37);
                    assert(z==row[j]);
                    if(!z.end || z.end>size) {
                        Text seq;
                        assert(z==pos.check(p,b,frame,words[j],37,&seq));
                        replay(q,rev,p,b,frame,words[j],seq);
                        ++checked;
                    }
                }
                right.stop();
                cout.write((const char*)row.data(),sizeof(Result)*row.size());
                for(int j=0;j<i;j++) {
                    auto z=row[j];
                    bool bar=z.end && !z.slot;
                    if(j>=2046) longs[j-2046].see(z.end,size,bar);
                    else {
                        shorts[words[j].length][periods[j]].see(z.end,size,bar);
                        bywidth[0].see(z.over27,size,bar);
                        bywidth[1].see(z.over30,size,bar);
                        bywidth[2].see(z.end,size,bar);
                        byarm[rev][b][frame/2].see(z.end,size,bar);
                    }
                }
            }
        }
        summary.flush();
        assert(summary && cout);
    }
    for(int k=0;k<8;k++) for(int j=0;j<4;j++)
        literal[k][j].write(summary,"literal/"+to_string(k)+"/"+to_string(j));
    for(int l=1;l<=10;l++) for(int p=1;p<=l;p++) if(shorts[l][p].n)
        shorts[l][p].write(summary,"length/"+to_string(l)+"/"+to_string(p));
    for(int k=0;k<3;k++) {
        longs[k].write(summary,"long/"+to_string(k+5));
        bywidth[k].write(summary,"width/"+to_string(k==0?27:k==1?30:37));
    }
    for(int i:{0,1}) for(int j:{0,1}) for(int k:{0,1})
        byarm[i][j][k].write(summary,"arm/"+to_string(i)+"/"+to_string(j)+"/"+to_string(1+2*k));
    summary<<"counts "<<visits<<" "<<splits<<" "<<leaves<<" "<<checked<<"\n"
           <<setprecision(10)<<"cpu "<<left.cpu<<" "<<right.cpu<<"\n";
}
