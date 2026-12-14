#include "model.hpp"
#include <stdexcept>
#include <set>
#include <tuple>
// Large pools only. Precompile sparse differences of event prefixes.
// Cheap relaxation drops the cardinality inside each individual sum DP.
namespace{
constexpr int T=136;
struct Ev {int y,t;};
struct Term {int y,t,sign;};
struct Gap {
    int i,j;
    vector<Term> terms;
    Mask affected=0;
    int serial=-1;
    array<int8_t,N> coef;
    Gap(int a,int b):i(a),j(b),coef{}{}
};
struct Rules {
    int n,length=0;
    vector<Ev> events;
    vector<Gap> gaps[N];
    vector<int> occ[N],order;
    Mask volume[N+1][N+1]{};
    Rules(const Packet&p):n(p.n){
        for(int i=0;i<=n;i++){
            volume[i][0]=volume[i][i]=1;
            for(int j=1;j<i;j++)volume[i][j]=volume[i-1][j-1]+volume[i-1][j];
        }
        for(auto&r:p.rows){
            length=max(length,int(r.size()));
            for(int t=0;t<int(r.size());t++){
                occ[r[t]].push_back(events.size());
                events.push_back({r[t],t});
            }
        }
        for(int y=0;y<n;y++){
            order.push_back(y);
            for(int i:occ[y])for(int j:occ[y])if(i<j){
                Gap row(i,j);
                int a=i-events[i].t,b=j-events[j].t;
                for(int t=0;t<=max(events[i].t,events[j].t);t++){
                    int u=a+t<=i?events[a+t].y:-1;
                    int v=b+t<=j?events[b+t].y:-1;
                    if(u==v)continue;
                    if(u!=-1)row.terms.push_back({u,t,-1});
                    if(v!=-1)row.terms.push_back({v,t,1});
                }
                if(row.terms.size()&&row.terms.size()<=80)gaps[y].push_back(std::move(row));
            }
            stable_sort(gaps[y].begin(),gaps[y].end(),[](const auto&a,const auto&b){
                return a.terms.size()<b.terms.size();
            });
            if(gaps[y].size()>20)gaps[y].erase(gaps[y].begin()+20,gaps[y].end());
        }
        auto key=[&](int y){return make_pair(gaps[y].empty()?100:int(gaps[y][0].terms.size()),-int(occ[y].size()));};
        stable_sort(order.begin(),order.end(),[&](int u,int v){return key(u)<key(v);});
    }
};
struct Proof {
    // Preorder. 0..n-1 split, -1 contradiction, -2 full projection.
    int code,i,j;
};
long long power(long long a,int h){
    long long t=1;
    while(h){
        if(h&1)t=t*a%P;
        a=a*a%P;h/=2;
    }
    return t;
}
struct Solver {
    Rules &r;
    int serial=0,m;
    int a[T],b[T],step[T],ref[T];
    int nodes=0;
    long long checked=0,full=0;
    Word mask;
    vector<Proof> log;
    vector<Mask> valid;
    Solver(Rules &rules):r(rules){}
    void state(int origin,int h,int j){
        long long s=origin*power(16807,j)%P,inc=power(16807,h);
        long long x=origin;
        for(int t=0;t<r.length;t++){
            for(int k=0;k<(t?h:j);k++){
                x=16807*(x%127773)-2836*(x/127773);
                if(x<=0)x+=P;
            }
            a[t]=s;b[t]=x;assert(s==x);
            s=s*inc%P;
        }
    }
    void prepare(int size,int mode){
        m=size;++serial;
        mask=(Word(1)<<m)-1;
        for(int t=0;t<r.length;t++){
            step[t]=(1LL*a[t]*(m-mode)+mode*(P/2))/P;
            ref[t]=(2LL*b[t]*(m-mode)+1LL*mode*P)/(2LL*P);
            assert(step[t]==ref[t]);
        }
    }
    void cache(Gap &g){
        int sum[N]={};
        for(auto term:g.terms)sum[term.y]+=step[term.t]*term.sign;
        g.affected=0;
        for(auto term:g.terms){
            int y=term.y,v=sum[y]%m;
            if(v<0)v+=m;
            g.coef[y]=v;
            if(v)g.affected|=bit(y);
        }
        g.serial=serial;
    }
    bool constraint(int y,Mask yes,Mask free,Mask &branch,int &best){
        for(auto&g:r.gaps[y]){
            if(g.terms.size()>18 && best<=3)break;
            if(g.serial!=serial)cache(g);
            int d=0;
            for(Mask u=g.affected&yes;u;u&=u-1)d+=g.coef[low(u)];
            d%=m;
            if(!d)continue;
            Mask opts=free&g.affected;
            if(countbits(opts)>=best && best<=3)continue;
            Word goal=Word(1)<<(m-d),can=1;
            for(Mask u=opts;u;u&=u-1){
                int x=g.coef[low(u)];
                can|=((can<<x)&mask)|(can>>(m-x));
                if(can&goal)break;
            }
            if(!(can&goal)){
                log.push_back({-1,g.i,g.j});return false;
            }
            if(countbits(opts)<best){best=countbits(opts);branch=opts;}
        }
        return true;
    }
    bool physical(Mask u)const{
        int pos[N],who[N],cur=0;
        fill_n(pos,r.n,-1);fill_n(who,m,-1);
        for(auto e:r.events){
            if(!e.t)cur=0;
            if(!(u&bit(e.y)))continue;
            cur=(cur+step[e.t])%m;
            if(pos[e.y]>=0&&pos[e.y]!=cur)return false;
            if(who[cur]>=0&&who[cur]!=e.y)return false;
            who[cur]=e.y;pos[e.y]=cur;
        }
        return true;
    }
    void tree(Mask yes,Mask free){
        if(++nodes>5000000)throw runtime_error("nodes");
        if(countbits(yes)+countbits(free)==m){yes|=free;free=0;}
        if(countbits(yes)==m){
            int x=physical(yes);
            log.push_back({-2,x,0});return;
        }
        int best=N+1;Mask split=free;
        for(Mask u=yes;u;u&=u-1)if(!constraint(low(u),yes,free,split,best))return;
        int y=low(split);
        for(Mask u=split;u;u&=u-1)if(r.occ[low(u)].size()>r.occ[y].size())y=low(u);
        log.push_back({y,0,0});
        tree(yes|bit(y),free^bit(y));
        tree(yes,free^bit(y));
    }
    // Checker recovers contributions from physical panel clocks, reversing
    // the sign and using a right rotation instead of the search DP.
    void check(int i,int j,Mask yes,Mask free){
        auto &e=r.events;
        assert(e[i].y==e[j].y&&(yes&bit(e[i].y)));
        int val[N]={},fixed=0;
        Mask opt=0;
        auto add=[&](int x,int sign){
            int y=e[x].y;
            if(yes&bit(y))fixed+=sign*ref[e[x].t];
            if(free&bit(y)){val[y]+=sign*ref[e[x].t];opt|=bit(y);}
        };
        if(i-e[i].t==j-e[j].t){
            for(int x=i+1;x<=j;x++)add(x,-1);
        }else{
            for(int t=e[i].t;t>=0;t--)add(i-t,1);
            for(int t=e[j].t;t>=0;t--)add(j-t,-1);
        }
        int d=fixed%m;if(d<0)d+=m;
        Word reach=Word(1)<<d;
        for(;opt;opt&=opt-1){
            int x=(-val[low(opt)])%m;
            if(x<0)x+=m;
            if(x)reach|=(reach>>x)|((reach<<(m-x))&mask);
        }
        assert(!(reach&1));++checked;
    }
    bool replay(Mask u)const{
        int at[N],cursor=0;
        fill_n(at,r.n,-1);
        Mask used=0;
        for(auto e:r.events){
            if(!e.t)cursor=0;
            if(!(u&bit(e.y)))continue;
            cursor+=ref[e.t];
            if(cursor>=m)cursor-=m;
            if(at[e.y]!=-1){
                if(at[e.y]!=cursor)return false;
            }else{
                if(used&bit(cursor))return false;
                used|=bit(cursor);at[e.y]=cursor;
            }
        }
        return true;
    }
    Mask audit(size_t &at,Mask yes,Mask free){
        auto q=log.at(at++);
        int left=m-countbits(yes),available=countbits(free);
        if(q.code>=0){
            Mask y=bit(q.code);
            assert((free&y)&&available>left&&left>0);
            Mask v=audit(at,yes|y,free-y);
            return v+audit(at,yes,free-y);
        }
        if(q.code==-1)check(q.i,q.j,yes,free);
        else{
            assert(left==0||left==available);
            if(left)yes|=free;
            bool ok=replay(yes);
            assert(ok==q.i);
            if(ok)valid.push_back(yes);
            full++;
        }
        return r.volume[available][left];
    }
    void scan(int size,int mode){
        prepare(size,mode);
        log.clear();
        // Repeatedly remove impossible ranks. Removal certificates
        // partition by the first deleted member that was included.
        Mask live=bit(r.n)-1;
        bool changed=true;
        while(changed && countbits(live)>=m){
            changed=false;
            for(int y:r.order)if(live&bit(y)){
                if(++nodes>5000000)throw runtime_error("nodes");
                Mask branch=0;int best=N+1;
                if(!constraint(y,bit(y),live^bit(y),branch,best)){
                    live^=bit(y);changed=true;
                    if(countbits(live)<m)break;
                }
            }
        }
        size_t limit=log.size();
        if(countbits(live)>=m)tree(0,live);
        Mask available=bit(r.n)-1,covered=0;
        size_t idx=0;
        for(;idx<limit;idx++){
            Proof q=log[idx];assert(q.code==-1);
            int y=r.events[q.i].y;
            assert(available&bit(y));
            available-=bit(y);
            check(q.i,q.j,bit(y),available);
            covered+=r.volume[countbits(available)][m-1];
        }
        if(countbits(available)>=m)covered+=audit(idx,0,available);
        assert(idx==log.size()&&covered==r.volume[r.n][m]);
    }
};
}
#ifndef PRICES
int main(){
    Packet p;
    int rows,lo,hi,h0,h1,arm,queries;
    while(cin>>p.n>>p.origin>>p.mode>>rows>>lo>>hi>>h0>>h1>>arm>>queries){
        p.rows.resize(rows);
        for(auto&row:p.rows){
            int n;cin>>n;row.resize(n);
            for(int &y:row)cin>>y;
        }
        Rules r(p);
        Solver s(r);
        for(int i=0;i<queries;i++){
            int h,j,m;cin>>h>>j>>m;
            Mask u=0;
            for(int k=0;k<m;k++){int y;cin>>y;u|=bit(y);}
            s.state(p.origin,h,j);
            s.prepare(m,p.mode);
            assert(s.physical(u)&&s.replay(u));
            Mask yes=0,free=bit(p.n)-1;
            for(int z:r.order){
                free^=bit(z);yes|=u&bit(z);
                int best=N+1;
                Mask choice=0;
                for(Mask y=yes;y;y&=y-1)assert(s.constraint(low(y),yes,free,choice,best));
            }
        }
        for(int h=h0;h<=h1;h++){
            int done=0,peak=0,caps=0;
            long long nodes=0;
            clock_t c=clock();
            set<Mask> distinct;
            s.full=s.checked=0;
            for(int j=arm<0?h+1:1;j<=(arm>2?arm-2:arm<0?83:h);j++){
                if(arm==1&&j!=1&&j!=h)continue;
                if(arm==2&&(j==1||j==h))continue;
                if(arm>2&&j!=arm-2)continue;
                s.state(p.origin,h,j);
                s.nodes=0;
                s.valid.clear();
                try{
                    for(int m=lo;m<=hi;m++)s.scan(m,p.mode);
                    distinct.insert(s.valid.begin(),s.valid.end());++done;
                }catch(runtime_error&){caps++;}
                peak=max(peak,s.nodes);nodes+=s.nodes;
            }
            cout<<h<<" "<<done<<" "<<caps<<" "<<nodes<<" "<<peak<<" "<<s.checked<<" "<<s.full<<" "<<clock()-c;
            for(auto u:distinct)cout<<" "<<digits(u);
            cout<<endl;
        }
        if(queries)cout<<"Q "<<queries<<endl;
    }
}
#endif
