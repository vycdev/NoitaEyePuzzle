// W753 Follow-up 3. Bound the number of codes that advance the word index.
// A walks one panel at a time, assigning statuses only as needed.
// B walks local character clocks, or enumerates complete translated tables.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Pos=array<int,9>;
Mask bit(int x) {return Mask(1)<<x;}
int count(Mask x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int n,m,k,a,q,route;
bool fixedChart;
Mask compulsory=0;
vector<int> row[9];
Pos finish;
int states, deepest, allowance=2000000;
long long trials, steps;
struct Cap{};
bool expired() {return clock()>=1495.*CLOCKS_PER_SEC;}
void expand(int w) {
    if(states>=allowance || expired()) throw Cap{};
    ++states;
    deepest=max(w,deepest);
}
void tick() {
    if((++steps&65535)==0 && expired()) throw Cap{};
}
set<Pos> dead;

bool nextA(Pos,Mask,Mask,int);
// Within a word, each earlier residue fixed as a letter rules out a
// later separator at that residue. At a known separator the scan must stop.
bool placeA(Pos at, int i, int w, int shift, Mask letters, Mask terminals) {
    tick();
    while(i<m && at[i]==finish[i]) ++i;
    if(i==m) {
        ++trials;
        return nextA(at,letters,terminals,w+1);
    }
    int t=at[i], maxEnd=min(finish[i],t+k);
    bool spare=count(terminals)<q;
    for(int u=t;u<finish[i] && u<=maxEnd;u++) {
        int v=row[i][u]-shift;
        if(v<0) v+=n;
        Mask code=bit(v);
        if(u>t && !(letters&code) && (spare || (terminals&code))) {
            at[i]=u+1;
            if(placeA(at,i+1,w,shift,letters,terminals|code)) return true;
        }
        if((terminals&code) || u==t+k) return false;
        letters |= code;
        if(count(letters)>a) return false;
    }
    at[i]=finish[i];
    return placeA(at,i+1,w,shift,letters,terminals);
}
bool nextA(Pos at, Mask letters, Mask terminals, int w) {
    if(at==finish) return true;
    if(!fixedChart) {
        if(dead.count(at)) return false;
        letters=terminals=0;
    }
    expand(w);
    // Translate the entire book by b[0] so that the initial shift is zero.
    int bound=fixedChart && w ? n : 1;
    for(int shift=0;shift<bound;shift++) {
        Mask must=letters;
        for(int i=0;i<m;i++) if(at[i]<finish[i])
            must|=bit((row[i][at[i]]+n-shift)%n);
        if((must&terminals) || count(must)>a) continue;
        if(placeA(at,0,w,shift,must,terminals)) return true;
    }
    if(!fixedChart) dead.insert(at);
    return false;
}

// B, independent per-word charts. Read by letter number within the
// word and branch on previously unclassified residues.
bool freshB(Pos, int);
bool eventB(Pos cur, int live, int j, int i, int w, Mask letter, Mask end) {
    tick();
    if(!live) {
        ++trials;
        return freshB(cur,w+1);
    }
    if(i<0) {i=m-1; ++j;}
    if(j>k) return false;
    if(!(live&(1<<i))) return eventB(cur,live,j,i-1,w,letter,end);
    Mask code=bit(row[i][cur[i]++]);
    int without=live&~(1<<i);
    if(!(end&code) && j<k && count(letter|code)<=a) {
        int active=cur[i]==finish[i] ? without : live;
        if(eventB(cur,active,j,i-1,w,letter|code,end)) return true;
    }
    if(j>0 && !(letter&code) && count(end|code)<=q)
        return eventB(cur,without,j,i-1,w,letter,end|code);
    return false;
}
bool freshB(Pos cur, int w) {
    if(cur==finish) return true;
    if(dead.count(cur)) return false;
    expand(w);
    int live=0;
    for(int i=0;i<m;i++) if(cur[i]<finish[i]) live |= 1<<i;
    if(eventB(cur,live,0,m-1,w,0,0)) return true;
    dead.insert(cur);
    return false;
}

// B, one translated chart. Enumerate a complete set in the first
// coordinate system. Fix b[0]=0, then try every shift by literal scan.
bool decodeB(Pos at, int w, Mask terminal, Mask letter) {
    if(at==finish) return true;
    if(w) expand(w);
    for(int shift=w ? n-1 : 0;shift>=0;--shift) {
        tick();
        Pos after=at;
        Mask used=letter;
        bool ok=true;
        for(int i=m-1;i>=0 && ok;--i) {
            int length=0;
            while(after[i]<finish[i]) {
                int v=(row[i][after[i]++]+shift)%n;
                if(terminal&bit(v)) {
                    ok=length>0;
                    break;
                }
                used |= bit(v);
                if(++length>k || count(used)>a) {ok=false; break;}
            }
        }
        if(ok) {
            ++trials;
            if(decodeB(after,w+1,terminal,used)) return true;
        }
    }
    return false;
}
bool enumerateB(Mask assigned, int from, int left, Mask blocked) {
    if(!left) return decodeB({},0,assigned,0);
    for(int x=from;x<=n-left;x++) if(!(blocked&bit(x)))
        if(enumerateB(assigned|bit(x),x+1,left-1,blocked)) return true;
    return false;
}
bool fixedB() {
    expand(0);
    Mask initial=compulsory;
    for(int i=0;i<m;i++) initial |= bit(row[i][0]);
    for(int size=1;size<=q;size++)
        if(enumerateB(0,0,size,initial)) return true;
    return false;
}


// C, translated charts in event order. Assign first visits in rounds,
// using absolute code n-1-b for a residue equal to n-1 before shifting.
// Masks are passed by value, so backtracking restores both allocations.
bool startC(Pos,int,Mask,Mask);
bool roundC(Pos p,int w,int live,int j,int i,int shift,Mask letters,Mask terminals) {
    tick();
    if(!live) {
        ++trials;
        return startC(p,w+1,letters,terminals);
    }
    if(i<0) {++j; i=m-1;}
    if(j>k) return false;
    if(!(live&(1<<i))) return roundC(p,w,live,j,i-1,shift,letters,terminals);
    int known=row[i][p[i]++]+shift;
    if(known>=n) known-=n;
    Mask x=bit(known);
    int less=live^(1<<i);
    if(!(letters&x) && j>0 && count(terminals|x)<=q &&
       roundC(p,w,less,j,i-1,shift,letters,terminals|x)) return true;
    if(!(terminals&x) && j<k && count(letters|x)<=a) {
        int keep=p[i]==finish[i] ? less : live;
        return roundC(p,w,keep,j,i-1,shift,letters|x,terminals);
    }
    return false;
}
bool startC(Pos p,int w,Mask letters,Mask terminals) {
    if(p==finish) return true;
    expand(w);
    int live=0;
    for(int i=0;i<m;i++) if(p[i]<finish[i]) live|=1<<i;
    for(int b=(w?n-1:0);b>=0;b--) {
        Mask mandatory=letters;
        for(int i=m-1;i>=0;i--) if(live&(1<<i)) {
            int v=row[i][p[i]]+b;
            mandatory|=bit(v>=n?v-n:v);
        }
        if((terminals&mandatory) || count(mandatory)>a) continue;
        if(roundC(p,w,live,0,m-1,b,mandatory,terminals)) return true;
    }
    return false;
}

int main(int argc,char **argv) {
    assert(argc==2 || argc==3);
    route=stoi(argv[1]);
    while(cin>>n>>m>>a>>q>>k>>fixedChart) {
        assert(a+q<=n && n<=82 && m<=9);
        finish.fill(0);
        for(int i=0;i<m;i++) {
            cin>>finish[i];
            row[i].resize(finish[i]);
            for(int &v:row[i]) {cin>>v; assert(v>=0 && v<n);}
        }
        if(argc==3) {
            assert(fixedChart);
            for(int i=0;i<m;i++) {
                assert(finish[i]>=2 && row[i][0]==row[0][0] && row[i][1]==row[0][1]);
            }
            compulsory=bit(row[0][1]);
            cin>>allowance;
            assert(allowance>=0 && allowance<=2000000);
        }
        states=deepest=0;
        trials=steps=0;
        dead.clear();
        int result;
        try {
            if(route==2 && fixedChart) result=startC({},0,compulsory,0);
            else result=route==0 ? nextA({},compulsory,0,0) : (fixedChart ? fixedB() : freshB({},0));
        } catch(Cap&) {result=-1;}
        cout<<result<<" "<<states<<" "<<trials<<" "<<steps<<" "<<deepest<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(expired()) return 2;
    }
}
