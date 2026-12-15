#include "prefix.hpp"
#include "positions.hpp"

// Counts saturate at the incumbent upper bound. An empty set reports n.
struct Minima {
    int e1,joint;
    bool operator==(const Minima &m) const {return e1==m.e1 && joint==m.joint;}
};
struct Work {
    I trials=0,steps=0,updates=0;
};
vector<Bits> primitive() {
    vector<Bits> out;
    set<array<U,82>> words;
    for(int l=1;l<=10;l++) for(Word v=0;v<(1u<<l);v++) {
        Bits b{l,v};
        array<U,82> a;
        for(int i=1;i<=82;i++) a[i-1]=b(i);
        if(words.insert(a).second) out.push_back(b);
    }
    assert(out.size()==1966);
    return out;
}

// Route A. Keep whole decks, scan panels in reverse order after E1.
// Specialize the list lookup to an exchange and gather in a single map.
struct Gather {
    State q[83][2];
    explicit Gather(const Lists &lists,int n) {
        for(int r=1;r<n;r++) for(int b:{0,1}) {
            q[r][b]=lists.gather[r][b];
            for(int j=0;j<n;j++) {
                U &k=q[r][b].v[j];
                if(k==0) k=r;
                else if(k==r) k=0;
            }
        }
    }
};
template<bool positions>
void reduce(const Packet &p,int deck,int frame,const Table &q,int rev,
            const vector<Bits> &words,Minima &best,Work &cost) {
    // Pre-build the two maps independently. Only the active one participates.
    State init;
    State moves[83][2];
    if constexpr(positions) {
        Positions pos(q,rev,p.n);
        init=pos.reset(p,deck,frame);
        memcpy(moves,pos.scatter,sizeof(moves));
    } else {
        Gather lists(Lists(q,rev,p.n),p.n);
        init=aslist(p.start(deck,frame));
        memcpy(moves,lists.q,sizeof(moves));
    }
    for(int wi=0;wi<(int)words.size();wi++) {
        Bits bits=words[positions?words.size()-1-wi:wi];
        const State *action[83]={};
        for(int r=1;r<p.n;r++) action[r]=&moves[r][bits(r)];
        bool used[83]{};
        int width=0;
        ++cost.trials;
        for(int j=0;j<(int)p.panels.size();j++) {
            State d=init;
            const auto &v=p.panels[positions || !j ? j:p.panels.size()-j];
            for(int t=frame;t<(int)v.size();t++) {
                int r;
                if constexpr(positions) r=d.v[v[t]];
                else r=(const U*)memchr(d.v,v[t],p.n)-d.v;
                if(!r || (!used[r] && ++width>=best.joint)) {
                    cost.steps+=t+1-frame;
                    goto next_word;
                }
                used[r]=true;
                State z;
                if constexpr(positions) index_list(z,*action[r],d);
                else index_list(z,d,*action[r]);
                d=z;
            }
            cost.steps+=v.size()-frame;
            if(!j && width<best.e1) {
                best.e1=width;
                ++cost.updates;
                Packet first=p;
                first.panels.resize(1);
                Text reads;
                assert(!Positions(q,rev,p.n).check(first,deck,frame,bits,width,&reads).end);
                assert((int)set<U>(reads.begin(),reads.end()).size()==width);
                replay(q,rev,first,deck,frame,bits,reads);
            }
        }
        assert(width<best.joint);
        best.joint=width;
        ++cost.updates;
        {
            Text reads;
            assert(!Positions(q,rev,p.n).check(p,deck,frame,bits,width,&reads).end);
            assert((int)set<U>(reads.begin(),reads.end()).size()==width);
            replay(q,rev,p,deck,frame,bits,reads);
        }
        next_word:;
    }
}

void check(const Packet &p,int b,int frame,const Table &q,int rev,const vector<Bits> &words) {
    Work cost;
    Minima a{p.n,p.n},c=a,d=a;
    reduce<false>(p,b,frame,q,rev,words,a,cost);
    reduce<true>(p,b,frame,q,rev,words,c,cost);
    for(auto bits:words) {
        set<int> used;
        bool legal=true;
        for(int panel=0;panel<(int)p.panels.size() && legal;panel++) {
            auto deck=p.start(b,frame,panel);
            auto &v=p.panels[panel];
            for(int j=frame;j<(int)v.size();j++) {
                int r=find(deck.begin(),deck.end(),v[j])-deck.begin();
                if(!r) {legal=false;break;}
                used.insert(r);
                swap(deck[0],deck[r]);
                auto prev=deck;
                for(int i=1;i<p.n;i++) {
                    int x=i,y=q[rev?p.n-1-r:r-1][i-1]+1;
                    if(bits(r)) swap(x,y);
                    deck[x]=prev[y];
                }
            }
            if(!panel && legal) d.e1=min(d.e1,(int)used.size());
        }
        if(legal) d.joint=min(d.joint,(int)used.size());
    }
    assert(a==c && a==d);
}

void controls(const vector<Table> &v) {
    vector<Bits> words;
    for(Word w=0;w<8;w++) words.push_back({3,w});
    Packet p{};
    p.n=4;
    p.initial[0]={0,1,2,3};
    p.panels={{0,0,0},{0,0}};
    Table q{};
    for(int i=0;i<3;i++) for(int j=0;j<3;j++) q[i][j]=(i+1+j)%3;
    for(int x=0;x<1024;x++) {
        int y=x;
        for(auto &t:p.panels) for(U &g:t) {g=y%4;y/=4;}
        for(int rev:{0,1}) check(p,0,0,q,rev,words);
    }
    ifstream f("plants",ios::binary);
    for(int i=0;i<48;i++) {
        int w=read_byte(f),rev=read_byte(f),b=read_byte(f),frame=read_byte(f);
        read_byte(f);
        auto local=words;
        local.push_back(readbits(f));
        Packet test;
        test.read(f);
        for(auto &t:test.panels) f.ignore(t.size()-frame);
        check(test,b,frame,v[w],rev,local);
    }
    assert(f.get()==-1);
    cout<<"controls 2048 48\n";
}

template<bool positions>
void scan(const vector<Table> &banks,const vector<Bits> &words,int first,int last,Timer &clock) {
    for(int id=first;id<=last;id++) {
        clock.start();
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        Minima a{83,83},l{83,83};
        Work cost;
        vector<Bits> longer;
        for(auto &k:keywords()) if(k.bits.length>10) longer.push_back(k.bits);
        for(int i=0;i<1336;i++) {
            int cell=positions?1335-i:i;
            int w=cell/8,rev=cell/4%2,b=cell/2%2,frame=1+2*(cell%2);
            reduce<positions>(p,b,frame,banks[w],rev,words,a,cost);
            reduce<positions>(p,b,frame,banks[w],rev,longer,l,cost);
            if(i%32==31) {clock.stop();clock.start();}
        }
        clock.stop();
        assert(cost.trials==1336*1969);
        cout<<id<<" "<<a.e1<<" "<<a.joint<<" "<<l.e1<<" "<<l.joint<<" "<<cost.trials
            <<" "<<cost.steps<<" "<<cost.updates<<" "<<clock.cpu<<endl;
    }
}
int main(int argc,char **argv) {
    assert(argc==3);
    auto banks=tables();
    auto words=primitive();
    if(string(argv[1])=="test") {controls(banks); return 0;}
    bool nulls=string(argv[2])=="comparisons";
    Timer clock(nulls?600:1500);
    int first=nulls?1:0,last=nulls?16:0;
    if(string(argv[1])=="list") scan<false>(banks,words,first,last,clock);
    else scan<true>(banks,words,first,last,clock);
}
