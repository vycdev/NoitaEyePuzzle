#include "lookahead.hpp"

// Zero entries = no solution (barred start). 255 = the specified reader
// need not occur. All other entries use 1-based position within the frame.
struct Bounds {
    array<U,18> x{};
    void add(const Bounds &b) {for(int i=0;i<18;i++) x[i]=max(x[i],b.x[i]);}
    void missing(int seen,int limit) {
        while(seen<limit) x[seen++]=255;
    }
    void show() const {for(U n:x) cout<<" "<<int(n);}
};
struct ByDeck {
    const Lists &m;
    const Text &v;
    int frame,limit;
    U assigned[83]{};
    Bounds latest{};
    I leaves=0;
    void walk(const State &d,int i,int count) {
        if(i==(int)v.size()) {
            latest.missing(count,limit);
            leaves+=I(1)<<(limit-count-1);
            return;
        }
        int r=limit==18 ? locate(d,v[i]) : int((const U*)memchr(d.v,v[i],5)-d.v);
        if(!r) {assert(i==frame);return;}
        if(assigned[r]) {
            walk(m.move(d,r,assigned[r]-1),i+1,count);
        } else {
            latest.x[count]=max(latest.x[count],U(i-frame+1));
            if(count+1==limit) {++leaves;return;}
            for(int j:{0,1}) {
                assigned[r]=j+1;
                walk(m.move(d,r,j),i+1,count+1);
            }
            assigned[r]=0;
        }
    }
};

// The inverse route advances past all already assigned slots in a loop.
// Track sets of slots whose directions are known and those pointing back.
struct ByCard {
    const Positions &m;
    const Text &v;
    int frame,limit;
    Bounds latest{};
    I leaves=0;
    using Mask=__uint128_t;
    void expand(State pos,int i,int n,Mask bound,Mask bits) {
        for(;i<(int)v.size();i++) {
            int r=pos.v[v[i]];
            if(!r) {assert(i==frame);return;}
            Mask b=Mask(1)<<r;
            if(!(bound&b)) {
                if(latest.x[n]<i+1-frame) latest.x[n]=i+1-frame;
                if(++n==limit) {++leaves;return;}
                bound|=b;
                expand(m.advance(pos,r,1),i+1,n,bound,bits|b);
            }
            pos=m.advance(pos,r,!!(bits&b));
        }
        latest.missing(n,limit);
        leaves+=I(1)<<(limit-n-1);
    }
};
Bounds compare(const Lists &m,const Positions &s,const Packet &p,int b,int frame,
               int limit,Timer &a,Timer &c,I &leaves) {
    auto &v=p.panels[0];
    a.start();
    ByDeck x{m,v,frame,limit};
    x.walk(aslist(p.start(b,frame)),frame,0);
    a.stop();
    c.start();
    ByCard y{s,v,frame,limit};
    y.expand(s.reset(p,b,frame),frame,0,0,0);
    c.stop();
    assert(x.latest.x==y.latest.x && x.leaves==y.leaves);
    assert(x.leaves==(x.latest.x[0]?I(1)<<(limit-1):0));
    leaves+=x.leaves;
    return x.latest;
}

