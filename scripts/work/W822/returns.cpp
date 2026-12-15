#include "returns.hpp"

using Spelling=array<Setting,30>;
Spelling make_actions(const Table &q,int rev,const Text &slots) {
    Spelling rows{};
    for(int i=0;i<(int)slots.size();i++) {
        int r=slots[i];
        const auto &perm=q[rev?82-r:r-1];
        for(int j=0;j<82;j++) {
            rows[i].q[0][j+1]=perm[j]+1;
            rows[i].q[1][perm[j]+1]=j+1;
        }
    }
    return rows;
}

// Return 0 for no X4 <= 4, otherwise earliest start 1..4. Use actual cards.
int physical(Deck d,const Spelling &rows,const Text &slots,Bits bits,
             const Window &x,U alternative) {
    auto other=d;
    int run=0;
    for(int i=0;i<8;i++) {
        int a=x[i],b=i?a:alternative;
        int r=slots[a],s=slots[b];
        if(!i) assert(d[r]!=other[s]);
        run=d[r]==other[s]?run+1:0;
        if(run==4) return i-3;
        d=rows[a].move(d,r,bits(r));
        other=rows[b].move(other,s,bits(s));
    }
    return 0;
}

void controls(const vector<Table> &v,const Keywords &keys,const Deck &d) {
    I tiny=0,positive=0,total=0;
    // Embed a five-card system, with untouched fixed cards after its tail.
    Table table{};
    for(int i=0;i<82;i++) {
        iota(table[i].begin(),table[i].end(),0);
        rotate(table[i].begin(),table[i].begin()+i%4,table[i].begin()+4);
    }
    Text slots={1,2,3,4};
    for(int mode=0;mode<4;mode++) {
        int rev=mode%2;
        if(mode==2) for(auto &row:table) iota(row.begin(),row.end(),0);
        Bits bits{4,5};
        auto rows=make_actions(table,rev,slots);
        Pull x(table,rev,bits,slots);
        Push y(table,rev,bits,slots);
        for(int i=0;i<65536;i++) {
            Window w;
            for(int j=0;j<8;j++) w[j]=i>>(2*j)&3;
            auto hit=x.test(w);
            assert(hit==y.finish(w,y.prefix(w)));
            for(int a=0;a<4;a++) if(a!=w[0]) {
                int k=physical(d,rows,slots,bits,w,a);
                for(int l=1;l<=4;l++) assert((k==l)==bool(hit[l-1]&(1u<<a)));
                positive+=k>0;
                ++tiny;
            }
        }
    }
    assert(positive);
    for(int i=0;i<167;i++) for(int rev:{0,1}) {
        auto &key=keys[i%8];
        auto &s=key.slots[(i/8)%4];
        int n=s.size();
        auto rows=make_actions(v[i],rev,s);
        Pull x(v[i],rev,key.bits,s);
        Push y(v[i],rev,key.bits,s);
        for(int j=0;j<n;j++) {
            Window w;
            for(int k=0;k<8;k++) w[k]=(j+2*k*k+i*k)%n;
            auto hit=x.test(w);
            assert(hit==y.finish(w,y.prefix(w)));
            for(int a=0;a<n;a++) if(a!=j) {
                int k=physical(d,rows,s,key.bits,w,a);
                for(int l=1;l<=4;l++) assert((k==l)==bool(hit[l-1]&(1u<<a)));
                ++total;
            }
        }
    }
    cout<<"test "<<tiny<<" "<<positive<<" "<<total<<endl;
}

int main() {
    auto banks=tables();
    auto keys=keywords();
    ifstream readers("named",ios::binary);
    for(auto &kw:keys) for(auto &slots:kw.slots) {
        Text named=slots;
        for(auto &r:named) r=read_byte(readers);
        Text copy=named;
        sort(copy.begin(),copy.end());
        assert(copy==slots);
        slots=named;
    }
    assert(readers.get()==-1);
    ifstream packets("packet0",ios::binary);
    Packet p;
    p.read(packets);
    controls(banks,keys,p.initial[0]);
    Timer left(600),right(600);
    for(int lang=0;lang<2;lang++) {
        Book book(readtext(lang?"FI":"EN"));
        int n=lang?30:27;
        int length=int(book.first.size())-1;
        vector<Matches> expected(length);
        vector<unsigned> offsets;
        for(int i=0;i<length;i++) {
            auto &w=book.sorted[book.first[i]].x;
            if(!i || memcmp(w.data(),book.sorted[book.first[i-1]].x.data(),5)) offsets.push_back(i);
        }
        offsets.push_back(length);
        cout<<"book "<<n<<" "<<book.text.size()<<" "<<length<<" "<<offsets.size()-1<<endl;
        for(int key=0;key<8;key++) for(int spread:{0,1}) {
            const auto &slots=keys[key].slots[2*lang+spread];
            auto bits=keys[key].bits;
            Hits result;
            I direct_replay=0,baseline=0;
            for(int i=0;i<167;i++) for(int rev:{0,1}) {
                left.start();
                Pull x(banks[i],rev,bits,slots);
                for(int j=0;j<length;j++) expected[j]=x.test(book.sorted[book.first[j]].x);
                left.stop();
                right.start();
                Push y(banks[i],rev,bits,slots);
                auto rows=make_actions(banks[i],rev,slots);
                bool nonempty=false;
                for(int k=0;k+1<(int)offsets.size();k++) {
                    const auto &head=book.sorted[book.first[offsets[k]]].x;
                    auto prefix=y.prefix(head);
                    for(unsigned j=offsets[k];j<offsets[k+1];j++) {
                        const auto &sample=book.sorted[book.first[j]];
                        auto hit=y.finish(sample.x,prefix);
                        assert(hit==expected[j]);
                        unsigned mask=hit[0]|hit[1]|hit[2]|hit[3];
                        if(!mask) continue;
                        nonempty=true;
                        assert(!(mask&(1u<<sample.x[0])));
                        result.contexts+=__builtin_popcount(mask);
                        for(int t=0;t<4;t++) result.count[t]+=I(__builtin_popcount(hit[t]))*(book.first[j+1]-book.first[j]);
                        for(int l=book.first[j];l<book.first[j+1];l++) {
                            int start=book.sorted[l].start;
                            for(int b:{0,1}) for(int frame:{1,3}) {
                                // Frames are external unchanged fields. Replay full burn-in.
                                Deck d=p.start(b,frame);
                                for(int u=start;u<start+20;u++) {
                                    int letter=book.text[u],r=slots[letter];
                                    d=rows[letter].move(d,r,bits(r));
                                }
                                for(unsigned rest=mask;rest;rest&=rest-1) {
                                    int a=__builtin_ctz(rest);
                                    int t=physical(d,rows,slots,bits,sample.x,a);
                                    assert(t && (hit[t-1]&(1u<<a)));
                                    ++direct_replay;
                                }
                            }
                        }
                    }
                }
                result.nonempty+=nonempty;
                baseline+=I(book.sorted.size())*(n-1);
                right.stop();
            }
            assert(direct_replay==4*accumulate(result.count.begin(),result.count.end(),I(0)));
            cout<<"cell "<<n<<" "<<key<<" "<<spread<<" "<<baseline;
            result.print();
            cout<<" "<<direct_replay<<" "<<left.cpu<<" "<<right.cpu<<endl;
        }
    }
}
