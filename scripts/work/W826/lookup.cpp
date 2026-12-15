// W826 Follow-up 5. Each node i chooses a register h, and F[h] must
// be in S[i]. Child register options are 2h,2h+1 reduced to width m.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
using namespace std;
using B=uint32_t;
using Mask=uint16_t;
#ifdef FOUR
constexpr int N=1100,H=16;
#else
constexpr int N=1100,H=8;
#endif
struct Cap {};
struct Problem {
    int a,n,k,which,limit;
    double seconds,start;
    B S[N],initial[H+1]{},answer[H]{};
#ifdef BINDING
    int col[N][31];
#endif
    int parent[N],child[N][9],degree[N]{};
    long long splits=0,nodes=0,passes=0;
    int deepest=0;
    double elapsed() const { return (clock()-start)/CLOCKS_PER_SEC; }
    void visit(int d){
        deepest=max(deepest,d);
        if((++nodes%128)==1 && elapsed()>=seconds) throw Cap{};
    }
    void branch(){
        if(splits>=limit) throw Cap{};
        ++splits;
    }
    bool read(){
        if(!(cin>>a>>n>>k>>which>>limit>>seconds)) return false;
        start=clock();
        assert(n>0 && n<=N && (k==2 || k==4 || k==8 || (k==16 && H>=16)));
        for(int h=0;h<k;h++) cin>>initial[h];
        for(int i=0;i<n;i++){
            int p;
            cin>>p>>S[i];
            assert(p<i);
            parent[i]=p;
            if(p>=0){
                assert(degree[p]<9);
                child[p][degree[p]++]=i;
            }
        }
#ifdef BINDING
        cin>>initial[k];
        for(int i=0;i<n;i++) for(int v=0;v<=a;v++) cin>>col[i][v];
#endif
        return true;
    }
    bool finish(const B *d){
        for(int h=0;h<k;h++){
            assert(d[h]);
            answer[h]=__builtin_ctz(d[h]);
        }
        return true;
    }
};

#ifdef BINDING
#include "binding.h"
#endif
struct Config {
    Mask live[N];
    B domain[H+1];
};
struct Propagate {
    Problem& p;
    Mask forward[1<<H]{},back[1<<H]{};
    Propagate(Problem& job):p(job){
        for(int mask=1;mask<(1<<p.k);mask++)
            for(int h=0;h<p.k;h++) if(mask&(1<<h)){
                forward[mask]|=3<<((2*h)%p.k);
                back[mask]|=(1<<(h/2))|(1<<(h/2+p.k/2));
            }
    }
    bool narrow(Config &s,int pick,bool fresh=true){
        int pending[N];
        bool active[N];
        fill_n(active,p.n,false);
        int count=0;
        auto update=[&](int i,Mask m){
            if((s.live[i]&m)==s.live[i]) return true;
            s.live[i]&=m;
            if(!s.live[i]) return false;
            if(!active[i]){ active[i]=true; pending[count++]=i; }
            return true;
        };
        if(pick>=0){
            pending[count++]=pick;
            active[pick]=true;
        } else {
            for(int i=0;i<p.n;i++){
                Mask poss=0;
                for(int h=0;h<p.k;h++) if(s.domain[h]&p.S[i]) poss|=1u<<h;
                s.live[i]=poss&(fresh ? 65535 : s.live[i])&(p.parent[i]<0 ? 3 : (1<<p.k)-1);
                if(!s.live[i]) return false;
                active[i]=true;
                pending[count++]=i;
            }
        }
        while(count){
            ++p.passes;
            int i=pending[--count];
            active[i]=false;
            Mask m=s.live[i];
            if(!(m&(m-1))){
                int h=__builtin_ctz(m);
                B d=s.domain[h]&p.S[i];
                if(!d) return false;
                if(d!=s.domain[h]){
                    s.domain[h]=d;
                    for(int t=0;t<p.n;t++)
                        if((s.live[t]&m) && !(p.S[t]&d) && !update(t,Mask(~m))) return false;
                }
            }
            int u=p.parent[i];
            if(u>=0 && !update(u,back[m])) return false;
            for(int j=0;j<p.degree[i];j++)
                if(!update(p.child[i][j],forward[m])) return false;
        }
        return true;
    }
    bool solve(Config& s,int pick=-1,int depth=0){
        p.visit(depth);
        if(!narrow(s,pick)) return false;
#ifdef BINDING
        Marks required=0;
        for(;;){
            int status=groups(p,s.live,s.domain,required);
            if(status<0) return false;
            if(!status) break;
            if(!narrow(s,-1,false)) return false;
        }
#endif
        int choice=-1,score=1000000;
        for(int i=0;i<p.n;i++){
            B m=s.live[i];
            if(!(m&(m-1))) continue;
            int cost=0,cut=0;
            for(B q=m;q;q&=q-1){
                B d=s.domain[__builtin_ctz(q)];
                cost+=__builtin_popcount(d&p.S[i]);
                cut+=bool(d&~p.S[i]);
            }
            if(!cut) continue;
            cost+=3*__builtin_popcount(m);
            if(cost<score){ score=cost; choice=i; }
        }
        if(choice<0) return p.finish(s.domain);
        p.branch();
        for(B z=s.live[choice];z;z&=z-1){
            Config copy;
            copy_n(s.domain,p.k+1,copy.domain);
            copy_n(s.live,p.n,copy.live);
            copy.live[choice]=z&-z;
            if(solve(copy,choice,depth+1)) return true;
        }
        return false;
    }
    bool run(){
        Config s;
        copy_n(p.initial,p.k+1,s.domain);
        return solve(s);
    }
};

