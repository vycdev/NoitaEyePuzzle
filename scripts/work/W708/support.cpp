// W708 follow-up 2. A monotone relaxation for an arbitrary move on a common support.
// A branch certificate partitions ALL extensions of the current subset.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using B=unsigned __int128;
using I=long long;
constexpr B one(int i){return B(1)<<i;}
inline int count_bits(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
inline int first(B x){return (uint64_t)x ? __builtin_ctzll(x) : 64+__builtin_ctzll(x>>64);}
inline B clockwise(B x,int k,int n){return ((x<<k)|(x>>(n-k)))&(one(n)-1);}
struct Problem {
    int n,m;
    vector<vector<int>> y;
    vector<int> at;
    void read(){
        cin>>n>>m;
        assert(3<=n&&n<=83&&m<=9);
        at.resize(n);
        for(int i=0,v;i<n;i++){cin>>v;at[v]=i;}
        y.resize(m);
        for(auto &row:y){
            int k;cin>>k;
            row.resize(k);
            for(auto &v:row){cin>>v;v=at[v];}
        }
        assert(cin);
    }
};
struct Proof {
    const Problem &p;
    const int n,d,h;
    const B all;
    vector<vector<int>> q;
    int slot[83],relative[83];
    I nodes=0,terminal=0,pruned=0,splits=0,verified=0;
    I cap=20000000;
    bool limited=false;
    Proof(const Problem &problem,int step,int space):p(problem),n(p.n),d(step),h(space),
            all(one(n)-1),q(p.y){
        for(int i=0;i<n;i++){
            int s=(h+i*d)%n;
            slot[i]=s; relative[s]=i;
        }
        for(auto &row:q) for(int &v:row) v=relative[v];
    }
    // Return a hitting set avoiding 'selected' that any rescue must intersect.
    // The mask past has bit -(u+1) for every possible space at time u.
    // Missing all of H prevents any *new* earlier space in this panel.
    // Empty H on both forced cells proves a conflict independent of support.
    bool conflict(B selected,B out,bool limit,B &clause) const {
        B used=1,why[83]; why[0]=0;
        for(auto &row:q){
            B U=0,past=0,H=0;
            int t=0;
            for(int x:row){
                int v=x-t; if(v<0) v+=n;
                bool clean=!(U&one(x));
                if(clean && !(used&one(v))){
                    B neighbors=(one(v-1)|one(v+1))&used;
                    B requirement=limit?0:(H|clockwise(past,x,n))&~out;
                    if(neighbors){
                        clause=requirement|why[first(neighbors)];
                        return true;
                    }
                    used|=one(v);
                    why[v]=requirement;
                }
                if(v==0 || (!clean && (U&one(t)))){
                    U|=clockwise(selected,t+1,n);
                    past|=one(n-t-1);
                }else if(!limit && past){
                    // Force either the input card or the space location to stay clean.
                    B a=clockwise(past,x,n)&~(out|H);
                    B b=clockwise(past,t,n)&~(out|H);
                    H|=!clean ? b : (U&one(t)) || count_bits(a)<=count_bits(b) ? a : b;
                }
                if(++t==n) t=0;
            }
        }
        return false;
    }
    // Independent check in physical coordinates. Track which fixed reset slots
    // are still untouched. At every possible space smear the rotated patches.
    // No clause provenance, normalized site comparisons or branch heuristics.
    bool physical(B support) const {
        B patch=0;
        for(B x=support;x;x&=x-1) patch|=one(slot[first(x)]);
        B forbidden=0,bank=one(h);
        for(const auto &row:p.y){
            B clean=all;
            int offset=0;
            for(int orig:row){
                int r=orig-offset; if(r<0)r+=n;
                bool forced=(clean&one(orig))!=0;
                if(forced && r!=h){
                    bank|=one(r);
                    forbidden|=one(r<d?r+n-d:r-d);
                    if(bank&forbidden) return true;
                }
                int at_space=h+offset; if(at_space>=n)at_space-=n;
                offset+=d; if(offset>=n)offset-=n;
                if(r==h || (!forced && !(clean&one(at_space)))){
                    // Move a physical list through offset, cut the patch out of
                    // the still-clean mask, then return it to reset coordinates.
                    B tmp=(clean>>offset)|(clean<<(n-offset));
                    tmp&=all^patch;
                    clean=((tmp<<offset)|(tmp>>(n-offset)))&all;
                }
            }
        }
        return false;
    }
    bool prove(B chosen,B out,int left){
        if(nodes==cap){limited=true;return false;}
        ++nodes;
        assert(!(chosen&out));
        B clause;
        if(!conflict(chosen,out,left==0,clause)){
            assert(!physical(chosen));
            return false;
        }
        assert(!(clause&(chosen|out)));
        B largest=left ? all&~(out|clause) : chosen;
        // Every smaller support also fails. This checks all skipped classes
        // independently of the hitting-set explanation.
        assert(physical(largest)); ++verified;
        if(!left){++terminal;return true;}
        if(!clause){++pruned;return true;}
        ++splits;
        // Partition by the first chosen member. Earlier members are excluded.
        while(clause){
            B b=clause&-clause;
            if(!prove(chosen|b,out,left-1)) return false;
            out|=b;clause^=b;
        }
        return true;
    }
};
#ifndef W708_LIBRARY
int main(int argc,char **argv){
    assert(argc==2);
    string mode=argv[1],name;
    int f,k,d,h;
    while(cin>>name>>f>>k){
        Problem p;p.read();
        if(mode=="test" || mode=="diagnose"){
            cin>>d>>h;
            Proof a(p,d,h);
            if(p.n==83){
                B planted=0,tmp=0;
                for(int j=0,v;j<k;j++){cin>>v; planted|=one(a.relative[v]);}
                assert(count_bits(planted)==k);
                assert(!a.conflict(planted,0,true,tmp) && !a.physical(planted));
                if(mode=="test"){
                    cout<<"0 0 0\n";
                    continue;
                }
            }
            bool truth=a.prove(0,0,k);
            int b=0;
            if(p.n<=11){
                b=1;
                for(B s=0;s<one(p.n);s++) if(count_bits(s)<=k){
                    B tmp;
                    bool v=a.conflict(s,0,true,tmp);
                    assert(v==a.physical(s));
                    b&=v;
                }
            }
            if(a.limited || b!=truth){
                cerr<<"diagnosis "<<name<<" n="<<p.n<<" k="<<k<<" limited="<<a.limited
                    <<" contradiction="<<truth<<" expected="<<b<<" nodes="<<a.nodes<<endl;
                if(a.limited && mode=="diagnose") return 0;
                return 1;
            }
            cout<<truth<<' '<<a.nodes<<' '<<a.verified<<'\n';
        }else{
            auto t0=chrono::steady_clock::now();
            I nodes=0,terminal=0,pruned=0,split=0,verified=0;
            int bases=0,root=0;
            string state="zero";
            for(d=1;d<p.n && state=="zero";d++) for(h=0;h<p.n;h++){
                Proof a(p,d,h);
                a.cap-=nodes;
                bool done=a.prove(0,0,k);
                nodes+=a.nodes; terminal+=a.terminal;pruned+=a.pruned;split+=a.splits;
                verified+=a.verified;
                if(!done){state=a.limited?"cap":"relaxed";break;}
                bases++;root+=a.nodes==1;
            }
            double seconds=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
            cout<<name<<' '<<f<<' '<<k<<' '<<state<<' '<<bases<<' '<<root<<' '
                <<nodes<<' '<<terminal<<' '<<pruned<<' '<<split<<' '<<verified<<' '<<seconds<<endl;
        }
    }
}
#endif
