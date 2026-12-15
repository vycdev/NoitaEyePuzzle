#include "prefix.hpp"
#include "positions.hpp"

// Independent tiny truth sets. Produce every pair of panels by spelling
// a slot sequence from the common start, and mark the smallest alphabet.
array<int,1024> oracle(const Table &q,int rev,Bits bits) {
    array<int,1024> minima;
    minima.fill(4);
    for(int path=0;path<243;path++) {
        int mask=0,text=0,base=1;
        array<int,4> d;
        int x=path;
        for(int i=0;i<5;i++) {
            if(!i || i==3) d={0,1,2,3};
            int r=1+x%3;
            x/=3;
            mask|=1<<r;
            text+=base*d[r];
            base*=4;
            int k=rev?3-r:r-1;
            int z=(r-1)%bits.length;
            auto newdeck=d;
            newdeck[0]=d[r];
            d[r]=d[0];
            for(int j=0;j<3;j++) {
                int a=j+1,b=q[k][j]+1;
                if((bits.word/(1<<z))%2) swap(a,b);
                newdeck[a]=d[b];
            }
            d=newdeck;
        }
        assert(minima[text]==4);
        minima[text]=__builtin_popcount(mask);
    }
    return minima;
}

void tiny() {
    vector<array<U,3>> perms;
    array<U,3> a={0,1,2};
    do { perms.push_back(a); } while(next_permutation(a.begin(),a.end()));
    I total=0,ok=0,bar=0,cross=0;
    for(int code=0;code<216;code++) {
        Table q{};
        int k=code;
        for(int r=0;r<3;r++) {
            copy(perms[k%6].begin(),perms[k%6].end(),q[r].begin());
            k/=6;
        }
        for(int rev:{0,1}) {
            Lists lists(q,rev,4);
            Positions pos(q,rev,4);
            vector<array<int,1024>> truth;
            for(int L=1;L<=3;L++) for(Word w=0;w<(1u<<L);w++) truth.push_back(oracle(q,rev,{L,w}));
            Packet p{};
            p.n=4;
            p.initial[0]={0,1,2,3};
            p.panels={{0,0,0},{0,0}};
            for(int text=0;text<1024;text++) {
                int x=text;
                for(auto &v:p.panels) for(U &c:v) { c=x%4; x/=4; }
                Tree tree(p,0);
                for(int width=1;width<=3;width++) {
                    Search scan{lists,tree,width};
                    int i=0;
                    for(int L=1;L<=3;L++) {
                        Result out[8];
                        scan.run(p.initial[0],L,out);
                        for(Word w=0;w<(1u<<L);w++) {
                            auto z=pos.check(p,0,0,{L,w},width);
                            assert(z==out[w] && (z.end==0)==(truth[i][text]<=width));
                            ++i;
                            ++total;
                            ok+=!z.end;
                            bar+=z.end&&!z.slot;
                            if(z.end>3 && z.slot) {
                                Packet single=p;
                                single.panels.erase(single.panels.begin());
                                cross+=!pos.check(single,0,0,{L,w},width).end;
                            }
                        }
                    }
                }
            }
        }
    }
    assert(cross && bar && total==216LL*2*1024*3*14);
    cout<<"tiny "<<total<<" "<<ok<<" "<<bar<<" "<<cross<<"\n";
}

void plants() {
    auto banks=tables();
    auto keys=keywords();
    ifstream f("plants",ios::binary);
    I total=0,complete=0,letters=0,lit=0;
    for(int k=0;k<48;k++) {
        int table=read_byte(f),rev=read_byte(f),b=read_byte(f),frame=read_byte(f),key=read_byte(f);
        Bits word=readbits(f);
        Packet p;
        p.read(f);
        auto &q=banks[table];
        Lists lists(q,rev);
        Positions pos(q,rev);
        Tree tree(p,frame);
        Search scan{lists,tree,37};
        Text actual,expected;
        for(auto &v:p.panels)
            for(int j=frame;j<(int)v.size();j++) expected.push_back(read_byte(f));
        auto z=pos.check(p,b,frame,word,37,&actual);
        assert(!z.end && actual==expected);
        replay(q,rev,p,b,frame,word,actual);
        letters+=actual.size();
        if(key<255) {
            ++lit;
            auto kw=keys[key/4];
            auto slots=kw.slots[key%4];
            assert(kw.bits.word==word.word && kw.bits.length==word.length);
            int i=0;
            for(int panel=0;panel<9;panel++) {
                Text ranks;
                auto a=literal_lists(lists,p,b,frame,panel,word,slots,&ranks);
                assert(a.r==255 && a==pos.literal(p,b,frame,panel,word,slots));
                for(U j:ranks) assert(slots[j]==expected[i++]);
            }
            assert(i==(int)actual.size());
        }
        auto d=p.start(b,frame);
        Result single;
        scan.run(d,word.length,&single,&word);
        assert(single==z);
        for(int L=1;L<=10;L++) {
            Result row[1024];
            scan.run(d,L,row);
            if(L==word.length) assert(row[word.word]==z);
            for(Word w=0;w<(1u<<L);w++) {
                auto check=pos.check(p,b,frame,{L,w},37);
                assert(check==row[w]);
                ++total;
                if(!check.end) {
                    Text path;
                    pos.check(p,b,frame,{L,w},37,&path);
                    replay(q,rev,p,b,frame,{L,w},path);
                    ++complete;
                }
            }
        }
    }
    assert(f.get()==-1 && lit==24);
    cout<<"plants 48 "<<letters<<" "<<lit<<" "<<total<<" "<<complete<<"\n";
}
int main() {
    double start=now();
    tiny();
    plants();
    cout<<"cpu "<<now()-start<<"\n";
}
