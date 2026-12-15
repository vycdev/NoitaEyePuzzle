#include "prefix.hpp"
#include "positions.hpp"

// Relax even the slot consistency of the direction. Each individual
// occurrence may choose either direction. A reader set stays fixed.
struct ReadSet {
    const Text &slots;
    bool ok[83]{};
    explicit ReadSet(const Text &s):slots(s) {for(U r:s) ok[r]=true;}
};

bool distance_one(const Text &observed,const Text &possible) {
    // Drop a single character from the longer side, or check the mismatches.
    if(observed.size()>possible.size()) return distance_one(possible,observed);
    if(possible.size()==observed.size()+1) {
        size_t i=0;
        while(i<observed.size() && possible[i]==observed[i]) ++i;
        return equal(observed.begin()+i,observed.end(),possible.begin()+i+1);
    }
    if(possible.size()!=observed.size()) return false;
    vector<int> mismatches;
    for(int i=0;i<(int)observed.size();i++) if(observed[i]!=possible[i]) mismatches.push_back(i);
    if(mismatches.size()<2) return true;
    if(mismatches.size()!=2 || mismatches[1]!=mismatches[0]+1) return false;
    int a=mismatches[0];
    return possible[a]==observed[a+1] && possible[a+1]==observed[a];
}
struct Forward {
    const Lists &m;
    const ReadSet &set;
    const Text &v;
    I calls=0;
    U slot[160]{},dir[160]{};
    int used=-1;

    bool step(const State &d,int i,int count,bool may_edit) {
        ++calls;
        if(i==(int)v.size()) {used=count;return true;}
        int r=(const U*)memchr(d.v,v[i],83)-d.v;
        if(set.ok[r]) {
            slot[count]=r;
            for(int bit=0;bit<=1;bit++) {
                dir[count]=bit;
                if(step(m.move(d,r,bit),i+1,count+1,may_edit)) return true;
            }
        }
        if(!may_edit) return false;
        if(step(d,i+1,count,false)) return true;
        if(i+1<(int)v.size() && v[i]!=v[i+1]) {
            int s=(const U*)memchr(d.v,v[i+1],83)-d.v;
            if(set.ok[s]) {
                slot[count]=s;
                for(int bit=0;bit<=1;bit++) {
                    auto z=m.move(d,s,bit);
                    dir[count]=bit;
                    int t=(const U*)memchr(z.v,v[i],83)-z.v;
                    if(!set.ok[t]) continue;
                    slot[count+1]=t;
                    for(int bit2=0;bit2<=1;bit2++) {
                        dir[count+1]=bit2;
                        if(step(m.move(z,t,bit2),i+2,count+2,false)) return true;
                    }
                }
            }
        }
        for(int s:set.slots) {
            slot[count]=s;
            for(int bit=0;bit<=1;bit++) {
                auto z=m.move(d,s,bit);
                dir[count]=bit;
                if(s!=r && step(z,i+1,count+1,false)) return true;
                if(step(z,i,count+1,false)) return true;
            }
        }
        return false;
    }

    bool test(Deck d,int frame,const Table &q,int rev,int n) {
        if(!step(aslist(d),frame,0,true)) return false;
        Text spelled;
        for(int j=0;j<used;j++) {
            int r=slot[j];
            assert(set.ok[r] && r>0);
            spelled.push_back(d[r]);
            swap(d[0],d[r]);
            auto prev=d;
            for(int k=1;k<n;k++) {
                int x=k,y=q[rev?n-1-r:r-1][k-1]+1;
                if(dir[j]) swap(x,y);
                d[x]=prev[y];
            }
        }
        assert(distance_one(Text(v.begin()+frame,v.end()),spelled));
        return true;
    }
};

struct EditPositions {
    const Positions &m;
    const ReadSet &set;
    const Text &v;
    I calls=0;
    bool exact(const State &pos,int i) {
        ++calls;
        if(i==(int)v.size()) return true;
        int r=pos.v[v[i]];
        if(!set.ok[r]) return false;
        return exact(m.advance(pos,r,1),i+1) || exact(m.advance(pos,r,0),i+1);
    }

    bool test(const State &start,int frame) {
        vector<State> prefix{start},next;
        for(int i=frame;i<(int)v.size() && !prefix.empty();i++) {
            next.clear();
            for(const auto &pos:prefix) {
                ++calls;
                // Remove observed v[i]. Keep the unaltered prefix.
                if(exact(pos,i+1)) return true;
                for(auto it=set.slots.rbegin();it!=set.slots.rend();it++) {
                    int r=*it;
                    for(int dir=1;dir>=0;--dir) {
                        auto z=m.advance(pos,r,dir);
                        if(pos.v[v[i]]==r) next.push_back(z);
                        else if(exact(z,i+1)) return true; // substitution
                        if(exact(z,i)) return true;        // missing card
                        if(i+1<(int)v.size() && r==pos.v[v[i+1]] && v[i]!=v[i+1]) {
                            int s=z.v[v[i]];
                            if(set.ok[s] && (exact(m.advance(z,s,1),i+2) ||
                                            exact(m.advance(z,s,0),i+2))) return true;
                        }
                    }
                }
            }
            prefix.swap(next);
        }
        return !prefix.empty();
    }
};

