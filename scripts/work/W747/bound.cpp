#define BOUND
#include "graph.cpp"
namespace {
using VI=vector<int>;
using Lists=vector<VI>;
// Every listed edge was checked directly, increasing, with no duplicates.
// Independently count the entire directed relation (no reflection shortcut)
// by subtracting unions of rows forbidden by a rank or a clock conflict.
long long recount(const Network& g){
    constexpr int B=64;
    const int base=N;
    long long total=0;
    vector<array<Word,B>> forbidden(N+T*4);
    vector<VI> codes(g.n);
    for(int j=0;j<g.n;j++){
        auto &v=g.a[j];
        for(Mask u=v.pool;u;u&=u-1)codes[j].push_back(low(u));
        for(int i=2;i>=0;i--)for(Word u=v.used[i];u;u&=u-1){
            int k=__builtin_ctzll(u);
            int b=((v.low[i]>>k)&1)+2*((v.high[i]>>k)&1);
            codes[j].push_back(base+4*(64*i+k)+b);
        }
    }
    for(int s=0;s<g.n;s+=64*B){
        int end=min(g.n,s+64*B);
        for(auto &row:forbidden)row.fill(0);
        for(int i=s;i<end;i++){
            int q=(i-s)/64;
            Word bit=Word(1)<<(i%64);
            for(int x:codes[i]){
                if(x<base)forbidden[x][q]|=bit;
                else for(int b=1;b<=3;b++)forbidden[base+((x-base)^b)][q]|=bit;
            }
        }
        total+=1LL*(end-s)*g.n;
        for(auto&row:codes){
            Word buf[B]={};
            for(int x:row){
                const auto&f=forbidden[x];
                for(int w=0;w<B;w++)buf[w]|=f[w];
            }
            for(Word v:buf)total-=__builtin_popcountll(v);
        }
    }
    return total;
}
// Branch-and-bound with local independent color classes. Colorings are
// proof objects. Check every class and every child set independently.
struct Cliques {
    Network &g;
    int lower,nodes=0,roots=0,pass=0;
    long long colors=0;
    VI degree;
    clock_t start;
    struct Record { VI order,ends; };
    vector<Record> log;
    Cliques(Network&graph,int initial):g(graph),lower(initial),degree(g.n),start(clock()){
        for(int i=0;i<g.n;i++)for(int j:g.edges[i]){degree[i]++;degree[j]++;}
    }
    bool edge(int i,int j)const{return g.a[i].fits(g.a[j]);}
    Record coloring(const VI& p,int gap){
        Record ans;
        VI live=p,next;
        while(!live.empty()){
            int before=ans.order.size();
            next.clear();
            for(int x:live){
                bool ok=true;
                for(int h=before;h<int(ans.order.size());h++)if(edge(x,ans.order[h])){ok=false;break;}
                if(ok)ans.order.push_back(x);
                else next.push_back(x);
            }
            ans.ends.push_back(ans.order.size());
            if(int(ans.ends.size())+int(next.size())<=gap){
                for(int x:next){ans.order.push_back(x);ans.ends.push_back(ans.order.size());}
                break;
            }
            live.swap(next);
        }
        return ans;
    }
    void visit(const VI&p,int depth){
        if(++nodes>5000000 || (nodes%2048==1 && double(clock()-start)/CLOCKS_PER_SEC>=135))
            throw runtime_error("nodes_or_time");
        int idx=log.size();
        log.emplace_back();
        Record a=coloring(p,lower-depth);
        for(int c=int(a.ends.size())-1;c>=0&&c+1+depth>lower;c--){
            int stop=c?a.ends[c-1]:0;
            for(int i=a.ends[c]-1;i>=stop;i--){
                if(depth+c+1<=lower)break;
                if(depth+1>lower)lower=depth+1;
                if(depth+1+stop<=lower)continue;
                int v=a.order[i];
                VI child;
                child.reserve(stop);
                for(int j=0;j<stop;j++)if(edge(v,a.order[j]))child.push_back(a.order[j]);
                if(int(child.size())+depth+1<=lower)continue;
                visit(child,depth+1);
            }
        }
        log[idx]=std::move(a);
    }
    // A positive extension sets the next bound; certificate checker
    // must use the *final* upper bound even at previously visited nodes.
    // Log is preorder, so child links cannot be inferred when bounds rise.
    // Replay the evolving bound in exactly the original order instead.
    bool independent(int x,int y)const{
        auto &a=g.a[x],&b=g.a[y];
        if(a.pool&b.pool)return false;
        for(int i=2;i>=0;--i){
            Word both=a.used[i]&b.used[i];
            if((a.high[i]&both)!=(b.high[i]&both))return false;
            if((a.low[i]&both)!=(b.low[i]&both))return false;
        }
        return true;
    }
    void check(VI p,int depth,int &index){
        const auto&r=log.at(index++);
        auto sorted=r.order;
        sort(sorted.begin(),sorted.end());sort(p.begin(),p.end());
        assert(sorted==p);
        int start=0;
        for(int e:r.ends){
            assert(e>start&&e<=int(p.size()));
            for(int i=start;i<e;i++)for(int j=start;j<i;j++)
                assert(!independent(r.order[i],r.order[j]));
            start=e;
        }
        assert(start==int(p.size()));
        colors+=r.ends.size();
        for(int c=int(r.ends.size());c>0;--c){
            if(depth+c<=pass)break;
            int lim=c==1?0:r.ends[c-2];
            for(int i=r.ends[c-1];i>lim&&depth+c>pass;){
                int v=r.order[--i];pass=max(pass,depth+1);
                if(depth+1+lim<=pass)continue;
                VI child;
                for(int j=lim-1;j>=0;j--)
                    if(independent(r.order[j],v))child.push_back(r.order[j]);
                if(depth+1+int(child.size())>pass)check(std::move(child),depth+1,index);
            }
        }
    }
    void run(){
        // Reorient by ascending degree. Put mirrors next to each other.
        // Equal-pool orders cannot coexist, so reflection preserves the
        // earlier endpoint of each edge in this block order.
        VI order(g.n),rank(g.n);
        iota(order.begin(),order.end(),0);
        auto key=[&](int i){return make_tuple(degree[i],min(i,g.mirror[i]),i);};
        sort(order.begin(),order.end(),[&](int i,int j){return key(i)<key(j);});
        for(int i=0;i<g.n;i++){
            rank[order[i]]=i;
            assert(degree[i]==degree[g.mirror[i]]);
        }
        Lists later(g.n);
        for(int i=0;i<g.n;i++)for(int j:g.edges[i]){
            if(rank[i]<rank[j])later[i].push_back(j);else later[j].push_back(i);
        }
        for(int i=g.n-1;i>=0;i--){
            int v=order[i];
            if(v>g.mirror[v])continue;
            VI &p=later[v];
            if(int(p.size())+1<=lower)continue;
            sort(p.begin(),p.end(),[&](int x,int y){return rank[x]>rank[y];});
            roots++;
            int cursor=0;
            pass=lower;
            log.clear();
            visit(p,1);
            check(p,1,cursor);
            assert(pass==lower && cursor==int(log.size()));
        }
    }
};
}
int main(int argc,char**argv){
    Packet p;
    int m,lines,queries;
    while(cin>>p.n>>m>>lines>>queries){
        assert(queries>=0&&queries<=p.n);
        clock_t t=clock();
        p.rows.resize(lines);
        for(auto& row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        Enum a(p,m);
        a.enumerate();
        if(queries){
            Mask denied=0;
            vector<int> reserved(queries);
            for(int &y:reserved){cin>>y;denied|=bit(y);}
            assert(countbits(denied)==queries);
            auto it=remove_if(a.cand.begin(),a.cand.end(),[&](const Order&o){return bool(o.pool&denied);});
            a.cand.erase(it,a.cand.end());
            for(auto &z:a.cand)for(int y:reserved)assert(!(z.pool&bit(y)));
        }
        Network g(m,a.cand);
        int b=argc>1?atoi(argv[1]):m==2?16:m==3?7:4;
        try{
            g.build();
            clock_t c=clock();
            bool audit=argc>2;
            if(audit)assert(recount(g)==g.joined*2);
            clock_t v=clock();
            Cliques solve(g,b);
            try{
                solve.run();
                cout<<"OK ";
            }catch(runtime_error&){
                cout<<"CAP ";
            }
            cout<<g.n<<" "<<g.joined<<" "<<b<<" "<<solve.lower<<" "<<solve.roots<<" "
                <<solve.nodes<<" "<<solve.colors<<" "<<c-t<<" "<<v-c<<" "<<clock()-v<<endl;
        }catch(runtime_error&){cout<<"CAP_GRAPH "<<clock()-t<<endl;}
    }
}