// B. No propagation queue. Recursively pin a node history. Recompute
// suffix feasibility bottom up and supported histories from the roots.
// Intersect F domains from unique states and repeat to a fixed point.
struct Project {
    Problem& p;
    B up[1<<H]{},down[1<<H]{};
    Mask pins[N];
    Project(Problem& job):p(job){
        for(int m=0;m<(1<<p.k);m++) for(int h=0;h<p.k;h++){
            int i=(2*h)&(p.k-1);
            if(m&(3<<i)) up[m]|=1<<h;
            if(m&(1<<h)) down[m]|=3<<i;
        }
        for(int i=0;i<p.n;i++) pins[i]=(p.parent[i]<0 ? 3 : (1<<p.k)-1);
    }
    bool search(const B *input,int depth=0){
        p.visit(depth);
        B d[H+1],reachable[N];
        copy_n(input,p.k+1,d);
        bool changed;
#ifdef BINDING
        B zeros=0,ones=0;
        copy_n(pins,p.n,reachable);
#endif
        do {
            ++p.passes;
            changed=false;
            for(int i=0;i<p.n;i++){
                B m=0;
                for(int h=0;h<p.k;h++) m|=B((p.S[i]&d[h])!=0)<<h;
#ifdef BINDING
                reachable[i]&=m;
#else
                reachable[i]=pins[i]&m;
#endif
            }
            for(int i=p.n-1;i>=0;i--){
                if(!reachable[i]) return false;
                int j=p.parent[i];
                if(j>=0) reachable[j]&=up[reachable[i]];
            }
            for(int i=0;i<p.n;i++){
                int j=p.parent[i];
                if(j>=0) reachable[i]&=down[reachable[j]];
                B m=reachable[i];
                if(!m) return false;
                if(!(m&(m-1))){
                    B &x=d[__builtin_ctz(m)];
                    if(x&~p.S[i]){
                        x&=p.S[i];
                        if(!x) return false;
                        changed=true;
                    }
                }
            }
#ifdef BINDING
            if(!changed){
                int test=edges(p,reachable,d,zeros,ones);
                if(test<0) return false;
                changed=test;
            }
#endif
        }while(changed);
        int at=-1,least=1000000;
        for(int i=p.n-1;i>=0;i--){
            B m=reachable[i];
            if((m&(m-1))==0) continue;
            int cells=0,uncertain=0;
            for(B z=m;z;z&=z-1){
                B options=d[__builtin_ctz(z)];
                B ok=options&p.S[i];
                cells+=__builtin_popcount(ok)+4;
                uncertain+=ok!=options;
            }
            if(uncertain && cells<least){ least=cells; at=i; }
        }
        if(at<0) return p.finish(d);
        p.branch();
        Mask orig=pins[at];
        for(int j=p.k-1;j>=0;j--) if(reachable[at]&(1<<j)){
            pins[at]=1<<j;
            if(search(d,depth+1)) return true;
        }
        pins[at]=orig;
        return false;
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Problem p;
        if(!p.read()) break;
        int answer;
        try {
            answer=p.which==0 ? Propagate(p).run() : Project(p).search(p.initial);
        } catch(Cap&){ answer=-1; }
        cout<<answer<<' '<<p.splits<<' '<<p.nodes<<' '<<p.passes<<' '<<p.deepest<<' '<<p.elapsed();
        if(answer==1) for(int h=0;h<p.k;h++) cout<<' '<<p.answer[h];
        cout<<endl;
    }
}