void controls(const vector<Table> &v,const Keywords &k) {
    I total=0,ok=0;
    Table q{};
    Packet p{};
    p.n=5;
    p.initial[0]={0,1,2,3,4};
    p.panels={{0,0,0}};
    for(int r=0;r<4;r++) for(int j=0;j<4;j++) q[r][j]=(j+r+1)%4;
    for(int rev:{0,1}) for(int mask=1;mask<16;mask++) {
        Text slots;
        for(int i=1;i<=4;i++) if(mask>>(i-1)&1) slots.push_back(i);
        ReadSet set(slots);
        Lists m(q,rev,5);
        Positions pos(q,rev,5);
        bool truth[125]{};
        // Generate all legal 2,3,4-card spellings, marking their 3-card neighbors.
        for(int n=2;n<=4;n++) {
            int radix=2*slots.size(),size=1;
            for(int i=0;i<n;i++) size*=radix;
            for(int w=0;w<size;w++) {
                int rem=w;
                auto d=p.initial[0];
                Text y;
                for(int t=0;t<n;t++) {
                    int r=slots[rem%radix/2];
                    y.push_back(d[r]);
                    swap(d[0],d[r]);
                    auto old=d;
                    for(int j=1;j<=4;j++) {
                        int a=j,b=q[rev?4-r:r-1][j-1]+1;
                        if(rem%2) swap(a,b);
                        d[a]=old[b];
                    }
                    rem/=radix;
                }
                auto mark=[&](Text z){truth[z[0]*25+z[1]*5+z[2]]=true;};
                if(n==4) for(int j=0;j<n;j++) {Text z=y;z.erase(z.begin()+j);mark(z);}
                if(n==2) for(int j=0;j<=n;j++) for(int b=0;b<5;b++) {
                    Text z=y;z.insert(z.begin()+j,b);mark(z);
                }
                if(n==3) {
                    for(int j=0;j<n;j++) for(int b=0;b<5;b++) {Text z=y;z[j]=b;mark(z);}
                    for(int j=0;j<2;j++) {Text z=y;swap(z[j],z[j+1]);mark(z);}
                }
            }
        }
        for(int x=0;x<125;x++) {
            Text t={U(x/25),U(x/5%5),U(x%5)};
            Forward a{m,set,t};
            EditPositions b{pos,set,t};
            assert(a.test(p.initial[0],0,q,rev,5)==truth[x]);
            assert(b.test(pos.reset(p,0,0),0)==truth[x]);
            ++total;
            ok+=truth[x];
        }
    }
    int plants=0;
    ifstream f("plants",ios::binary);
    for(int i=0;i<48;i++) {
        int wi=read_byte(f),rev=read_byte(f),b=read_byte(f),frame=read_byte(f),lit=read_byte(f);
        readbits(f);
        Packet t;
        t.read(f);
        for(auto &text:t.panels) f.ignore(text.size()-frame);
        if(lit==255) continue;
        Lists m(v[wi],rev);
        Positions pos(v[wi],rev);
        ReadSet set(k[lit/4].slots[lit%4]);
        for(int j=0;j<9;j++) for(int kind=0;kind<5;kind++) {
            auto text=t.panels[j];
            int x=frame+(i*29+17*j)%(text.size()-frame-1);
            if(kind==1) text[x]=(text[x]+1)%83;
            if(kind==2) text.insert(text.begin()+x,86%83);
            if(kind==3) text.erase(text.begin()+x);
            if(kind==4) swap(text[x],text[x+1]);
            Forward a{m,set,text};
            EditPositions z{pos,set,text};
            assert(a.test(t.start(b,frame,j),frame,v[wi],rev,83));
            assert(z.test(pos.reset(t,b,frame,j),frame));
            ++plants;
        }
    }
    assert(plants==1080);
    cout<<"test "<<total<<" "<<ok<<" "<<plants<<endl;
}

int main() {
    auto v=tables();
    auto keys=keywords();
    controls(v,keys);
    Timer a(600),b(600);
    for(int round=1;round<=17;round++) {
        int id=round%17;
        if(!id) {a=Timer(1500);b=Timer(1500);}
        ifstream f("packet"+to_string(id),ios::binary);
        Packet p;
        p.read(f);
        I left=0,right=0,tests=0;
        int hits[9]{};
        for(auto &q:v) for(int rev:{0,1}) {
            a.start();
            Lists m(q,rev);
            a.stop();
            b.start();
            Positions pos(q,rev);
            b.stop();
            for(int deck:{0,1}) for(int frame:{1,3}) for(auto &slots:keys[0].slots) {
                ReadSet set(slots);
                bool result[9]{};
                a.start();
                for(int j=0;j<9;j++) {
                    Forward route{m,set,p.panels[j]};
                    result[j]=route.test(p.start(deck,frame,j),frame,q,rev,83);
                    left+=route.calls;
                }
                a.stop();
                b.start();
                for(int j=8;j>=0;j--) {
                    EditPositions second{pos,set,p.panels[j]};
                    assert(result[j]==second.test(pos.reset(p,deck,frame,j),frame));
                    hits[j]+=result[j];
                    right+=second.calls;
                    ++tests;
                }
                b.stop();
            }
        }
        cout<<id<<" "<<a.cpu<<" "<<b.cpu<<" "<<tests<<" "<<left<<" "<<right;
        for(int n:hits) cout<<" "<<n;
        cout<<endl;
    }
}
