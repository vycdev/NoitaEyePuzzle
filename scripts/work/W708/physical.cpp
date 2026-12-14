// Independent W708 verifier. Original physical indices, explicit deck rotations,
// no alphabet size, no normalized coordinates and no extension algorithm.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83;
using List=array<unsigned char,N>;
using Set=bitset<N>;
using Count=long long;
int where(const List &z,int c){
    int i=find(z.begin(),z.end(),c)-z.begin();
    assert(i<N);
    return i;
}
void advance_by(List &z,int d){rotate(z.begin(),z.begin()+d,z.end());}
struct Move {
    char k;
    int a,b;
    void play(List &z) const {
        if(k=='S') swap(z[a],z[b]);
        if(k=='R') reverse(z.begin()+a,z.begin()+b+1);
        if(k=='I'){
            auto p=z.begin()+a,q=z.begin()+b;
            if(p<q) rotate(p,p+1,q+1);
            else rotate(q,p,p+1);
        }
    }
};
vector<Move> all_moves(){
    vector<Move> moves;
    for(int j=0;j<N;j++) for(int i=0;i<N;i++){
        if(j>i) moves.push_back({'S',i,j});
        if(j>=i) moves.push_back({'R',i,j});
        if(j!=i) moves.push_back({'I',i,j});
    }
    assert(moves.size()==13695);
    return moves;
}
struct Record {
    Count pre=0,land=0,trace=0,open=0,caps=0,forks=0;
    int latest=-1;
    Count total() const {return pre+land+trace+open+caps;}
};
struct Body {
    vector<int> cards;
    int t; List after;
};
struct Solver {
    List deck,marked;
    vector<Body> y;
    int h,d;
    bool opt,safe;
    Move move;
    Count used=0;
    int latest;
    Set forced,excluded;
    bool conflict(const Set &bank,const Set &ban) const {
        return safe ? (bank&ban).any() : bank.count()>37;
    }
    // Use the rotated physical list of marked cards to record forbidden destinations.
    bool prepare(){
        forced.reset(); excluded.reset();
        forced.set(h);
        marked=deck;
        advance_by(marked,d);
        if(opt) excluded.set(where(marked,deck[h]));
        for(auto &row:y){
            row.after=deck;
            row.t=0;
            for(int c:row.cards){
                int v=where(row.after,c);
                forced.set(v);
                advance_by(row.after,d);
                ++row.t;
                if(v==h) break;
                excluded.set(where(row.after,c));
                if(conflict(forced,excluded)) return false;
            }
        }
        // An h landing could already have been occupied by an earlier non-h.
        return !conflict(forced,excluded);
    }
    // Return 0 for impossible, 1 for any compatible history, 2 at cap.
    int check(int panel,int t,List z,Set bank,Set ban,bool event){
        for(;panel<(int)y.size();panel++){
            auto &row=y[panel];
            if(!event){z=row.after; t=row.t;}
            while(t<(int)row.cards.size()){
                if(event || t==row.t){
                    event=false;
                    if(opt && move.a!=move.b){
                        if(used>=20000000) return 2;
                        ++used;
                        List moved=z; move.play(moved);
                        int r=read_on(panel,t,moved,bank,ban);
                        if(r!=0) return r;
                    }else move.play(z);
                }
                int c=row.cards[t++];
                int v=where(z,c);
                latest=max(latest,t);
                bank.set(v);
                advance_by(z,d);
                if(v!=h) ban.set(where(z,c));
                if(conflict(bank,ban)) return 0;
                event=v==h;
            }
            event=false;
        }
        return 1;
    }
    // First symbol after applying the operation, before any new event.
    int read_on(int panel,int t,List z,Set bank,Set ban){
        auto &row=y[panel];
        while(t<(int)row.cards.size()){
            int c=row.cards[t++];
            latest=max(latest,t);
            int v=where(z,c);
            bank.set(v);
            advance_by(z,d);
            if(v!=h) ban.set(where(z,c));
            if(conflict(bank,ban)) return 0;
            if(v==h) return check(panel,t,z,bank,ban,true);
        }
        return check(panel+1,0,z,bank,ban,false);
    }
    void test(Move op,Record &r){
        move=op;
        List z=marked; move.play(z);
        Set ban=excluded;
        ban.set(where(z,deck[h]));
        if(conflict(forced,ban)){++r.land;return;}
        Count old=used;
        latest=0;
        int ret=check(0,0,deck,forced,ban,false);
        if(ret==1) ++r.open;
        else if(ret==2) ++r.caps;
        else { ++r.trace; r.latest=max(r.latest,latest); }
        r.forks+=used-old;
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    string id,mode=argv[1];
    const auto menu=all_moves();
    int frame,opt,n,m;
    while(cin>>id>>frame>>opt>>n>>m){
        auto t0=chrono::steady_clock::now();
        Solver s;
        assert(n==N);
        s.opt=opt;
        s.safe=mode!="width" && mode!="widthcontrol";
        for(int i=0,v;i<N;i++){cin>>v;s.deck[i]=v;}
        s.y.resize(m);
        for(auto &r:s.y){
            int k;cin>>k;
            r.cards.resize(k);
            for(auto &x:r.cards) cin>>x;
        }
        // Explore the last panel first, opposite to the inverse-position DFS.
        reverse(s.y.begin(),s.y.end());
        map<char,Record> out;
        if(mode=="verify" || mode=="width"){
            assert(m==9);
            for(s.h=0;s.h<N;s.h++) for(s.d=N-1;s.d>=1;--s.d){
                if(!s.prepare()){
                    out['S'].pre+=3403; out['R'].pre+=3486; out['I'].pre+=6806;
                }else for(auto op:menu) s.test(op,out[op.k]);
            }
        }else{
            Move op;
            cin>>s.h>>s.d>>op.k>>op.a>>op.b;
            if(!s.prepare()) ++out[op.k].pre;
            else s.test(op,out[op.k]);
        }
        for(auto [k,r]:out) cout<<id<<' '<<frame<<' '<<opt<<' '<<k<<' '<<r.total()<<' '
            <<r.pre<<' '<<r.land<<' '<<r.trace<<' '<<r.open<<' '<<r.caps<<' '<<r.forks<<' '<<r.latest<<'\n';
        if(mode=="verify" || mode=="width"){
            double elapsed=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
            cout<<id<<' '<<frame<<' '<<opt<<" time "<<elapsed<<endl;
            cerr<<id<<" c"<<frame<<' '<<opt<<" seconds "<<elapsed<<" forks "<<s.used<<endl;
        }
    }
}
