// Necessary reader sets, checked both by card positions and by deck occupancy.
// Conditional on the fixed log, no assumption on universal safety or mark reuse.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
inline Mask bit(int x){return Mask(1)<<x;}
inline int low(Mask x){
    return (uint64_t)x ? __builtin_ctzll(x) : 64+__builtin_ctzll(x>>64);
}
inline int pop(Mask x){
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
constexpr int N=83;
using Deck=array<unsigned char,N>;
using CardSets=array<Mask,N>;
struct Step {
    Deck pos[N],u;
    int x[N]{},y[N]{};
    // Original sources A,B that a missing exchange can perturb.
    Mask incident[N]{};
    Step(vector<pair<int,int>> log){
        for(int k=0;k<N;k++){
            Deck d;
            for(int j=0;j<N;j++) d[j]=j;
            for(auto [i,j]:log) if(i!=k) swap(d[i],d[j]);
            for(int j=0;j<N;j++) pos[k][d[j]]=j;
            if(!k) u=d;
            else for(int j=0;j<N;j++) if(pos[k][j]!=pos[0][j]) incident[j]|=bit(k);
        }
        // Independent, backwards transport of final slots to the cut in the log.
        Deck from;
        for(int j=0;j<N;j++) from[j]=j;
        reverse(log.begin(),log.end());
        for(auto [i,j]:log){
            x[i]=from[i]; y[i]=from[j];
            swap(from[i],from[j]);
        }
        for(int j=0;j<N;j++) assert(u[from[j]]==j);
    }
    Mask forward(int initial,const vector<Mask>& choices) const{
        Mask set=bit(initial);
        for(Mask omits:choices){
            Mask next=0;
            while(set){
                int j=low(set); set&=set-1;
                next|=bit(pos[0][j]);
                for(Mask m=incident[j]&omits;m;m&=m-1) next|=bit(pos[low(m)][j]);
            }
            set=next;
        }
        return set;
    }
    Mask physical(int card, CardSets &state, int a,int b) const{
        Mask sites=0;
        for(int j=0;j<N;j++) if(state[j]&bit(card)) sites|=bit(j);
        CardSets next;
        for(int j=0;j<N;j++) next[j]=state[u[j]];
        for(Mask m=sites;m;m&=m-1){
            int k=(a*low(m)+b)%N;
            next[x[k]]|=state[u[y[k]]];
            next[y[k]]|=state[u[x[k]]];
        }
        state=next;
        return sites;
    }
};
struct Packet {
    string name;
    Deck d,where;
    vector<vector<int>> w;
    int known[4]; // frame rev a b (frame=0 for test packet)
    vector<vector<int>> truth;
    void read(){
        cin>>name;
        for(int &i:known) cin>>i;
        for(int i=0;i<N;i++){
            int x;cin>>x; d[i]=x;where[x]=i;
        }
        for(int h=0;h<9;h++){
            int n;cin>>n; w.emplace_back(n);
            for(int &g:w.back()) cin>>g;
            if(known[0]){
                truth.emplace_back(n-known[0]);
                for(int &r:truth.back()) cin>>r;
            }
        }
        assert(cin.good());
    }
};
struct Stats {
    map<int,int> fail[3],singletons,bounds;
    int unknown=0,events=0,multi=0;
};
int pack(Mask singles,const vector<Mask> &many){
    Mask taken=singles;
    vector<Mask> witness;
    for(Mask m:many) if(!(m&taken)){
        taken|=m;
        witness.push_back(m);
    }
    for(int i=0;i<(int)witness.size();i++){
        assert(!(witness[i]&singles));
        for(int j=0;j<i;j++) assert(!(witness[i]&witness[j]));
    }
    return pop(singles)+witness.size();
}
void test(const Packet &p, const Step &M, int f,int a,int b,Stats &s){
    int end=0;
    vector<Mask> history[9],many;
    CardSets states[9];
    Mask singles=0;
    for(int h=0;h<9;h++){
        end=max(end,int(p.w[h].size())-f);
        for(int j=0;j<N;j++) states[h][j]=bit(p.d[j]);
    }
    int threshold[3]={27,30,37};
    int fail[3]={-1,-1,-1};
    int best=0;
    for(int t=0;t<end;t++){
        for(int h=0;h<9;h++) if(t+f<(int)p.w[h].size()){
            int g=p.w[h][t+f];
            Mask sites=M.forward(p.where[g],history[h]);
            Mask replay=M.physical(g,states[h],a,b);
            assert(sites && replay==sites);
            if(p.known[0]) assert(sites&bit(p.truth[h][t]));
            Mask choices=0;
            for(Mask m=sites;m;m&=m-1) choices|=bit((a*low(m)+b)%N);
            history[h].push_back(choices);
            s.events++;
            if(!(sites&(sites-1))) singles|=sites;
            else {many.push_back(sites);s.multi++;}
        }
        best=max(best,pack(singles,many));
        for(int i=0;i<3;i++) if(fail[i]<0 && best>threshold[i]) fail[i]=t;
        if(fail[2]>=0) break;
    }
    if(p.known[0]) assert(best<=30);
    for(int i=0;i<3;i++) s.fail[i][fail[i]]++;
    s.singletons[pop(singles)]++;
    s.bounds[best]++;
    if(fail[2]<0) s.unknown++;
}
void tiny(){
    // Project the same position/occupancy rule to four live slots inside N.
    // Other slots have self-swaps. Enumerate every four-slot log, all 4^3
    // initial card triples, each of four intercepts and both physical orders.
    long long n=0;
    for(int j=0;j<4;j++) for(int k=0;k<3;k++) for(int l=0;l<2;l++) for(int rev:{0,1}){
        vector<pair<int,int>> log;
        for(int i=N-1;i>=4;i--) log.emplace_back(i,i);
        log.insert(log.end(),{{3,j},{2,k},{1,l}});
        if(rev) reverse(log.begin(),log.end());
        Step M(log);
        for(int b=0;b<4;b++) for(int pat=0;pat<64;pat++) for(int sw=0;sw<8;sw++){
            Deck d;
            CardSets state;
            vector<Mask> h;
            for(int z=0;z<N;z++){ d[z]=z;state[z]=bit(z); }
            for(int t=0;t<3;t++){
                int g=(pat>>(2*t))&3;
                int r=find(d.begin(),d.end(),g)-d.begin();
                Mask possible=M.physical(g,state,1,b);
                assert((possible&bit(r)) && possible==M.forward(g,h));
                Mask omit=0;
                for(int z=0;z<4;z++) if(possible&bit(z)) omit|=bit(z+b);
                h.push_back(omit);
                for(auto [i,j]:log) if(!((sw>>t)&1) || i!=r+b) swap(d[i],d[j]);
                n++;
            }
        }
    }
    cout<<"tiny "<<n<<"\n";
}
void hist(const map<int,int>& m){
    for(auto [key,n]:m) cout<<" "<<key<<":"<<n;
    cout<<" ;";
}
#ifndef W791_LIBRARY
int main(){
    vector<pair<int,int>> log;
    for(int i=N-1;i>0;i--){
        int j;cin>>j; log.emplace_back(i,j);
    }
    Step fwd(log);
    reverse(log.begin(),log.end());
    Step back(log);
    tiny();
    int size;cin>>size;
    while(size--){
        Packet p;
        p.read();
        double begin=double(clock())/CLOCKS_PER_SEC;
        for(int f:{1,3}) for(int r:{0,1}){
            const auto &step=r?back:fwd;
            Stats stats;
            set<Deck> tables;
            if(p.known[0]){
                if(f==p.known[0] && r==p.known[1]) test(p,step,f,p.known[2],p.known[3],stats);
                continue;
            }
            for(int a=0;a<N;a++){
                for(int b=0;b<N;b++){
                    Deck sig;
                    for(int i=0;i<N;i++){
                        int k=(i*a+b)%N;
                        sig[i]=step.pos[k]==step.pos[0]?0:k;
                    }
                    tables.insert(sig);
                    test(p,step,f,a,b,stats);
                }
                if(double(clock())/CLOCKS_PER_SEC>1500) return 2;
            }
            cout<<p.name<<" "<<f<<" "<<r<<" "<<tables.size()<<" "<<stats.events<<" "<<stats.multi<<" "<<stats.unknown;
            for(auto &m:stats.fail) hist(m);
            hist(stats.singletons);hist(stats.bounds);
            cout<<endl;
        }
        cout<<"cpu "<<p.name<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
    }
}
#endif
