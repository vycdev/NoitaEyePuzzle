// Follow-up 10. Direct physical continuation (A) or grouping by the
// unmasked previous pair and inverse relabelling of required glyphs (B).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Byte=unsigned char;
using Pair=array<Byte,2>;
using Text=array<Byte,17>;
static Byte Q[6][66][82];
struct Record{
    Byte reader,clock,h,A,shape,prev;
    Byte deck[83],ref[66],z[66],x[66],options[30],key[6],inv[4];
};
struct State{
    Byte d[83];
    int shift=0;
    Pair z{};
};
struct Choice{
    Byte a,b;
    Pair val;
};
struct Path{
    State state;
    array<Byte,4> first;
    int cls;
};
inline int mod(int a){return (a%82+82)%82;}
inline int rank2(Pair p){return p[0]*82+p[1];}
inline Pair add(Pair a,Pair b){
    return {Byte((a[0]+b[0])%82),Byte((a[1]+b[1])%82)};
}
template<int Reader,bool Grouped>
struct Experiment{
    const Record& r;
    int start,second,end;
    Byte pos[83];
    Pair feedback[6724],plain[33];
    vector<Path> passes;
    long long admitted[4]={},joint[4]={};
    array<int,8> sample{-1};
    Experiment(const Record& c):r(c){
        start=(r.shape?21:25)-r.h;
        second=(r.shape?27:33)-r.h;
        end=(r.shape?31:49)-r.h;
        for(int i=0;i<83;i++) pos[r.deck[i]]=i;
        for(int i=0;i<6724;i++){
            int u=i/82,v=i%82;
            feedback[i]=input(-r.key[2]*u-r.key[3]*v,-r.key[4]*u-r.key[5]*v);
        }
        for(int t=0;t<66;t+=2) plain[t/2]=input(r.x[t],r.x[t+1]);
    }
    Pair input(int p,int q)const{
        if(Grouped){
            int x=mod(p-r.key[0]*q);
            return {Byte(x),Byte(mod(q-r.key[1]*x))};
        }else return {Byte(mod(r.inv[0]*p+r.inv[1]*q)),Byte(mod(r.inv[2]*p+r.inv[3]*q))};
    }
    inline Byte read(State& s,int t,int z)const{
        int u=Q[r.clock][t][z];
        if(Reader==0) s.d[0]=r.deck[u+(u>=pos[s.d[0]])];
        else{
            int i=1+(u+s.shift)%82;
            swap(s.d[0],s.d[i]);
            if(Reader==2) s.shift=i%82;
        }
        return s.d[0];
    }
    inline void align(State& s)const{
        if(s.shift){
            rotate(s.d+1,s.d+1+s.shift,s.d+83);
            s.shift=0;
        }
    }
    inline void pairout(State& s,int t,Pair a,Byte *g)const{
        s.z=add(a,feedback[rank2(s.z)]);
        g[0]=read(s,t,s.z[0]);
        g[1]=read(s,t+1,s.z[1]);
    }
    State original(int n)const{
        State s;
        copy(r.deck,r.deck+83,s.d);
        s.d[0]=r.prev;
        for(int t=0;t<n;t+=2){
            Byte xy[2];
            pairout(s,t,plain[t/2],xy);
            assert(xy[0]==r.ref[t] && xy[1]==r.ref[t+1]);
            assert(s.z[0]==r.z[t] && s.z[1]==r.z[t+1]);
        }
        align(s);
        return s;
    }
    vector<Choice> choices(int t,bool edit0,bool edit1)const{
        vector<Choice> options;
        for(int i=0;i<r.A;i++) for(int j=0;j<r.A;j++){
            Byte u=r.options[i],v=r.options[j];
            if((u!=r.x[t])==edit0 && (v!=r.x[t+1])==edit1)
                options.push_back({u,v,input(u,v)});
        }
        return options;
    }
    void prefix(){
        auto left=choices(start,true,true),right=choices(start+2,true,true);
        const State base=original(start),goal=original(second);
        for(auto &a:left){
            State mid=base;
            Byte xy[2];
            pairout(mid,start,a.val,xy);
            if(xy[0]==r.ref[start] || xy[1]==r.ref[start+1]) continue;
            for(auto &b:right){
                State endstate=mid;
                pairout(endstate,start+2,b.val,xy);
                if(xy[0]==r.ref[start+2] || xy[1]==r.ref[start+3]) continue;
                bool ok=true;
                for(int t=start+4;t<second;t+=2){
                    pairout(endstate,t,plain[t/2],xy);
                    if(xy[0]!=r.ref[t] || xy[1]!=r.ref[t+1]){ok=false;break;}
                }
                if(!ok) continue;
                align(endstate);
                bool same=equal(endstate.d,endstate.d+83,goal.d);
                int cls=(goal.z==endstate.z)*2+same;
                admitted[cls]++;
                passes.push_back({endstate,{a.a,a.b,b.a,b.b},cls});
            }
        }
    }
    void hit(const Path& p,const Choice& a,const Choice& b,long long amount){
        joint[p.cls]+=amount;
        if(sample[0]<0){
            copy(p.first.begin(),p.first.end(),sample.begin());
            sample[4]=a.a;sample[5]=a.b;sample[6]=b.a;sample[7]=b.b;
        }
    }
    void direct(){
        auto left=choices(second,!r.shape,true);
        auto right=choices(second+2,!r.shape,!r.shape);
        map<int,long long> cache;
        for(auto &p:passes){
            long long mult=1;
            if(Reader==0){
                int code=rank2(p.state.z);
                if(cache.count(code)){
                    joint[p.cls]+=cache[code];continue;
                }
            }
            long long hits=0;
            for(auto &a:left){
                State middle=p.state;
                Byte xy[2];
                pairout(middle,second,a.val,xy);
                if((xy[0]==r.ref[second])!=bool(r.shape) || xy[1]==r.ref[second+1]) continue;
                for(auto &b:right){
                    State s=middle;
                    pairout(s,second+2,b.val,xy);
                    if((xy[0]==r.ref[second+2])!=bool(r.shape) ||
                       (xy[1]==r.ref[second+3])!=bool(r.shape)) continue;
                    bool ok=true;
                    for(int t=second+4;t<=end;t+=2){
                        pairout(s,t,plain[t/2],xy);
                        if(xy[0]!=r.ref[t] || (t<end && xy[1]!=r.ref[t+1])){ok=false;break;}
                    }
                    if(ok){hit(p,a,b,mult);hits++;}
                }
            }
            if(Reader==0) cache[rank2(p.state.z)]=hits;
        }
    }
    void grouped(){
        map<int,vector<int>> buckets;
        for(int i=0;i<int(passes.size());i++) buckets[rank2(passes[i].state.z)].push_back(i);
        auto left=choices(second,!r.shape,true);
        auto right=choices(second+2,!r.shape,!r.shape);
        for(auto &entry:buckets){
            auto &ids=entry.second;
            auto &base=passes[ids.front()].state;
            vector<Text> goal(ids.size());
            array<vector<int>,83> lookup;
            int pivot=r.shape?0:4;
            for(int i=0;i<int(ids.size());i++){
                Byte inverse[83];
                if(Reader){
                    auto &s=passes[ids[i]].state;
                    for(int k=0;k<83;k++) inverse[s.d[k]]=base.d[k];
                }else{
                    iota(inverse,inverse+83,0);
                    assert(passes[ids[i]].state.d[0]==base.d[0]);
                }
                for(int t=second;t<=end;t++) goal[i][t-second]=inverse[r.ref[t]];
                lookup[goal[i][pivot]].push_back(i);
            }
            for(auto &a:left){
                State mid=base;
                Byte seq[18];
                pairout(mid,second,a.val,seq);
                for(auto &b:right){
                    State s=mid;
                    pairout(s,second+2,b.val,seq+2);
                    pairout(s,second+4,plain[second/2+2],seq+4);
                    auto &match=lookup[seq[pivot]];
                    if(match.empty()) continue;
                    bool computed=false;
                    for(int i:match){
                        auto &want=goal[i];
                        bool ok=true;
                        for(int t=0;t<=(r.shape?4:5);t++){
                            bool diff=r.shape?t==1:t<4;
                            if((seq[t]==want[t])==diff){ok=false;break;}
                        }
                        if(!ok) continue;
                        if(!computed){
                            for(int t=second+6;t<=end;t+=2)
                                pairout(s,t,plain[t/2],seq+(t-second));
                            computed=true;
                        }
                        if(!r.shape && !equal(seq+6,seq+17,want.begin()+6)) continue;
                        hit(passes[ids[i]],a,b,1);
                    }
                }
            }
        }
    }
    void run(){
        original(66);
        prefix();
        if(!passes.empty()){
            if(Grouped) grouped();
            else direct();
        }
        for(auto v:admitted) printf("%lld ",v);
        for(auto v:joint) printf("%lld ",v);
        for(auto x:sample) printf("%d ",x);
        puts("");
    }
};
template<bool Grouped>
void run(const Record &r){
    if(r.reader==0) Experiment<0,Grouped>(r).run();
    if(r.reader==1) Experiment<1,Grouped>(r).run();
    if(r.reader==2) Experiment<2,Grouped>(r).run();
}
int main(int argc,char **argv){
    if(fread(Q,1,sizeof Q,stdin)!=sizeof Q) return 1;
    Record r;
    while(fread(&r,1,sizeof r,stdin)==sizeof r){
        if(argc>1 && argv[1][0]=='B') run<true>(r);
        else run<false>(r);
    }
}
