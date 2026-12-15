#include "prefix.hpp"
#include "positions.hpp"

// No letters, offsets or candidate paths are returned. The catalog keeps
// four membership flags (EN/FI, with 98/96 positions available) per prefix.
using Code=uint64_t;
struct CategoryNode {array<int,4> child{}; int flags=0;};
struct Catalog {
    vector<CategoryNode> nodes;
    int length;
    explicit Catalog(int length):nodes(1),length(length){}
    int edge(int parent,int c,int flags) {
        if(!nodes[parent].child[c]) {
            nodes[parent].child[c]=nodes.size();
            nodes.emplace_back();
        }
        int j=nodes[parent].child[c];
        nodes[j].flags|=flags;
        return j;
    }
    void add(Code x,int flags) {
        int node=0;
        for(int i=length-1;i>=0;i--)
            node=edge(node,(x>>(2*i))&3,flags);
    }
    void lookup(Code x,int flags) const {
        int node=0;
        for(int i=length-1;i>=0;i--) {
            node=nodes[node].child[(x>>(2*i))&3];
            assert(node && (nodes[node].flags&flags)==flags);
        }
        assert(nodes[node].flags==flags);
    }
};
struct Source {
    vector<pair<Code,int>> sorted;
    void read(const Text &book,int lang,Catalog &direct) {
        for(int i=0;i+96<=(int)book.size();i++) {
            int flags=(i+98<=(int)book.size()?5:4)<<lang;
            int last[30]{},node=0;
            Code key=0;
            for(int j=0;j<32;j++) {
                U c=book[i+j];
                int x=last[c],d=j+1-x;
                int type=!x?0:d==1?1:d<=4?2:3;
                node=direct.edge(node,type,flags);
                last[c]=j+1;
                // Second construction by an explicit backwards scan.
                int k=j-1;
                while(k>=0 && book[i+k]!=c) --k;
                int symbol=k<0?0:k==j-1?1:k>=j-4?2:3;
                key=key*4+symbol;
            }
            sorted.emplace_back(key,flags);
        }
    }
    void build(Catalog &direct,Catalog &reverse) {
        sort(sorted.begin(),sorted.end());
        int distinct[4]{};
        int top=sorted.size();
        while(top) {
            Code x=sorted[top-1].first;
            int flags=0;
            do {flags|=sorted[--top].second;} while(top && sorted[top-1].first==x);
            direct.lookup(x,flags);
            reverse.add(x,flags);
            for(int i=0;i<4;i++) distinct[i]+=flags>>i&1;
        }
        assert(direct.nodes.size()==reverse.nodes.size());
        cout<<"catalog "<<direct.nodes.size();
        for(int n:distinct) cout<<" "<<n;
        cout<<endl;
        sorted.clear();
    }
};
using Peaks=array<int,2>;
inline void update(Peaks &peaks,int flags,int frame,int depth) {
    if((flags>>(frame-1))&1) peaks[0]=max(peaks[0],depth);
    if((flags>>frame)&1) peaks[1]=max(peaks[1],depth);
}
struct Direct {
    const Catalog &trie;
    const Lists &m;
    const Text &v;
    int frame;
    Peaks peaks{};
    U last[83]{},dir[83]{};
    I calls=0;
    void walk(const State &d,int node,int t) {
        ++calls;
        int r=(const U*)memchr(d.v,v[frame+t],83)-d.v;
        if(!r) return;
        int old=last[r],gap=t+1-old;
        int c=!old?0:gap==1?1:gap<=4?2:3;
        int next=trie.nodes[node].child[c];
        if(!next) return;
        int flags=trie.nodes[next].flags;
        if(!(flags&(3<<(frame-1)))) return;
        update(peaks,flags,frame,t+1);
        if(t+1==trie.length) return;
        last[r]=t+1;
        if(!old) {
            dir[r]=0;
            walk(m.move(d,r,0),next,t+1);
            dir[r]=1;
        }
        walk(m.move(d,r,dir[r]),next,t+1);
        last[r]=old;
    }
};
I verified=0;
struct Inverse {
    const Catalog &trie;
    const Positions &m;
    const Text &v;
    int frame;
    Peaks peaks{};
    I calls=0;
    const Table *q=nullptr;
    int rev=0;
    Deck start{};
    using Mask=__uint128_t;
    void verify(Mask backward,int node) const {
        assert(q);
        Deck d=start;
        Text out(v.begin(),v.begin()+frame);
        int prev[83]{},k=0;
        for(int i=1;i<=trie.length;i++) {
            int r=find(d.begin(),d.end(),v[frame+i-1])-d.begin();
            assert(r>0 && r<=82);
            int kind=!prev[r]?0:prev[r]==i-1?1:i-prev[r]<=4?2:3;
            k=trie.nodes[k].child[kind];
            assert(k);
            prev[r]=i;
            out.push_back(d[r]);
            swap(d[0],d[r]);
            Deck prior=d;
            for(int j=1;j<=82;j++) {
                int x=j,y=(*q)[rev?82-r:r-1][j-1]+1;
                if((backward>>r)&1) swap(x,y);
                d[x]=prior[y];
            }
        }
        assert(k==node && equal(out.begin(),out.end(),v.begin()));
        ++verified;
    }
    void step(State pos,int at,int i,Mask known,Mask backward,uint32_t recent) {
        while(true) {
            ++calls;
            int r=pos.v[v[i]];
            if(!r) return;
            Mask b=Mask(1)<<r;
            bool fresh=!(known&b);
            int kind=fresh?0:(recent&255)==unsigned(r)?1:
                ((recent>>8&255)==unsigned(r) || (recent>>16&255)==unsigned(r) ||
                 (recent>>24)==unsigned(r))?2:3;
            at=trie.nodes[at].child[kind];
            if(!at) return;
            int flags=(trie.nodes[at].flags>>(frame==1?0:2))&3;
            if(!flags) return;
            ++i;
            if(flags&1) peaks[0]=max(peaks[0],i-frame);
            if(flags&2) peaks[1]=max(peaks[1],i-frame);
            if(i==frame+trie.length) {
                if(q) verify(backward,at);
                return;
            }
            recent=(recent<<8)+r;
            if(fresh) {
                known|=b;
                step(m.advance(pos,r,1),at,i,known,backward|b,recent);
            }
            pos=m.advance(pos,r,!!(backward&b));
        }
    }
};
Peaks compare(const Packet &p,int deck,int frame,const Catalog &left,const Catalog &right,
              const Lists &m,const Positions &s,Timer &a,Timer &b,I &calls,const Table *q=nullptr,int rev=0,bool audit=false) {
    a.start();
    Direct l{left,m,p.panels[0],frame};
    if(!audit) l.walk(aslist(p.start(deck,frame)),0,0);
    a.stop();
    b.start();
    Inverse r{right,s,p.panels[0],frame};
    r.q=q;r.rev=rev;r.start=p.start(deck,frame);
    r.step(s.reset(p,deck,frame),0,frame,0,0,0);
    if(audit) {b.stop();calls+=r.calls;return r.peaks;}
    b.stop();
    assert(l.peaks==r.peaks && l.calls==r.calls);
    calls+=l.calls;
    return l.peaks;
}

