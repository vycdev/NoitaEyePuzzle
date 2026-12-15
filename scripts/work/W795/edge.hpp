// Fast pairwise proof for batches of neighboring layouts. Work from the tightest row.
// The edge list for gh includes *all* pairs of ranks on shared clocks.
namespace byedge {
using U=unsigned __int128;
inline int bit(U x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
inline int pop(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
using State=std::array<U,83>;
struct Table {
    int n;
    U all;
    uint8_t id[82][82];
    U ok[82][96];
    // Bucket exact inverse endpoints on a common integer grid for this book.
    void build(const std::vector<int>& b,char mode){
        n=b.size();all=(U(1)<<n)-1;
        std::vector<std::vector<int>> pools(n);
        for(int i=0;i<n;i++)pools[b[i]].push_back(i);
        int scale=1;
        for(auto& p:pools)if(p.size()>1)scale=std::lcm(scale,2*(int(p.size())-1)*int(p.size()));
        int lo[96],hi[96],index[16][16],q=0;
        for(auto& row:index)row[0]=-1;
        for(auto& p:pools)if(!p.empty()){
            int m=int(p.size()); assert(m<16);
            if(index[m][0]!=-1)continue;
            for(int j=0;j<m;j++){
                int f=scale/m, r=m==1?0:scale/(2*m-2);
                int l=m==1?0:std::max(0,(2*j-1)*r);
                int h=m==1?scale:std::min(scale,(2*j+1)*r);
                if(mode!='R'){
                    l=mode=='F'?j*f:std::min(l,j*f);
                    h=mode=='F'?(j+1)*f:std::max(h,(j+1)*f);
                }
                lo[q]=l;hi[q]=h;index[m][j]=q++;
            }
        }
        // For each endpoint b collect the ordinal by increasing backward distance y.
        U by[82][96]={};
        for(int e=0;e<n;e++){
            int c=b[e],m=pools[c].size(),o=0;
            for(int y=0,a=e;y<n;y++){
                if(y && b[a]==c)o++;
                int i=index[m][o];
                id[y][a]=i;by[y][i]|=U(1)<<a;
                if(--a<0)a=n-1;
            }
        }
        // Sweep lower and upper cuts separately to find all turns intersecting each interval.
        std::vector<int> l(q),h(q);std::iota(l.begin(),l.end(),0);h=l;
        sort(l.begin(),l.end(),[&](int i,int j){return lo[i]<lo[j];});
        sort(h.begin(),h.end(),[&](int i,int j){return hi[i]<hi[j];});
        for(int y=0;y<n;y++){
            U cand=0;int t=0;
            for(int i:h){
                while(t<q && lo[l[t]]<hi[i])cand|=by[y][l[t++]];
                ok[y][i]=cand;
            }
            cand=0;t=0;
            for(int i:l){
                while(t<q && hi[h[t]]<=lo[i])cand|=by[y][h[t++]];
                ok[y][i]&=~cand;
            }
        }
#ifdef EXCEPTION
        // Opposite classes (regular vs exceptional) use independent draws.
        // On the exceptional side all intervals have the same size denominator,
        // hence intersection is exactly equality of ordinal.
        for(int size:{exceptSize,otherSize})if(size){
            U extra[82]={};
            for(int y=0;y<n;y++)for(int a=0;a<n;a++)
                if(int(pools[b[(a+y)%n]].size())==size)extra[y]|=U(1)<<a;
            for(int y=0;y<n;y++)for(int i=0;i<q;i++){
                int firstId=index[size][0];
                ok[y][i]|=(firstId<=i && i<firstId+size)?all^extra[y]:extra[y];
            }
        }
#endif
    }
};
struct Pair {uint8_t y,z;};
struct Edge {int h;std::vector<Pair> links;};
struct Graph {
    int k;
    std::vector<Edge> adj[83];
    std::vector<Pair> single[83];
    std::vector<int> order;
    Graph(int k0,const Events& ev):k(k0){
        std::vector<std::vector<std::vector<Pair>>> grid(k,std::vector<std::vector<Pair>>(k));
        for(auto [g,y,t]:ev)for(auto [h,z,u]:ev)if(t==u && (g!=h || y<z)){
            if(g==h)single[g].push_back({uint8_t(y),uint8_t(z)});
            else grid[g][h].push_back({uint8_t(y),uint8_t(z)});
        }
        for(int i=0;i<k;i++){
            order.push_back(i);
            for(int j=0;j<k;j++)if(!grid[i][j].empty())adj[i].push_back({j,grid[i][j]});
            sort(adj[i].begin(),adj[i].end(),[](auto& a,auto& b){return a.links.size()>b.links.size();});
        }
        sort(order.begin(),order.end(),[&](int a,int b){return single[a].size()>single[b].size();});
    }
    const Table *p;
    long long nodes;
    bool dfs(State d,U queue,int depth){
        #ifdef EXCEPTION
        if((++nodes&63)==0)checkcap();
#else
        if((++nodes&255)==0)checkcap();
#endif
        while(queue){
            // Prefer a small sender domain, so disjoint supports fail quickly.
            int g=-1,best=100;
            for(U r=queue;r;r&=r-1){
                int j=bit(r),s=pop(d[j]);if(s<best){g=j;best=s;if(s==1)break;}
            }
            queue^=U(1)<<g;
            for(const auto& edge:adj[g]){
                int h=edge.h;
                U old=d[h],allowed=0;
                for(U b=d[g];b;b&=b-1){
                    int a=bit(b);U cand=old;
                    for(auto [y,z]:edge.links){
                        cand&=p->ok[z][p->id[y][a]];
                        if(!cand)break;
                    }
                    allowed|=cand;
                    if(allowed==old)break;
                }
                if(!allowed)return false;
                if(allowed!=old){d[h]=allowed;queue|=U(1)<<h;}
            }
        }
        int g=-1,m=100;
        for(int i=0;i<k;i++){int s=pop(d[i]);if(s>1 && s<m){m=s;g=i;}}
        if(g<0){for(int i=0;i<k;i++)witness[i]=bit(d[i]);return true;}
        for(U b=d[g];b;b&=b-1){
            d[g]=b&-b;
            if(dfs(d,U(1)<<g,depth+1))return true;
        }
        return false;
    }
    int solve(const Table& tab){
        p=&tab;nodes=0;
        State d;d.fill(p->all);
        for(int g:order)for(auto [y,z]:single[g]){
            U keep=0;
            for(U b=d[g];b;b&=b-1)keep|=(b&-b)&p->ok[z][p->id[y][bit(b)]];
            if(!(d[g]=keep))return 0;
        }
        if(dfs(d,(U(1)<<k)-1,0))return 3;
        return nodes==1?1:2;
    }
};
}
