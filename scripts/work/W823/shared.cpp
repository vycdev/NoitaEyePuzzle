#include "streams.hpp"
#include <cstring>
// Extra matches after the first occurrence of a letter must lie on
// a chain of points (t,a), with a nondecreasing and t-a nondecreasing.
using Point=uint16_t;
int when(Point u){return u>>6;}
int qty(Point u){return u&63;}
struct Limits {
    U lo[64],hi[64];
    Limits(){memset(lo,0,64);iota(hi,hi+64,0);}
    bool has(Point u)const{return lo[when(u)]<=qty(u)&&qty(u)<=hi[when(u)];}
    void raise(int t,int a){
        for(int i=t;i<64;i++)lo[i]=max(int(lo[i]),a);
        for(int i=0;i<t;i++)lo[i]=max(int(lo[i]),a+i-t);
    }
    void lower(int t,int a){
        for(int i=t;i<64;i++)hi[i]=min(int(hi[i]),a+i-t);
        for(int i=0;i<t;i++)hi[i]=min(int(hi[i]),a);
    }
    void fix(Point u){raise(when(u),qty(u));lower(when(u),qty(u));}
};
struct Meter{
    Timer tm;
    I nodes=0,steps=0;
    void node(){if((++nodes&65535)==0)tm.check();}
};
bool certify(const U *w,const Observation &z, int budget,const Limits &d){
    int freq[30][82]={},best[30]={},lost=z.n;
    for(int t=0;t<z.n;t++){
        assert(d.lo[t]<=d.hi[t] && (!t||(d.lo[t]>=d.lo[t-1] && d.lo[t]-d.lo[t-1]<=1)));
        int c=w[t],x=z.x[t][d.lo[t]];
        best[c]=max(best[c],++freq[c][x]);
    }
    for(int count:best)lost-=count;
    assert(lost<=budget);
    return true;
}
struct Moves {
    vector<Point> forward[4096];
    Bits successor[4096]{};
    struct Edge{Point u,v;};
    vector<Edge> edges[64][64];
    explicit Moves(const Observation &z) {
        vector<Point> by[82];
        for(int i=0;i<z.n;i++)for(int a=0;a<=i;a++)by[z.x[i][a]].push_back(64*i+a);
        for(auto &list:by)for(Point u:list)for(Point v:list){
            int i=when(u),j=when(v);
            if(i<j && qty(u)<=qty(v) && qty(v)-qty(u)<=j-i){
                edges[i][j].push_back({u,v});
                forward[u].push_back(v);
                successor[u]|=bit(j);
            }
        }
    }
};
// Each chain has one unique prefix ending at its penultimate point.
// Enumerate all (also nonmaximal) chains, omitting singletons. A
// singleton need not be placed until a common path has been chosen.
struct Choose {
    const Observation &z;
    const Moves mv;
    Meter &m;
    struct Chain {int prev;Point end;U gain;};
    vector<Chain> pool;
    struct Group { vector<int> opts;int mx=0; };
    Group *dst;
    array<Group,30> base;
    int budget;
    const U *w;
    Choose(const Observation &z,Meter &m):z(z),mv(z),m(m){}
    void extend(int par,Point v,int depth,Bits allowed){
        int id=pool.size();
        pool.push_back({par,v,U(depth)});
        dst->opts.push_back(id);
        dst->mx=max(dst->mx,depth);
        if(mv.successor[v]&allowed)
            for(auto u:mv.forward[v]) if(allowed&bit(when(u)))extend(id,u,depth+1,allowed);
    }
    bool works(int id,const Limits &d)const{
        for(;id>=0;id=pool[id].prev) if(!d.has(pool[id].end))return false;
        return true;
    }
    bool solve(int rem,int need,const Limits &d){
        m.node();
        if(need<=0)return certify(w,z,budget,d);
        int score=0,which=-1,highest=0,least=0;
        for(int k=rem;k;k&=k-1)score+=base[__builtin_ctz(k)].mx;
        if(score<need)return false;
        for(int k=rem;k;k&=k-1){
            int c=__builtin_ctz(k);
            int top=0,ties=0;
            for(int id:base[c].opts){
                if(pool[id].gain<top)break;
                if(works(id,d)){top=pool[id].gain;ties++;}
            }
            score-=base[c].mx-top;
            if(score<need)return false;
            if(top>highest || (top==highest && ties<least)){
                which=c;highest=top;least=ties;
            }
        }
        assert(which>=0);
        rem^=1<<which;
        for(int id:base[which].opts){
            if(score-highest+pool[id].gain<need)break;
            if(!works(id,d))continue;
            Limits child=d;
            for(int q=id;q>=0;q=pool[q].prev)child.fix(pool[q].end);
            if(solve(rem,need-pool[id].gain,child))return true;
        }
        return score-highest>=need && solve(rem,need,d);
    }
    bool run(const U *word,int loss){
        w=word;budget=loss;
        pool.clear();
        Bits masks[30]={};
        for(int i=0;i<z.n;i++)masks[w[i]]|=bit(i);
        int eligible=0,need=z.n-loss;
        for(int c=0;c<30;c++)if(masks[c]){
            need--;
            dst=&base[c];dst->mx=0;dst->opts.clear();
            for(Bits work=masks[c];work;work&=work-1){
                int i=__builtin_ctzll(work);
                for(Bits rest=work&(work-1);rest;rest&=rest-1){
                    int j=__builtin_ctzll(rest);
                    for(auto edge:mv.edges[i][j]){
                        int parent=pool.size();
                        pool.push_back({-1,edge.u,0});
                        extend(parent,edge.v,1,masks[c]);
                    }
                }
            }
            if(dst->mx){
                eligible|=1<<c;
                sort(dst->opts.begin(),dst->opts.end(),[&](int i,int j){return pool[i].gain>pool[j].gain;});
            }
        }
        m.steps+=pool.size();
        return solve(eligible,need,Limits());
    }
};
// A second search. Split count intervals if the private maximizing
// paths cross. Limit propagation only intersects two half-planes
// through the split, leaving one side of the partition to each child.
struct Partition {
    const Observation &z;
    Meter &m;
    struct E { Point v,u; };
    vector<E> pairs[64][64],work[30];
    int budget,initial;
    const U *w;
    Point prev[4096];
    U dp[4096];
    int order[30],groups;
    explicit Partition(const Observation &z,Meter &m):z(z),m(m){
        for(int j=1;j<z.n;j++)for(int i=0;i<j;i++)
            for(int b=0;b<=j;b++)for(int a=max(0,b-j+i);a<=min(b,i);a++)
                if(z.x[i][a]==z.x[j][b])pairs[j][i].push_back({Point(64*j+b),Point(64*i+a)});
    }
    int optimize(int c,const Limits &d,Point &end){
        int best=0;
        for(auto e:work[c])dp[e.v]=dp[e.u]=0;
        for(auto [v,u]:work[c]){
            if(!d.has(v)||!d.has(u)||dp[v]>dp[u])continue;
            dp[v]=dp[u]+1;prev[v]=u;
            if(dp[v]>best){best=dp[v];end=v;}
        }
        return best;
    }
    bool split(const Limits &d,int upper,const array<U,30> &parent){
        m.node();
        array<U,30> value{};
        Point end[30]{};
        for(int i=0;i<groups;i++){
            int c=order[i];
            value[c]=optimize(c,d,end[c]);
            assert(value[c]<=parent[c]);
            upper+=value[c]-parent[c];
            if(upper<initial)return false;
        }
        // Necessary and sufficient that the union of chosen chains
        // is monotone in both coordinates, including the origin.
        int at[64];fill(at,at+64,-1);
        for(int j=0;j<groups;j++){
            int c=order[j];
            if(!value[c])continue;
            int u=end[c];
            for(int count=value[c];count>=0;count--){
                at[when(u)]=qty(u);
                if(count)u=prev[u];
            }
        }
        int last=0,count=0,worst=0,t=-1,mid=-1;
        for(int i=0;i<z.n;i++)if(at[i]>=0){
            int a=at[i],b=count+i-last;
            if(count-a>worst){worst=count-a;t=i;mid=(count+a)/2;}
            if(a-b>worst){worst=a-b;t=i;mid=(b+a)/2;}
            last=i;count=a;
        }
        if(!worst){
            auto ok=d;
            for(int i=0;i<z.n;i++)if(at[i]>=0)ok.fix(64*i+at[i]);
            return certify(w,z,budget,ok);
        }
        assert(d.lo[t]<=mid && mid<d.hi[t]);
        Limits one=d,two=d;
        one.lower(t,mid);two.raise(t,mid+1);
        return split(one,upper,value)||split(two,upper,value);
    }
    bool run(const U *word,int loss){
        w=word;budget=loss;initial=z.n-loss;
        int previous[30],back[64];fill(previous,previous+30,-1);
        for(auto &v:work)v.clear();
        for(int t=0;t<z.n;t++){
            int c=w[t];
            if(previous[c]<0)initial--;
            back[t]=previous[c];previous[c]=t;
            for(int i=back[t];i>=0;i=back[i]){
                auto &e=pairs[t][i];
                work[c].insert(work[c].end(),e.begin(),e.end());
            }
        }
        array<U,30> parent{};
        groups=0;
        for(int c=0;c<30;c++)if(!work[c].empty()){
            order[groups++]=c;
            m.steps+=work[c].size();
            parent[c]=64;
        }
        sort(order,order+groups,[&](int a,int b){return work[a].size()<work[b].size();});
        if(initial>groups*64)return false;
        return split(Limits(),groups*64,parent);
    }
};
template<class T>
void search(T &solver,const Text &book,const vector<int>&idx,int bound,ostream &out,const Timer &timer){
    int passed=0;
    for(int i:idx){
        bool ok=solver.run(book.data()+i,bound);
        out.put(char(ok));passed+=ok;
    }
    cout<<' '<<idx.size()<<' '<<passed<<' '<<solver.m.nodes<<' '<<solver.m.steps<<' '<<seconds()<<endl;
    timer.check();
}
#ifndef W823_LIB
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    Timer tm{500}; bool alt=string(argv[1])=="B";
    ofstream log(argv[2],ios::binary);
    int size,num,ncells,n;
    map<I,Stream> streams;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);
        for(auto &v:book){int x;cin>>x;v=x;}
        for(int i=0;i<ncells;i++){
            string tag;int stop,dir,loss;
            cin>>tag>>stop>>dir>>loss;
            Text y(n);
            for(auto &v:y){int x;cin>>x;v=x;}
            int m;cin>>m;
            vector<int> idx(m);
            for(auto &v:idx){cin>>v;assert(v>=0&&v+n<=size);}
            assert(cin && m<=num);
            streams.try_emplace(stop,alt,stop,64);
            Observation z(streams.at(stop),dir,y);
            cout<<tag;
            Meter meter{tm};
            if(alt){Partition b(z,meter);search(b,book,idx,loss,log,tm);}
            else {Choose a(z,meter);search(a,book,idx,loss,log,tm);}
        }
    }
    assert(cin.eof()&&log);
}
#endif
