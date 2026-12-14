// Lower bounds only. Every proof returned here is checked on the original
// supplied equations before counting a certified negative.
#include "decision.hpp"
#include <iostream>
#include <string>
#include <ctime>
#include <sys/resource.h>
using namespace feedback;
using U=uint8_t;
using Trace=array<U,80>;
using W=uint64_t;
struct Instance{
    int a,d,n;
    const U* w;
    const U* z;
    int h(int t) const {return t<d?a:w[t-d];}
};
inline int first(Bits b){return W(b)?__builtin_ctzll(b):64+__builtin_ctzll(W(b>>64));}
inline int sizebits(Bits b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
inline Bits bit(int j){return Bits(1)<<j;}
struct Conflict {
    Bits plus=0,minus=0;
    Bits affected(int d) const { Bits b=plus|minus; return b|(b>>d); }
};
struct Proof {
    vector<Conflict> cert;
    vector<Proof> kids;
};
// Independent verifier. Coefficients must cancel for every X and H variable.
// The residual sum cannot cancel. An edit outside 'need' touches no involved
// equation. A packing and a complete case split are different proof nodes.
Bits validate(Instance in,Conflict c,Bits erased){
    int x[MAXA]{},h[MAXA+1]{},delta=0;
    Bits need=0;
    assert(c.plus && c.minus && !(c.plus&c.minus));
    for(int sign:{1,-1}){
        Bits b=sign>0?c.plus:c.minus;
        while(b){
            int t=first(b);b&=b-1;
            assert(t<in.n);
            need|=bit(t);
            if(t>=in.d)need|=bit(t-in.d);
            x[in.w[t]]+=sign;
            h[t<in.d?in.a:in.w[t-in.d]]+=sign;
            delta+=sign*in.z[t];
        }
    }
    for(int i=0;i<in.a;i++)assert(x[i]==0 && h[i]==0);
    assert(h[in.a]==0 && delta%82!=0 && !(need&erased));
    return need;
}
void verify(Instance in,const Proof& p,Bits edits,int left){
    assert(left>=0 && !p.cert.empty());
    if(p.kids.empty()){
        Bits used=edits;
        for(auto c:p.cert)used|=validate(in,c,used);
        assert(int(p.cert.size())>left);
    }else{
        assert(p.cert.size()==1 && left>0);
        auto b=validate(in,p.cert[0],edits);
        int k=0;
        for(int i=0;i<in.n;i++)if(b&bit(i)){
            assert(k<int(p.kids.size()));
            verify(in,p.kids[k++],edits|bit(i),left-1);
        }
        assert(k==int(p.kids.size()));
    }
}
// The forest is unweighted. Its root paths carry symmetric differences of
// edge sets. A redundant edge closes a simple alternating cycle.
struct Forest {
    int par[V];
    Bits path[V];
    explicit Forest(int a){
        for(int i=0;i<=2*a;i++){par[i]=i;path[i]=0;}
    }
    int find(int v,Bits& b)const{
        while(par[v]!=v){b^=path[v];v=par[v];}
        return v;
    }
    Bits add(int x,int y,int t){
        Bits b=bit(t);
        int i=find(x,b),j=find(y,b);
        if(i==j)return b;
        par[j]=i;path[j]=b;
        return 0;
    }
};
Conflict signcycle(Instance in,Bits b){
    int j=first(b);
    Conflict c{bit(j),0};
    b&=b-1;
    bool neg=true;
    while(b){
        int next=-1;
        for(Bits r=b;r;r&=r-1){
            int t=first(r);
            if(neg?in.w[j]==in.w[t]:in.h(j)==in.h(t)){next=t;break;}
        }
        assert(next>=0);
        j=next;
        (neg?c.minus:c.plus)|=bit(j); b^=bit(j);neg=!neg;
    }
    return c;
}
bool bad(const U* z,Conflict c){
    int k=0;
    for(Bits b=c.plus;b;b&=b-1)k+=z[first(b)];
    for(Bits b=c.minus;b;b&=b-1)k-=z[first(b)];
    return k%82;
}
// Find a contradiction on the still unaffected equations. If z is absent,
// a structural cycle suffices. A complete iteration with none proves
// consistency, since all nonforest edges then have zero residual.
Conflict choose(Instance in,Bits edits,int start,bool backwards){
    Bits banned=edits|(edits<<in.d);
    int score=1000;
    Conflict best;
    Forest f(in.a);
    for(int k=0;k<in.n;k++){
        int i=start+(backwards?-k:k);
        if(i>=in.n)i-=in.n;
        if(i<0)i+=in.n;
        if(bit(i)&banned)continue;
        Bits b=f.add(in.w[i],in.a+in.h(i),i);
        if(!b)continue;
        int cost=sizebits(b|(b>>in.d));
        if(cost>=score)continue;
        Conflict c=signcycle(in,b);
        if(in.z && !bad(in.z,c))continue;
        best=c; score=cost;
        if(cost<=4)break;
    }
    return best;
}
struct Solver {
    Instance in;
    long long nodes=0;
    int limit=100000;
    // 1 disproved, 0 erasure-feasible (relaxation only), -1 cap.
    int solve(Bits edits,int k,Proof& p){
        if(++nodes>limit)return -1;
        Bits taken=edits;
        Conflict c=choose(in,edits,0,false);
        if(!c.plus)return 0;
        for(int i=0;i<=k;i++){
            Conflict f=i==0?c:choose(in,taken,0,false);
            if(!f.plus)break;
            p.cert.push_back(f);
            taken|=f.affected(in.d);
        }
        if(int(p.cert.size())>k)return 1;
        p.cert.resize(1);
        Bits need=c.affected(in.d);
        p.kids.resize(sizebits(need));
        int j=0;
        for(;need;need&=need-1){
            int r=solve(edits|bit(first(need)),k-1,p.kids[j++]);
            if(r!=1)return r;
        }
        return 1;
    }
};
// The structural packing is common to all 36 sides. Different masks can
// satisfy different cycles. Count only violated ones for each trace.
int pack(Instance in,Conflict *c,int start,bool reverse){
    assert(!in.z);
    Bits dead=0;int len=0;
    for(;;){
        auto r=choose(in,dead,start,reverse);
        if(!r.plus)return len;
        c[len++]=r;dead|=r.affected(in.d);
        if(len>=12)return len;
    }
}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

void control(){
    int a,d,n,k,cases;
    cin>>cases;
    long long nodes=0;int pos=0,neg=0;
    for(int i=0;i<cases;i++){
        cin>>a>>d>>n>>k;
        Trace w,z;
        for(auto q:{&w,&z})for(int j=0;j<n;j++){int t;cin>>t;(*q)[j]=t;}
        int ans;cin>>ans;
        Solver solver{{a,d,n,w.data(),z.data()}};
        Proof p;
        int r=solver.solve(0,k,p);
        assert(r==ans && r>=0);
        if(r) {verify(solver.in,p,0,k);neg++;}else pos++;
        nodes+=solver.nodes;
    }
    cout<<pos<<" "<<neg<<" "<<nodes<<" "<<cpu()<<endl;
}
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    if(argv[1][0]=='C'){control();return 0;}
    int k=atoi(argv[1]);assert(k>=0 && k<=10);
    int m;cin>>m;
    vector<Trace> masks(m);
    for(auto& row:masks) for(auto& v:row){int z;cin>>z;assert(cin && z>=0 && z<82);v=z;}
    string lang;int a,n,num;
    while(cin>>lang>>a>>n>>num){
        vector<U> text(n);
        for(auto& v:text){int c;cin>>c;assert(cin && c>=0 && c<a);v=c;}
        vector<int> off(num);
        for(int& i:off){cin>>i;assert(cin && i+80<=n);}
        for(int d=1;d<=4;d++){
            long long nodes=0,maxnodes=0;
            vector<array<int,5>> tally(m);
            long long nproof=0;
            for(int j=0;j<num;j++){
                Instance in{a,d,80,text.data()+off[j],nullptr};
                Conflict packs[4][20];int sizes[4],np=0;
                for(int t=0;t<m;t++){
                    const U* z=masks[t].data();
                    bool ok=false;
                    auto original=in;original.z=z;
                    for(int i=0;i<4;i++){
                        if(i==np){
                            sizes[i]=pack(in,packs[i],(i*23)%80,i%2);
                            np++;
                        }
                        if(sizes[i]<=k)continue;
                        Bits used=0;int seen=0;
                        for(int h=0;h<sizes[i];h++){
                            auto c=packs[i][h];
                            if(!bad(z,c))continue;
                            used|=validate(original,c,used);
                            if(++seen>k)break;
                        }
                        if(seen>k){tally[t][i?1:0]++;ok=true;break;}
                    }
                    if(ok)continue;
                    Proof p;
                    Solver solver{original};
                    int r=solver.solve(0,k,p);
                    if(r==1)verify(original,p,0,k);
                    nodes+=solver.nodes;maxnodes=max(maxnodes,solver.nodes);
                    tally[t][r==1?2:r==0?3:4]++;
                }
                nproof+=m;
                if(j%512==0 && cpu()>1485){cout<<"cap "<<lang<<" "<<d<<" "<<j<<endl;return 2;}
            }
            cout<<lang<<" "<<d<<" "<<nproof<<" "<<nodes<<" "<<maxnodes<<" "<<cpu();
            for(auto& row:tally)for(int count:row)cout<<" "<<count;
            cout<<endl;
        }
    }
}
