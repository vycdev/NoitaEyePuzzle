#include "prefix.hpp"
#include "positions.hpp"

// No word constraint: each print may independently choose gather or scatter.
using Mask = __uint128_t;
inline Mask flag(int i) {return Mask(1)<<i;}
inline int count(Mask m) {return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
struct Family {
    int a,mod,width;
    Mask origins[83]{};
    bool allowed[82][83]{};
    Family(int length,int multiplier,int span):a(multiplier),mod(length/gcd(length,a)),width(span) {
        // Lists: for each origin, enumerate the interval and collect all preimages.
        for(int i=0;i<mod;i++) for(int offset=0;offset<span;offset++)
            for(int x=0;x<length;x++)
                if((x*a)%length==(i+offset)%mod*(length/mod)) allowed[i][1+x]=true;
        // Positions: generate all possible starts by moving the endpoint back.
        for(int r=1;r<=length;r++) for(int j=0;j<span;j++)
            origins[r]|=flag(((a/(length/mod))*(r-1)+mod-j)%mod);
        for(int r=1;r<=length;r++) for(int i=0;i<mod;i++)
            assert(bool(origins[r]&flag(i))==allowed[i][r]);
    }
    Mask support(int i) const {
        Mask m=0;
        for(int j=1;j<=82;j++) if(allowed[i][j]) m|=flag(j);
        return m;
    }
};
vector<Family> families() {
    set<Mask> sets,other;
    vector<Family> result;
    for(int a=1;a<41;a++) {
        result.emplace_back(82,a,37/gcd(82,a));
        const auto &h=result.back();
        for(int i=0;i<h.mod;i++) {
            auto m=h.support(i);
            assert(count(m)==(a%2?37:36));
            assert(sets.insert(m).second);
        }
    }
    // Full signed menu before aliases, with all rotations.
    for(int a=1;a<82;a++) if(a!=41) {
        int g=gcd(82,a);
        for(int i=0;i<82/g;i++) {
            Mask m=0;
            for(int x=0;x<82;x++) if(((x*a-i*g+82)%82)<(37/g)*g) m|=flag(x+1);
            other.insert(m);
        }
    }
    assert(other==sets && sets.size()==2460);
    for(int a:{27,30}) for(int spread:{0,1}) for(int mult=1;mult<82;mult+=2) if(mult!=41)
        for(int shift=0;shift<82;shift++) {
            Mask m=0;
            for(int j=0;j<a;j++) m|=flag(1+(shift+mult*(spread?82*j/a:j))%82);
            assert(any_of(sets.begin(),sets.end(),[m](Mask v){return !(m&~v);}));
        }
    return result;
}

struct Counts {
    I trials=0,bars=0,steps=0,e1=0,joint=0,verified=0;
    array<I,10> failures{};
    void show() const {
        cout<<" "<<trials<<" "<<bars<<" "<<steps<<" "<<e1<<" "<<joint<<" "<<verified;
        for(I n:failures) cout<<" "<<n;
    }
};
struct Path {
    int nr=0;
    U slot[150],bit[150];
    void verify(const Packet &p,int panel,int frame,int deck,const Table &q,int rev,
                const bool *allowed) const {
        auto d=p.start(deck,frame,panel);
        assert(nr+frame==(int)p.panels[panel].size());
        for(int j=0;j<nr;j++) {
            int r=slot[j];
            assert(allowed[r] && d[r]==p.panels[panel][j+frame]);
            swap(d[0],d[r]);
            auto prev=d;
            for(int t=1;t<p.n;t++) {
                int a=t,b=q[rev?p.n-1-r:r-1][t-1]+1;
                if(bit[j]) swap(a,b);
                d[a]=prev[b];
            }
        }
    }
};
bool physical(const Lists &m,const State &d,const Text &v,int t,const bool *allowed,
              Counts &c,Path &path,int j=0) {
    ++c.steps;
    int r=find(d.v,d.v+83,v[t])-d.v;
    if(!allowed[r]) {
        c.bars+=!r && !j;
        return false;
    }
    path.slot[j]=r;
    for(int bit=0;bit<=1;bit++) {
        path.bit[j]=bit;
        if(t+1==(int)v.size()) {
            path.nr=j+1;
            return true;
        }
        if(physical(m,m.move(d,r,bit),v,t+1,allowed,c,path,j+1)) return true;
    }
    return false;
}

Mask simultaneous(const Positions &m,const State &pos,const Text &v,int t,
                  const Family &h,Mask possible,Counts &c) {
    ++c.steps;
    int r=pos.v[v[t]];
    possible&=h.origins[r];
    if(!possible || t+1==(int)v.size()) return possible;
    // First try inverse, then direct only for starts still in doubt.
    Mask pass=simultaneous(m,m.advance(pos,r,1),v,t+1,h,possible,c);
    if(pass!=possible) pass|=simultaneous(m,m.advance(pos,r,0),v,t+1,h,possible^pass,c);
    return pass;
}
using Outcomes=array<Mask,9>;
Outcomes individual(const Family &h,const Lists &m,const Table &q,int rev,
                    const Packet &p,int deck,int frame,Counts &c) {
    Outcomes out{};
    State start=aslist(p.start(deck,frame));
    for(int i=0;i<h.mod;i++) {
        ++c.trials;
        Path path;
        int j=0;
        for(;j<(int)p.panels.size();j++) {
            if(!physical(m,start,p.panels[j],frame,h.allowed[i],c,path)) break;
            path.verify(p,j,frame,deck,q,rev,h.allowed[i]);
            ++c.verified;
            out[j]|=flag(i);
        }
        ++c.failures[j];
    }
    c.e1+=count(out[0]);
    c.joint+=count(out[p.panels.size()-1]);
    return out;
}
Outcomes together(const Family &h,const Positions &m,const Packet &p,int deck,int frame,Counts &c) {
    State init=m.reset(p,deck,frame);
    Mask starts=flag(h.mod)-1;
    Outcomes out{};
    c.trials+=h.mod;
    if(!init.v[p.panels[0][frame]]) c.bars+=h.mod;
    for(int j=0;j<(int)p.panels.size() && starts;j++) {
        Mask next=simultaneous(m,init,p.panels[j],frame,h,starts,c);
        c.failures[j]+=count(starts^next);
        out[j]=starts=next;
    }
    c.failures[p.panels.size()]+=count(starts);
    c.e1+=count(out[0]);
    c.joint+=count(starts);
    return out;
}

void controls(const vector<Table> &v,const vector<Family> &menu) {
    // All ciphertext pairs of lengths 3 and 2, n=5. Compare against all
    // 2^3 direction schedules in each panel, using direct forward spelling.
    I tests=0,ok=0,nontrivial=0;
    Table q{};
    Packet p{};
    p.n=5;
    p.initial[0]={0,1,2,3,4};
    p.panels={{0,0,0},{0,0}};
    for(int r=0;r<4;r++) for(int j=0;j<4;j++) q[r][j]=(j+r+1)%4;
    Counts a,b;
    for(int rev:{0,1}) for(int mult=1;mult<=3;mult++) for(int span=1;span<=4/gcd(4,mult);span++) {
        Family h(4,mult,span);
        Lists m(q,rev,5);
        Positions pos(q,rev,5);
        Mask forward[2][125]{};
        for(int panel=0;panel<2;panel++) {
            int n=p.panels[panel].size();
            for(int slots=0;slots<(1<<(2*n));slots++) for(int moves=0;moves<(1<<n);moves++) {
                auto d=p.initial[0];
                int x=0;
                Mask possible=flag(h.mod)-1;
                for(int t=0;t<n;t++) {
                    int r=1+(slots>>(2*t)&3);
                    x=5*x+d[r];
                    possible&=h.origins[r];
                    swap(d[0],d[r]);
                    auto prev=d;
                    for(int i=1;i<=4;i++) {
                        int j=q[rev?4-r:r-1][i-1]+1;
                        if(moves>>t&1) d[j]=prev[i];
                        else d[i]=prev[j];
                    }
                }
                forward[panel][x]|=possible;
            }
        }
        for(int x=0;x<125;x++) for(int y=0;y<25;y++) {
            p.panels[0]={U(x/25),U(x/5%5),U(x%5)};
            p.panels[1]={U(y/5),U(y%5)};
            auto l=individual(h,m,q,rev,p,0,0,a);
            auto z=together(h,pos,p,0,0,b);
            assert(l==z && l[0]==forward[0][x] && l[1]==(l[0]&forward[1][y]));
            tests+=h.mod;
            ok+=count(l[1]);
            nontrivial+=l[0]&&forward[1][y]&&!l[1];
        }
    }
    assert(nontrivial && ok);
    cout<<"tiny "<<tests<<" "<<ok<<" "<<nontrivial<<"\n";
    // Fresh full-size nonperiodic witnesses from the independent driver.
    ifstream f("interval_plants",ios::binary);
    for(int j=0;j<96;j++) {
        int w=read_byte(f),rev=read_byte(f),d=read_byte(f),frame=read_byte(f);
        int group=read_byte(f),i=read_byte(f);
        Packet t;
        t.read(f);
        const auto &h=menu[group];
        auto l=individual(h,Lists(v[w],rev),v[w],rev,t,d,frame,a);
        auto z=together(h,Positions(v[w],rev),t,d,frame,b);
        assert(l==z && (l[8]&flag(i)));
    }
    assert(f.get()==-1);
    cout<<"plants 96\n";
}

int main() {
    auto banks=tables();
    auto menu=families();
    controls(banks,menu);
    Timer left(600),right(600);
    for(int id=1;id<=17;id++) {
        if(id==17) {left=Timer(1500);right=Timer(1500);}
        ifstream f("packet"+to_string(id%17),ios::binary);
        Packet p;
        p.read(f);
        Counts a,b;
        for(auto &q:banks) for(int rev:{0,1}) {
            left.start();
            Lists m(q,rev);
            left.stop();
            right.start();
            Positions pos(q,rev);
            right.stop();
            for(int deck:{0,1}) for(int frame:{1,3}) {
                vector<Outcomes> expected;
                left.start();
                for(auto &h:menu) expected.push_back(individual(h,m,q,rev,p,deck,frame,a));
                left.stop();
                right.start();
                for(int k=0;k<(int)menu.size();k++)
                    assert(together(menu[k],pos,p,deck,frame,b)==expected[k]);
                right.stop();
            }
        }
        assert(a.trials==b.trials && a.trials==1336*2460 && a.failures==b.failures &&
               a.joint==b.joint && a.e1==b.e1 && a.bars==b.bars);
        cout<<id%17;
        a.show();
        cout<<" "<<b.steps<<" "<<left.cpu<<" "<<right.cpu<<endl;
    }
}