void tiny() {
    Catalog g(6),h(6);
    vector<array<int,6>> seq;
    for(int t=0;t<729;t++) {
        int y=t;
        array<int,6> letters{},kind{};
        Code key=0;
        for(int j=0;j<6;j++) {
            letters[j]=y%3;
            y/=3;
            int k=j-1;
            while(k>=0 && letters[j]!=letters[k]) --k;
            kind[j]=k<0?0:j-k==1?1:j-k<=4?2:3;
            key=key*4+kind[j];
        }
        g.add(key,1);
        h.add(key,1);
        seq.push_back(letters);
    }
    Table q{};
    Packet p{};
    p.n=5;
    p.initial[0]={0,1,2,3,4};
    p.panels={{0,0,0,0,0,0,0}};
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) q[i][j]=(i+1+j)%4;
    Timer a(600),b(600);
    I calls=0,passed=0;
    for(int rev:{0,1}) {
        Lists m(q,rev,5);
        Positions s(q,rev,5);
        for(int x=0;x<15625;x++) {
            int y=x;
            for(int i=1;i<=6;i++) {p.panels[0][i]=y%5;y/=5;}
            auto peak=compare(p,0,1,g,h,m,s,a,b,calls);
            bool ok=false;
            for(Word v=0;v<16;v++) {
                Text reads;
                if(!s.check(p,0,1,{4,v},3,&reads).end) ok=true;
            }
            // All length-six words on three names qualify. A fourth
            // distinct reader would require a fourth 'new' event.
            assert(ok==(peak[0]==6) && peak[1]==0);
            passed+=ok;
        }
    }
    cout<<"tiny 31250 "<<passed<<endl;
}
void plants(const vector<Table> &v,const Catalog &left,const Catalog &right) {
    ifstream f("schedule_plants",ios::binary);
    Timer a(600),b(600);
    I calls=0;
    for(int j=0;j<48;j++) {
        int w=read_byte(f),rev=read_byte(f),d=read_byte(f),frame=read_byte(f),lang=read_byte(f);
        Packet t;
        t.panels.resize(1);
        t.panels[0].resize(99);
        for(U &g:t.initial[d]) g=read_byte(f);
        for(U &g:t.panels[0]) g=read_byte(f);
        assert(compare(t,d,frame,left,right,Lists(v[w],rev),Positions(v[w],rev),a,b,calls,&v[w],rev)[lang]==32);
    }
    assert(f.get()==-1);
    cout<<"plants 48"<<endl;
}
int main(int argc,char **argv) {
    bool audit=argc>1 && string(argv[1])=="--replay";
    tiny();
    auto v=tables();
    Catalog left(32),right(32);
    Source source;
    source.read(readtext("EN"),0,left);
    source.read(readtext("FI"),1,left);
    source.build(left,right);
    plants(v,left,right);
    Timer a(600),b(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        verified=0;
        I calls=0;
        int hist[4][33]{};
        for(auto &q:v) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            b.start();
            Positions s(q,rev);
            b.stop();
            for(int frame:{1,3}) for(int d:{0,1}) {
                auto peaks=compare(p,d,frame,left,right,m,s,a,b,calls,&q,rev,audit);
                for(int l=0;l<2;l++) hist[frame-1+l][peaks[l]]++;
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu<<" "<<calls<<" "<<verified;
        for(auto &h:hist) for(int n:h) cout<<" "<<n;
        cout<<endl;
    }
}
