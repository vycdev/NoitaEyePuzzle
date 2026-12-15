#include "lookahead.hpp"

// This follow-up starts fresh even between E1, W1 and E2. There is no
// dependence between trials on different panels, including reader sets.
struct Entry {Bits bits;int weight;};
vector<Entry> menu() {
    vector<Entry> out;
    for(int k=1;k<=10;k++) for(Word v=0;v<(1u<<k);v++) {
        int p=1;
        for(;p<=k;p++) if(k%p==0) {
            Word q=(v&((1u<<p)-1))*(((1u<<k)-1)/((1u<<p)-1));
            if(q==v) break;
        }
        if(p==k) out.push_back({{k,v},10/k});
    }
    for(auto &k:keywords()) if(k.bits.length>10) out.push_back({k.bits,1});
    int total=0;
    for(auto &entry:out) total+=entry.weight;
    assert(total==2049 && out.size()==1969);
    return out;
}
struct End {
    U time,slot;
    bool operator==(const End &b) const {return time==b.time && slot==b.slot;}
};
struct Row {
    I live=0,all=0,bars=0;
    int last=0;
    void add(End z,int weight) {
        live+=weight*(!z.time);
        all+=weight;
        bars+=weight*(z.time && !z.slot);
        last=max(last,int(z.time));
    }
    void show() const {cout<<" "<<all<<","<<live<<","<<bars<<","<<last;}
};
struct PhysicalScan {
    State gather[83][2];
    explicit PhysicalScan(const Table &q,int rev) {
        Lists m(q,rev);
        for(int r=1;r<83;r++) for(int bit=0;bit<=1;bit++) {
            auto &a=gather[r][bit];
            a=m.gather[r][bit];
            a.v[0]=r;
            auto at=find(a.v+1,a.v+83,r);
            assert(at!=a.v+83);
            *at=0;
        }
    }
    End test(State d,const State **action,const Text &v,int frame) const {
        int count=0;
        bool used[83]{};
        for(int i=frame;i<(int)v.size();i++) {
            int r=locate(d,v[i]);
            if(!used[r]) {
                if(!r || ++count>37) return {U(1+i-frame),U(r)};
                used[r]=true;
            }
            State next;
            index_list(next,d,*action[r]);
            d=next;
        }
        return {0,0};
    }
};
End by_position(State pos,const State **map,const Text &v,int frame) {
    // Each set bit denotes an unused slot. Slot zero is always barred.
    __uint128_t free=~__uint128_t(1);
    int left=37;
    int t=0;
    for(auto it=v.begin()+frame;it!=v.end();++it) {
        ++t;
        U r=pos.v[*it];
        if(!r) return {U(t),0};
        auto one=__uint128_t(1)<<r;
        if(free&one) {
            if(!left) return {U(t),r};
            --left;
            free^=one;
        }
        State next;
        index_list(next,*map[r],pos);
        pos=next;
    }
    return {0,0};
}

void controls(const vector<Table> &v,const vector<Entry> &words) {
    ifstream f("packet0",ios::binary);
    Packet p;
    p.read(f);
    int total=0;
    for(int i=0;i<167;i++) for(int rev:{0,1}) {
        PhysicalScan a(v[i],rev);
        Positions b(v[i],rev);
        auto word=words[(29*i+rev)%words.size()].bits;
        const State *d[83]{},*s[83]{};
        for(int r=1;r<=82;r++) {
            d[r]=&a.gather[r][word(r)];
            s[r]=&b.scatter[r][word(r)];
        }
        int frame=1+2*(i%2),deck=(i/2)%2;
        int panel=i%9;
        auto initial=p.start(deck,frame,panel);
        auto loc=b.reset(p,deck,frame,panel);
        int x=(37*i+rev)%82;
        Text wire(p.panels[panel].begin(),p.panels[panel].begin()+frame);
        auto decklist=initial;
        for(int j=0;j<100;j++) {
            int r=1+(x+3*(j%37))%82;
            wire.push_back(decklist[r]);
            Setting move{};
            auto &row=v[i][rev?82-r:r-1];
            for(int k=0;k<82;k++) {
                move.q[0][k+1]=1+row[k];
                move.q[1][1+row[k]]=k+1;
            }
            decklist=move.move(decklist,r,word(r));
        }
        for(int bad:{0,1}) {
            int r=1+(x+3*37)%82;
            if(bad) wire.push_back(decklist[r]);
            auto z=a.test(aslist(initial),d,wire,frame);
            assert(z==by_position(loc,s,wire,frame));
            assert(z.time==bad*101 && z.slot==bad*r);
            ++total;
        }
    }
    cout<<"test "<<total<<endl;
}

int main() {
    auto v=tables();
    auto entries=menu();
    controls(v,entries);
    Timer a(600),b(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        Row rows[8][2][2]{};
        vector<array<End,8>> expected(entries.size());
        for(auto &q:v) for(int rev:{0,1}) {
            a.start();
            PhysicalScan lists(q,rev);
            a.stop();
            b.start();
            Positions pos(q,rev);
            b.stop();
            for(int frame:{1,3}) for(int deck:{0,1}) {
                a.start();
                State initial=aslist(p.start(deck,frame));
                for(int j=1;j<9;j++) assert(initial==aslist(p.start(deck,frame,j)));
                for(int i=0;i<(int)entries.size();i++) {
                    const State *actions[83]{};
                    for(int r=1;r<=82;r++) actions[r]=&lists.gather[r][entries[i].bits(r)];
                    for(int panel=1;panel<9;panel++)
                        expected[i][panel-1]=lists.test(initial,actions,p.panels[panel],frame);
                }
                a.stop();
                b.start();
                State loc=pos.reset(p,deck,frame);
                for(int i=(int)entries.size()-1;i>=0;i--) {
                    auto bits=entries[i].bits;
                    const State *maps[83]{};
                    for(int r=82;r>0;r--)
                        maps[r]=&pos.scatter[r][(bits.word>>((r-1)%bits.length))%2];
                    for(int panel=8;panel>0;panel--) {
                        auto z=by_position(loc,maps,p.panels[panel],frame);
                        assert(z==expected[i][panel-1]);
                        if(!z.time) {
                            Packet solo=p;
                            solo.panels={p.panels[panel]};
                            Text path;
                            assert(!pos.check(solo,deck,frame,bits,37,&path).end);
                            replay(q,rev,solo,deck,frame,bits,path);
                        }
                        rows[panel-1][frame/2][bits.length>10].add(z,entries[i].weight);
                    }
                }
                b.stop();
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu;
        for(auto &panel:rows) for(auto &frame:panel) for(auto &group:frame) group.show();
        cout<<endl;
    }
}
