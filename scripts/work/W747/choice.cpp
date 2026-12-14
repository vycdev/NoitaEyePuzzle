#include "model.hpp"
#include <stdexcept>
using namespace std;
namespace{
struct Event {int first,y,t,a,b;Word options;};
struct Gap {int i,j,span,start;};
struct Search {
    int m,n,nodes=0,kind;
    int64_t orders=0,proofs=0,leaves=0;
    int uncertain=0;
    vector<Event> e;
    vector<int> at[N],order;
    vector<Gap> cmp[N];
    Mask choose[N+1][N+1]{},volume=0;
    Word all;
    int draws[274];
    vector<Mask> valid;
    Search(const Packet&p,int v):n(p.n),kind(v){
        for(int i=0;i<=n;i++){
            choose[i][0]=choose[i][i]=1;
            for(int j=1;j<i;j++)choose[i][j]=choose[i-1][j-1]+choose[i-1][j];
        }
        long long s=p.origin;
        draws[0]=s;
        for(int j=1;j<=273;j++)draws[j]=s=s*16807%P;
        for(auto&row:p.rows){
            int start=e.size();
            for(int t=0;t<int(row.size());t++){
                int y=row[t];
                at[y].push_back(e.size());
                e.push_back({start,y,t,0,0,0});
            }
        }
        for(int y=0;y<n;y++){
            order.push_back(y);
            for(int i:at[y])for(int j:at[y])if(i<j){
                int f=e[i].first==e[j].first?i+1:e[j].first;
                int len=f==i+1&&e[i].first==e[j].first?j-i:e[j].t+e[i].t+2;
                if(len<=110)cmp[y].push_back({i,j,len,f});
            }
            stable_sort(cmp[y].begin(),cmp[y].end(),[](Gap a,Gap b){return a.span<b.span;});
        }
        stable_sort(order.begin(),order.end(),[&](int a,int b){return at[a].size()>at[b].size();});
    }
#ifdef ARCS
#ifdef LONG_ARCS
#include "long.hpp"
#else
#include "arcs.hpp"
#endif
    void chronological(){
        int intro[N];fill_n(intro,n,1000);
        for(auto x:e)intro[x.y]=min(intro[x.y],x.t);
        stable_sort(order.begin(),order.end(),[&](int a,int b){return intro[a]<intro[b];});
    }
#endif
    void prepare(int size,const Packet&p){
        m=size;all=(Word(1)<<m)-1;
        long long s=p.origin;
        int ref[274];
        for(int t=1;t<=273;t++){
            s=16807*(s%127773)-2836*(s/127773);
            if(s<=0)s+=P;
            ref[t]=int(s);
        }
        for(auto &x:e){
            int t=x.t;
            int k=kind==2?2*t+1:t+1;
            int a=kind==1?0:p.mode,b=kind==1?1:p.mode;
            auto draw=[&](int i,int r){return (1LL*draws[i]*(m-r)+r*(P/2))/P;};
            x.a=draw(k,a);x.b=draw(k+(kind!=1),b);
            x.options=0;
            for(int j=0;j<2;j++){
                int y=kind==1?j:p.mode;
                int index=kind==1?t+1:kind==2?2*t+j+1:t+j+1;
                long long z=1LL*(m-y)*ref[index];
                int v=z/P+(y&&2*(z%P)>P);
                x.options|=Word(1)<<v;
            }
            assert(x.options==((Word(1)<<x.a)|(Word(1)<<x.b)));
        }
    }
    Word rotate(Word u,int d)const{return ((u<<d)&all)|(u>>(m-d));}
    // Independent check in forward time. Compare prefix supports rather
    // than summing signed terms. Each optional occurrence may be skipped.
    bool conflict(Gap g,Mask yes,Mask free)const{
        auto walk=[&](int l,int r){
            Word u=1;
            for(int i=l;i<=r;i++){
                Mask y=bit(e[i].y);
                Word v=yes&y?0:u;
                if((yes|free)&y)for(Word d=e[i].options;d;d&=d-1){
                    int j=__builtin_ctzll(d);
                    v|=(u>>j)|((u<<(m-j))&all);
                }
                u=v;
            }
            return u;
        };
        if(e[g.i].first==e[g.j].first)return !(walk(g.i+1,g.j)&1);
        return !(walk(e[g.i].first,g.i)&walk(e[g.j].first,g.j));
    }
    bool impossible(int y,Mask yes,Mask free,Mask &best,int &score){
        for(auto g:cmp[y]){
            if(score<=2 && g.span>16)break;
            Word sum=1,fixed=1;
            Mask involved=0;
            for(int i=g.j;i>=g.start&&sum!=all;i--){
                auto x=e[i];
                Mask r=bit(x.y);
                if(yes&r){
                    sum=rotate(sum,x.a)|rotate(sum,x.b);
                    fixed=rotate(fixed,x.a)|rotate(fixed,x.b);
                }else if(free&r){
                    sum|=rotate(sum,x.a)|rotate(sum,x.b);
                    involved|=r;
                }
            }
            if(e[g.i].first!=e[g.j].first)
                for(int i=g.i;i>=e[g.i].first&&sum!=all;i--){
                    auto x=e[i];
                    Mask r=bit(x.y);
                    if(yes&r){
                        sum=rotate(sum,m-x.a)|rotate(sum,m-x.b);
                        fixed=rotate(fixed,m-x.a)|rotate(fixed,m-x.b);
                    }else if(free&r){
                        sum|=rotate(sum,m-x.a)|rotate(sum,m-x.b);
                        involved|=r;
                    }
                }
            if(!(sum&1)){
                assert(conflict(g,yes,free));++proofs;return true;
            }
            if(!(fixed&1)&&involved&&countbits(involved)<score){score=countbits(involved);best=involved;}
        }
        return false;
    }
    void complete(Mask u){
        ++leaves;
        // Never drop a large unresolved or expensive leaf from the bound.
        int ways=1;
        if(m<=8)for(int j=2;j<=m;j++)ways*=j;
        if(m>8||orders+ways>5000000){valid.push_back(u);uncertain++;return;}
        orders+=ways;
        vector<int> perm;
        for(Mask v=u;v;v&=v-1)perm.push_back(low(v));
        int pos[N]={};
        vector<int> subset;
        for(int i=0;i<int(e.size());i++)if(u&bit(e[i].y))subset.push_back(i);
        bool works=false;
        do{
            for(int j=0;j<m;j++)pos[perm[j]]=j;
            int base=-1,last=0;
            bool ok=true;
            for(int i:subset){
                auto x=e[i];
                if(base!=x.first){last=0;base=x.first;}
                int d=(pos[x.y]+m-last)%m;
                if(x.a!=d&&x.b!=d){ok=false;break;}
                last=pos[x.y];
            }
            // Inverse movement through the full packet, reverse order
            // of demands. Reconstruct the prior cursor from occurrences.
            bool test=true;
            for(Mask t=u;t&&test;t&=t-1)for(int i:at[low(t)]){
                int prev=0;
                for(int j=i-1;j>=e[i].first;j--)if(u&bit(e[j].y)){prev=pos[e[j].y];break;}
                bool hit=false;
                for(Word v=e[i].options;v;v&=v-1)
                    if(perm[(prev+__builtin_ctzll(v))%m]==e[i].y)hit=true;
                if(!hit){test=false;break;}
            }
            assert(test==ok);
            if(ok){works=true;break;}
        }while(next_permutation(perm.begin(),perm.end()));
        if(works)valid.push_back(u);
    }
    void charge(){
#ifndef ARCS
        if(++nodes>5000000||(!(nodes&4095)&&double(clock())/CLOCKS_PER_SEC>=1798))throw runtime_error("cap");
#else
        if(nodes>=5000000||(!(nodes&4095)&&double(clock())/CLOCKS_PER_SEC>=1798))throw runtime_error("cap");
        ++nodes;
#endif
    }
    Mask tree(Mask yes,Mask free){
        charge();
        int a=countbits(yes),f=countbits(free);
#ifdef LONG_ARCS
        // Inclusion contracts the child domain. Count its entire original
        // binomial slice, including all excluded pairs, in the parent.
        for(Mask u=yes;u;u&=u-1)free&=~ban[low(u)];
        if(a+countbits(free)<m)return choose[f][m-a];
        if(a+countbits(free)==m){
#else
        if(a+f==m){
#endif
            yes|=free;free=0;
        }
        if(a==m)free=0;
#ifdef ARCS
        if(arc_fail(yes,free))return choose[f][m-a];
#endif
        Mask best=free;int score=N+1;
        for(Mask t=yes;t;t&=t-1)if(impossible(low(t),yes,free,best,score))return choose[f][m-a];
        if(!free){complete(yes);return choose[f][m-a];}
#ifdef ARCS
        best=free;
#endif
        int y=low(best);
        for(int z:order)if(bit(z)&best){y=z;break;}
        Mask left=tree(yes|bit(y),free^bit(y));
        Mask total=left+tree(yes,free^bit(y));
        assert(total==choose[countbits(free)][m-a]);
        return total+choose[f][m-a]-choose[countbits(free)][m-a];
    }
    void scan(int size,const Packet&p){
        prepare(size,p);
        Mask live=bit(n)-1,v=0;
        bool change=true;
        while(change&&countbits(live)>=m){
            change=false;
            for(int y:order)if(live&bit(y)){
                charge();
                Mask best=0;int score=N+1;
                if(impossible(y,bit(y),live^bit(y),best,score)){
                    live^=bit(y);change=true;
                    v+=choose[countbits(live)][m-1];
                    if(countbits(live)<m)break;
                }
            }
        }
#ifdef LONG_ARCS
        if(countbits(live)>=m)incompatible(live);
#endif
        if(countbits(live)>=m)v+=tree(0,live);
        assert(v==choose[n][m]);volume+=v;
    }
};
}
int main(){
    Packet p;
    int kind,lines,lo,hi,queries;
    while(cin>>p.n>>p.origin>>p.mode>>kind>>lines>>lo>>hi>>queries){
        clock_t c=clock();
        p.rows.resize(lines);
        for(auto&row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        Search s(p,kind);
#ifdef ARCS
        s.chronological();
#endif
        for(int j=0;j<queries;j++){
            int m,y;cin>>m;
            Mask u=0;
            for(int i=0;i<m;i++){cin>>y;u|=bit(y);}
            s.prepare(m,p);
            Mask yes=0,free=bit(p.n)-1;
            for(int z:s.order){
                free^=bit(z);yes|=u&bit(z);
                Mask best=0;int score=N+1;
                for(Mask t=yes;t;t&=t-1)assert(!s.impossible(low(t),yes,free,best,score));
#ifdef ARCS
                assert(!s.arc_fail(yes,free));
#endif
            }
        }
        try{
            for(int m=lo;m<=hi;m++)s.scan(m,p);
#ifdef ARCS
            s.proofs+=s.arcs;
#endif
            cout<<s.nodes<<" "<<s.proofs<<" "<<s.leaves<<" "<<s.orders<<" "<<s.uncertain<<" "<<digits(s.volume)
                <<" "<<clock()-c;
            for(auto u:s.valid)cout<<" "<<digits(u);
            cout<<endl;
        }catch(runtime_error&){cout<<"CAP "<<s.nodes<<" "<<clock()-c
#ifdef ARCS
            <<" "<<s.m
#endif
            <<endl;}
    }
}
