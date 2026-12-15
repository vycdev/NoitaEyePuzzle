#include "price.hpp"
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    int rows,rounds,trials;
    U limit;
    while(cin>>rows>>rounds>>limit>>trials && read(a)){
        Instance p(a,false),r(a,true);
        Budget b{0,limit},c{0,limit};
        int status=-1,iteration=0;
        Columns lp(p.n);
        vector<Mask> path;
        Cost total=0;
        Weights v{};
        try{
            Clique{b,false}.tighten(p);
#ifdef STEADY
            if(a.L>=2){
                auto &g=p.graphs[2];
                for(Mask f=g.live;f;f&=f-1){
                    int y=first(f);
                    for(Mask t=g.adj[y]&f;t;t&=t-1)lp.add(bit(y)|bit(first(t)));
                }
            }
#endif
            for(;iteration<rounds;iteration++){
                if(!lp.simplex())break;
                v=lp.costs();total=sum(v,bit(p.n)-1);
                Price search(v,b);
                int added=0;
                for(int m=p.upper;m>=2;m--){
                    auto &g=p.graphs[m];
                    Mask avail=g.live;
                    for(int t=0;t<rows && avail;t++){
                        auto f=search.find(g,avail,m,SCALE+82);
                        if(!f)break;
                        assert(countbits(f)==m && sum(v,f)>SCALE+82);
                        added+=lp.add(f);
                        avail^=f;
                    }
                }
                if(added)continue;
                if(total>p.A*(SCALE+82)){
                    Proof proof{v,c};
                    for(int y=0;y<a.n;y++)assert(v[y]<=SCALE+82);
                    for(int m=2;m<=a.L;m++){
                        auto &g=r.graphs[m];
                        assert(proof.ok(g,g.live,m,SCALE+82));
                    }
                    status=0;
                }else{
                    Budget limited{0,U(trials)};
                    Select take(lp,limited);
                    if(take.search(bit(p.n)-1,p.A,v)){
                        path=take.path;
                        status=1;
                    }
                }
                break;
            }
        }catch(Limit&){}
        cout<<iteration<<' '<<lp.steps<<' '<<lp.sets.size()<<' '<<total<<' '<<status<<' '<<b.work<<' '<<c.work<<" 0";
        if(status==1)for(auto x:path)cout<<' '<<U(x)<<' '<<U(x>>64);
        cout<<'\n';
    }
}
