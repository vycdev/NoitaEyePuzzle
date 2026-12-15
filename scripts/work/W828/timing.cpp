// An update on the marker is ambiguous. Keep all possible end positions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using Pos=array<int,9>;
using Row=vector<int>;
using Bits=unsigned __int128;
constexpr unsigned LIMIT=2000000;
int width(Bits q){return __builtin_popcountll(q)+__builtin_popcountll(q>>64);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

struct Move {int next,h,after; Bits used;};
struct Cap{};
struct Node {
    vector<Move> moves[9];
    int order[9], size=0;
};
struct Search {
    int route, n, longest, capacity, law, a;
    double deadline;
    vector<Row> rows;
    unsigned branches=0,nodes=0,depth=0;
    void tick(){
        if(branches==LIMIT) throw Cap{};
        branches++;
        if(branches%4096==0 && cpu()>deadline) throw Cap{};
    }
    void forward(vector<Move> &out,int i,int p,int prev,int d,Bits used) {
        const Row &v=rows[i];
        int b=(d+a*prev)%n;
        Bits mask=0;
        int h=0;
        for(int t=p;t<=p+longest;t++) {
            if(t==int(v.size())) {
                out.push_back({t,h,-1,mask});
                break;
            }
            if(t>p) {
                int next=(v[t]+n*n-a*((law&2)?h:prev))%n;
                if(law&1 || next==d)
                    out.push_back({t+1,h,(law&1)?next:-1,mask});
            }
            int x=(v[t]+n-b)%n;
            if(!x) break;
            h=(h+x)%n;
            mask|=Bits(1)<<x;
            if(width(mask|used)>capacity) break;
        }
    }
    void endpoints(vector<Move> &out,int i,int p,int prev,int d,Bits used) {
        const Row &v=rows[i];
        int b=(a*prev+d)%n;
        int stop=min(p+longest,int(v.size()));
        auto first=find(v.begin()+p,v.begin()+stop,b);
        stop=first-v.begin();
        int raw=0;
        Bits mask=0;
        // Test lengths against the interval ending at or before the first
        // collision, using unshifted sums and a rotated support.
        for(int len=1;len<=stop-p;len++) {
            int z=v[p+len-1];
            raw+=z;
            mask|=Bits(1)<<((z+n-1-b)%n);
            if(width(used|mask)>capacity) break;
            int h=(raw+len*(n-b))%n;
            if(p+len==int(v.size())) {
                out.push_back({p+len,h,-1,mask});
                continue;
            }
            int correction=(law>=2?a*h:a*prev)%n;
            int symbol=v[p+len];
            if(!(law%2) && (d+correction)%n!=symbol) continue;
            int forced=law%2?(symbol+n-correction)%n:-1;
            out.push_back({p+len+1,h,forced,mask});
        }
    }
    bool combine(Node &q,int j,Pos &t,Pos &h,Bits used,int after,unsigned w) {
        if(j==q.size) return visit(t,h,used,after,w+1);
        int i=q.order[j];
        for(auto &e:q.moves[i]) {
            if(after>=0 && e.after>=0 && after!=e.after)continue;
            if(width(used|e.used)>capacity) continue;
            tick();
            t[i]=e.next; h[i]=e.h;
            if(combine(q,j+1,t,h,used|e.used,max(after,e.after),w))return true;
        }
        return false;
    }
    bool visit(const Pos &at,const Pos &history,Bits used,int digit,unsigned w) {
        bool any=false;
        for(int i=0;i<int(rows.size());i++) if(at[i]<int(rows[i].size())) any=true;
        if(!any)return true;
        nodes++;depth=max(w,depth);
        for(int z=0;z<(digit<0?n:1);z++) {
            int d=digit<0?(route?n-1-z:z):digit;
            tick();
            Node q;
            Bits legal=(Bits(1)<<n)-1;
            bool ok=true;
            for(int j=0;j<int(rows.size());j++) {
                int i=route?int(rows.size())-1-j:j;
                if(at[i]==int(rows[i].size())) continue;
                if(route) endpoints(q.moves[i],i,at[i],history[i],d,used);
                else forward(q.moves[i],i,at[i],history[i],d,used);
                if(q.moves[i].empty()) {ok=false;break;}
                q.order[q.size++]=i;
                if(!route && (law&1)) {
                    Bits local=0;
                    for(auto &e:q.moves[i])
                        local|=e.after<0?legal:Bits(1)<<e.after;
                    legal&=local;
                    if(!legal){ok=false;break;}
                }
            }
            if(!ok) continue;
            Pos t=at,h={};
            if(route || !(law&1)){
                if(combine(q,0,t,h,used,-1,w))return true;
            } else {
                // -1 suffix moves satisfy every candidate. A non-forced
                // digit could only be left over if all panels ended.
                stable_sort(q.order,q.order+q.size,[&](int i,int j){
                    return q.moves[i].size()<q.moves[j].size();
                });
                while(legal) {
                    int next=uint64_t(legal)?__builtin_ctzll(legal):64+__builtin_ctzll(legal>>64);
                    legal&=legal-1;
                    tick();
                    if(combine(q,0,t,h,used,next,w))return true;
                }
            }
        }
        return false;
    }
    int solve(){
        if(cpu()>deadline) return -2;
        try{return visit({},{},0,-1,0);}catch(Cap&){return -1;}
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    int n,longest,cap,k,law,a;
    double end=stod(argv[2]);
    while(cin>>n>>longest>>cap>>k>>law>>a){
        Search s{};
        s.n=n;s.longest=longest;s.capacity=cap;s.a=a;s.law=law;
        s.deadline=end;s.route=stoi(argv[1]);
        assert(n>1 && n<=82 && k>0 && k<=9 && a>=0 && a<n);
        s.rows.resize(k);
        for(auto &v:s.rows){
            int m;cin>>m;assert(m>0 && m<=140);
            v.resize(m);
            for(auto &x:v){cin>>x;assert(x>=0 && x<n);}
        }
        int status=s.solve();
        cout<<status<<" "<<s.branches<<" "<<s.nodes<<" "<<s.depth<<" "<<cpu()<<"\n";
    }
}