void controls(const vector<Table> &v) {
    Timer a(600),c(600);
    I leaves=0,tests=0;
    Packet p{};
    p.n=5;
    p.initial[0]={0,1,2,3,4};
    p.panels={{0,0,0,0,0}};
    Table q{};
    for(int i=0;i<4;i++) for(int j=0;j<4;j++) q[i][j]=(i+j+1)%4;
    for(int rev:{0,1}) {
        Lists m(q,rev,5);
        Positions s(q,rev,5);
        for(int word=0;word<3125;word++) {
            int x=word;
            auto &t=p.panels[0];
            for(U &g:t) {g=x%5;x/=5;}
            if(adjacent_find(t.begin(),t.end())!=t.end()) continue;
            Bounds brute;
            for(int w=0;w<16;w++) {
                Text reads;
                if(s.check(p,0,0,{4,Word(w)},4,&reads).end) continue;
                set<int> seen;
                int clock=0;
                for(U r:reads) {
                    ++clock;
                    if(seen.insert(r).second) {
                        auto &u=brute.x[seen.size()-1];
                        u=max(u,U(clock));
                    }
                }
                brute.missing(seen.size(),4);
            }
            auto z=compare(m,s,p,0,0,4,a,c,leaves);
            assert(z.x==brute.x);
            ++tests;
        }
    }
    ifstream f("packet0",ios::binary);
    Packet full;
    full.read(f);
    for(int j=0;j<32;j++) {
        int rev=j%2,b=j/2%2,frame=1+2*(j/4%2);
        auto &q=v[5*j];
        auto d=full.start(b,frame);
        Text &t=full.panels[0];
        for(int i=frame;i<(int)t.size();i++) {
            int ordinal=(i+1==(int)t.size() && j<16)?17:(i-frame)%17;
            int r=1+(j+3*ordinal)%82;
            t[i]=d[r];
            swap(d[0],d[r]);
            auto old=d;
            for(int k=1;k<83;k++) {
                int x=k,y=q[rev?82-r:r-1][k-1]+1;
                if((j+ordinal)%2) swap(x,y);
                d[x]=old[y];
            }
        }
        auto z=compare(Lists(q,rev),Positions(q,rev),full,b,frame,18,a,c,leaves);
        if(j>=16) assert(z.x[17]==255);
        else assert(z.x[17]>=t.size()-frame);
    }
    cout<<"test "<<tests<<" 32"<<endl;
}

struct Corpus {
    Text text;
    vector<Bounds> when;
    explicit Corpus(Text t):text(std::move(t)),when(text.size()) {
        // First occurrences by a single forward pass for each possible start.
        for(int i=0;i+96<=(int)text.size();i++) {
            int n=0;
            unsigned seen=0;
            when[i].x.fill(255);
            for(int j=i;j<min(i+98,int(text.size())) && n<18;j++) {
                unsigned mark=1u<<text[j];
                if(!(seen&mark)) when[i].x[n++]=1+j-i;
                seen|=mark;
            }
        }
    }
    int number(const Bounds &d,int length) const {
        int N=text.size()-length+1;
        if(!d.x[0]) return 0;
        vector<bool> ok(N,true);
        // Independent sliding counts of different characters by each deadline.
        for(int k=0;k<18;k++) if(d.x[k]!=255) {
            int size=d.x[k],count=0;
            int n[30]{};
            for(int i=0;i<size-1;i++) count+=!n[text[i]]++;
            for(int i=0;i<N;i++) {
                count+=!n[text[i+size-1]]++;
                if(count<=k) ok[i]=false;
                count-=!--n[text[i]];
            }
        }
        int total=0;
        for(int i=0;i<N;i++) {
            bool yes=true;
            for(int j=0;j<18;j++) if(when[i].x[j]>d.x[j]) {yes=false;break;}
            assert(yes==ok[i]);
            total+=yes;
        }
        return total;
    }
};
int main() {
    auto tableset=tables();
    controls(tableset);
    Corpus en(readtext("EN")),fi(readtext("FI"));
    Timer a(600),c(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);c=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        Bounds bounds[2];
        I leaves=0;
        for(auto &q:tableset) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            c.start();
            Positions s(q,rev);
            c.stop();
            for(int b:{0,1}) for(int frame:{1,3})
                bounds[frame/2].add(compare(m,s,p,b,frame,18,a,c,leaves));
        }
        cout<<id<<" "<<a.cpu<<" "<<c.cpu<<" "<<leaves;
        for(int i=0;i<2;i++) {
            int length=p.panels[0].size()-1-2*i;
            bounds[i].show();
            cout<<" "<<en.number(bounds[i],length)<<" "<<fi.number(bounds[i],length);
        }
        cout<<endl;
    }
}
