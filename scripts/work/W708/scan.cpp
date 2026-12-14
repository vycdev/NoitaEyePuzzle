// W708. Coordinates increase by d from h. Bit zero denotes h and is always required.
// Standalone C++17. See run.py for file formats and validation.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Bits = unsigned __int128;
using Deck = array<unsigned char,83>;
using ll = long long;
constexpr Bits bit(int k){ return Bits(1)<<k; }
using Targets = array<int,3>;
struct Bank {
    Bits used=1, blocked=3;  // +1 would feed h. The -1 edge is not automatic.
    int width=1;
    void add(int v){
        used |= bit(v);
        blocked |= bit(v-1)|bit(v)|bit(v+1);
        ++width;
    }
    int maximum(int n) const {
        // Greedily take the first available site, deleting it and its right neighbor.
        // Bit zero is absent, so no wrap edge is left even if -1 is available.
        Bits rest = (bit(n)-1)&~blocked;
        int ret=width;
        while(rest){
            Bits b=rest & -rest;
            rest &= ~(b|(b<<1));
            ++ret;
        }
        return ret;
    }
};
enum Fail {PREPAIR, PREWIDTH, PREEXT, LAND, LANDEXT, PAIR, WIDTH, EXT, OK, CAP, NF};
const char* failname[]={"prePair","preWidth","preExtend","landing","landingExtend","pair","width","extend","yes","unknown"};
struct Result {
    int code[3]={OK,OK,OK};
    int at[3]={0,0,0}; // number of required observations processed; h landing ties the end of pre-scan
    int live=7;
    void kill(int j, int why, int pos){
        code[j]=why; at[j]=pos; live&=~(1<<j);
    }
    void fail(int why, int pos){
        for(int j=0;j<3;j++) if(live>>j&1) kill(j,why,pos);
    }
    void sizes(const Bank &b,int n,const Targets &a,int pos,int width,int ext){
        int mx=b.maximum(n);
        for(int j=0;j<3;j++) if(live>>j&1){
            if(b.width>a[j]) kill(j,width,pos);
            else if(mx<a[j]) kill(j,ext,pos);
        }
    }
    void push(Bank &b,int n,const Targets &a,int v,int pos,bool pre,bool safe){
        if(b.used&bit(v)) return;
        if(!safe){
            b.add(v);
            for(int j=0;j<3;j++) if((live>>j&1) && b.width>a[j]) kill(j,pre?PREWIDTH:WIDTH,pos);
            return;
        }
        if(b.blocked&bit(v)){ fail(pre ? PREPAIR : PAIR,pos); return; }
        b.add(v);
        sizes(b,n,a,pos,pre ? PREWIDTH : WIDTH,pre ? PREEXT : EXT);
    }
    void merge(const Result &left,int wanted){
        // Successful left alternatives already count. For negatives use the
        // latest first contradiction needed to eliminate every switch history.
        for(int j=0;j<3;j++) if(wanted>>j&1){
            if(left.code[j]==OK){ code[j]=OK; live|=1<<j; }
            else if(code[j]!=CAP && code[j]!=OK && (left.code[j]==CAP || at[j]<left.at[j])){
                code[j]=left.code[j]; at[j]=left.at[j];
            }
        }
    }
};
struct Op {
    string kind;
    int a,b,mult;
    Deck land{}; // physical source -> physical destination
    Op(string kind_,int i,int j,int k,int n):kind(kind_),a(i),b(j),mult(k){
        for(int v=0;v<n;v++){
            int u=v;
            if(kind=="swap") u=v==a?b:v==b?a:v;
            if(kind=="rev" && a<=v && v<=b) u=a+b-v;
            if(kind=="ins"){
                if(v==a) u=b;
                else if(a<v && v<=b) u--;
                else if(b<=v && v<a) u++;
            }
            land[v]=u;
        }
    }
};
vector<Op> menu(int n){
    vector<Op> v;
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
        v.emplace_back("swap",i,j,j-i==1 ? 4 : j-i==2 ? 2 : 1,n);
    for(int i=0;i<n;i++) for(int j=i+3;j<n;j++) v.emplace_back("rev",i,j,1,n);
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(abs(i-j)>1) v.emplace_back("ins",i,j,1,n);
    v.emplace_back("id",0,0,n,n);
    return v;
}
struct Packet {
    int n,m;
    Deck reset{};
    vector<vector<int>> y;
    void read(){
        cin>>n>>m;
        assert(3<=n && n<=83 && m>0);
        for(int i=0,v;i<n;i++){cin>>v; reset[i]=v;}
        y.resize(m);
        for(auto &row:y){
            int k;cin>>k;row.resize(k);
            for(auto &v:row) cin>>v;
        }
        assert(cin);
    }
};
struct Budget {ll count=0,limit=20000000;};
struct Search {
    const Packet &p;
    const int n,d,h;
    const bool opt,safe;
    Targets a;
    Budget &budget;
    int pre=0,first=10000;
    vector<int> stop;
    Deck coord{},slot{},start{},move{};
    map<tuple<int,Bits,int>,Result> resets;
    Bits support=0;
    Bank base;
    Result initial;
    bool same;
    Search(const Packet &pk,int dd,int hh,bool op,Targets aa,Budget &bb,bool safety=true)
        :p(pk),n(pk.n),d(dd),h(hh),opt(op),safe(safety),a(aa),budget(bb),stop(pk.m){
        assert(gcd(n,d)==1);
        for(int v=0;v<n;v++){
            int s=(h+v*d)%n;
            coord[s]=v;slot[v]=s;start[p.reset[s]]=v;
        }
        if(opt) base.blocked|=bit(n-1);
        if(safe) initial.sizes(base,n,a,0,PREWIDTH,PREEXT);
        for(int k=0;k<p.m;k++){
            const auto &row=p.y[k];
            int t=0;
            for(;t<int(row.size());){
                int v=(start[row[t]]+n-t%n)%n;
                ++t;
                if(initial.live) initial.push(base,n,a,v,++pre,true,safe);
                if(v==0){first=min(first,t-1); break;}
            }
            stop[k]=t;
        }
    }
    void set_move(const Deck &dest){
        same=true;
        support=0;
        resets.clear();
        for(int v=0;v<n;v++){
            move[v]=coord[dest[slot[v]]];
            same &= move[v]==v;
            if(move[v]!=v) support|=bit(v);
        }
    }
    void apply(Deck &q,int t) const {
        // q[c] is card c's current position with the t advances undone.
        int z=t%n;
        for(int c=0;c<n;c++){
            int i=q[c]-z;
            int j=move[i<0?i+n:i]+z;
            q[c]=j<n?j:j-n;
        }
    }
    bool affects(int k,int t,const Deck &q) const {
        int z=t%n;
        const auto &y=p.y[k];
        for(int i=t;i<int(y.size());i++){
            int v=q[y[i]]-z;
            if(support&bit(v<0?v+n:v)) return true;
        }
        return false;
    }
    Result walk(int k,int t,int count,Deck q,Bank b,Result r){
        // Entry is just after reading h, before applying or skipping the move.
        while(k<p.m){
            const auto &y=p.y[k];
            if(t==int(y.size())){
                if(++k==p.m) break;
                if(opt && !same){
                    auto key=make_tuple(k,b.used,r.live);
                    auto it=resets.find(key);
                    if(it==resets.end()){
                        Result v=walk(k,stop[k],count,start,b,r);
                        if(resets.size()<50000) resets.emplace(key,v);
                        return v;
                    }
                    for(int i=0;i<3;i++) if(r.live>>i&1){
                        const auto &v=it->second;
                        if(!(v.live>>i&1)) r.kill(i,v.code[i],v.at[i]);
                    }
                    return r;
                }
                t=stop[k]; q=start; continue;
            }
            if(opt && !same){
                if(!affects(k,t,q)) return until(k,t,count,q,b,r);
                if(budget.count==budget.limit){ r.fail(CAP,count); return r; }
                ++budget.count;
                int wanted=r.live;
                Result left=until(k,t,count,q,b,r);
                r.live &= ~left.live;
                if(!r.live) return left;
                apply(q,t);
                Result right=until(k,t,count,q,b,r);
                right.merge(left,wanted);
                return right;
            }
            apply(q,t);
            return until(k,t,count,q,b,r);
        }
        return r;
    }
    Result until(int k,int t,int count,const Deck &q,Bank b,Result r){
        const auto &y=p.y[k];
        while(t<int(y.size())){
            int v=(q[y[t]]+n-t%n)%n;
            ++t;
            r.push(b,n,a,v,++count,false,safe);
            if(!r.live) return r;
            if(v==0) break;
        }
        return walk(k,t,count,q,b,r);
    }
    Result solve(const Deck &dest){
        if(!initial.live) return initial;
        set_move(dest);
        Bank b=base; Result r=initial;
        if(!safe) return walk(0,stop[0],pre,start,b,r);
        Bits landing=bit(move[n-1]);
        if(b.used&landing) r.fail(LAND,pre);
        else {
            b.blocked|=landing;
            r.sizes(b,n,a,pre,WIDTH,LANDEXT);
        }
        if(!r.live) return r;
        return walk(0,stop[0],pre,start,b,r);
    }
    void check_path(const Deck &dest){
        set_move(dest);
        for(const auto &row:p.y){
            Deck q=start;
            for(int t=0;t<int(row.size());t++){
                int expected,fire; cin>>expected>>fire;
                int v=(q[row[t]]+n-t%n)%n;
                assert(slot[v]==expected);
                assert(!fire || v==0);
                if(fire) apply(q,t+1);
            }
        }
    }
};
struct Tally {
    ll total=0,raw=0,decisions=0;
    ll counts[3][NF]={},weighted[3][NF]={};
    map<int,ll> depth[3];
    void record(const Result &r,ll mult,ll forks,ll reps=1){
        total+=reps; raw+=mult; decisions+=forks;
        for(int i=0;i<3;i++){
            counts[i][r.code[i]]+=reps;
            weighted[i][r.code[i]]+=mult;
            if(r.code[i]!=OK && r.code[i]!=CAP) depth[i][r.at[i]]+=reps;
        }
    }
    void print(string key){
        cout<<key<<' '<<total<<' '<<raw<<' '<<decisions;
        for(int j=0;j<3;j++){
            for(int i=0;i<NF;i++) cout<<' '<<counts[j][i]<<' '<<weighted[j][i];
            cout<<' '<<depth[j].size();
            for(auto [d,c]:depth[j]) cout<<' '<<d<<' '<<c;
        }
        cout<<'\n';
    }
};
void scan(bool safe){
    string id; int frame,opt;
    while(cin>>id>>frame>>opt){
        auto t0=chrono::steady_clock::now();
        Packet p; p.read(); int n=p.n;
        if(!safe) swap(p.y[0],p.y[4]);
        auto ops=menu(n);
        map<string,array<ll,2>> mult;
        for(auto &op:ops){mult[op.kind][0]++;mult[op.kind][1]+=op.mult;}
        Budget budget;
        map<string,Tally> stats;
        map<string,array<int,2>> pres;
        for(int d=1;d<n;d++) for(int h=0;h<n;h++){
            Search s(p,d,h,opt,{27,30,37},budget,safe);
            string g=s.first==10000?"absent":frame==3?"c3+":s.first==0?"c1":s.first==1?"c2":"later";
            pres[g][0]++;
            if(!s.initial.live){
                for(auto [kind,m]:mult) stats[g+" "+kind].record(s.initial,m[1],0,m[0]);
                continue;
            }
            pres[g][1]++;
            for(auto &op:ops){
                auto before=budget.count;
                auto result=s.solve(op.land);
                stats[g+" "+op.kind].record(result,op.mult,budget.count-before);
            }
        }
        string name=id+" "+to_string(frame)+" "+to_string(opt)+" ";
        for(auto [g,k]:pres) cout<<"pre "<<name<<g<<" "<<k[0]<<" "<<k[1]<<'\n';
        for(auto &[key,t]:stats) t.print("run "+name+key);
        double elapsed=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
        cout<<"end "<<name<<elapsed<<" "<<budget.count<<endl;
        cerr<<name<<elapsed<<" s, "<<budget.count<<" decisions\n";
    }
}
#ifndef W708_SCAN_LIBRARY
int main(int argc,char **argv){
    if(argc!=2) return 1;
    string mode=argv[1];
    if(mode=="scan" || mode=="width") scan(mode=="scan");
    if(mode=="controls" || mode=="wcontrols"){
        int d,h,opt,check; Targets a;
        while(cin>>d>>h>>opt>>check>>a[0]>>a[1]>>a[2]){
            Packet p; p.read(); Budget b;
            Search s(p,d,h,opt,a,b,mode=="controls");
            Deck dest{};
            for(int i=0,v;i<p.n;i++){cin>>v; dest[i]=v;}
            if(check) s.check_path(dest);
            Result r=s.solve(dest);
            cout<<r.live<<" "<<b.count;
            for(int v:r.code) cout<<" "<<failname[v];
            cout<<"\n";
        }
    }
    if(mode=="menu"){
        for(auto &op:menu(83)){
            cout<<op.kind<<" "<<op.a<<" "<<op.b<<" "<<op.mult;
            for(int v:op.land) cout<<" "<<v;
            cout<<"\n";
        }
    }
}
#endif
