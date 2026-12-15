#define STEADY
#include "price.hpp"
// Branch and verify using the allowed sizes of one rank. Singletons are
// left available on both sides. No integer cover can disappear in both.
struct Whole {
    Instance p,r;
    Budget b,c;
    int rows,rounds,tries;
    int nodes=0,proofs=0,failed=0,depth=0,steps=0;
    vector<Mask> path;
    mt19937 gen{820};
    Whole(const Case& a,U cap,int h,int rounds,int trials):
        p(a,false),r(a,true),b{0,cap},c{0,cap},rows(h),rounds(rounds),tries(trials){}
    bool valid(Mask col){
        int m=countbits(col);
        return m==1 || !(col&~p.graphs[m].live);
    }
    void seed(Columns& lp,const Columns* parent,int retry){
        if(parent)for(auto f:parent->sets)if(valid(f))lp.add(f);
        if(retry!=1 && p.L>=2){
            auto &g=p.graphs[2];
            for(Mask f=g.live;f;f&=f-1){
                int y=first(f);
                for(Mask t=g.adj[y]&f;t;t&=t-1)lp.add(bit(y)|bit(first(t)));
            }
        }
        if(retry>=2){
            List order=p.by_size;
            for(int j=0;j<20;j++){
                shuffle(order.begin(),order.end(),gen);
                for(int m=3;m<=p.upper;m++){
                    auto &g=p.graphs[m];
                    Mask group=0,pool=g.live;
                    for(int y:order)if(bit(y)&pool){
                        group|=bit(y);
                        if(countbits(group)==m){lp.add(group);break;}
                        pool&=g.adj[y];
                    }
                }
            }
        }
    }
    int solve(const Columns* parent,int level){
        if(++nodes>tries)throw Limit{};
        depth=max(depth,level);
        Columns lp(p.n);
        Cost D=SCALE+82;
        Weights v{};
        bool ready=false;
        for(int retry=0;retry<4 && !ready;retry++){
            lp=Columns(p.n);
            seed(lp,parent,retry);
            for(int it=0;it<rounds;it++){
                if(!lp.simplex())break;
                v=lp.costs();
                Price search(v,b);
                int added=0;
                for(int m=p.upper;m>=2;m--){
                    auto &g=p.graphs[m];
                    Mask avail=g.live;
                    for(int t=0;t<rows && avail;t++){
                        Mask f=search.find(g,avail,m,D);
                        if(!f)break;
                        added+=lp.add(f);
                        avail^=f;
                    }
                }
                if(added)continue;
                ready=true;break;
            }
            steps+=lp.steps;
        }
        if(!ready){++failed;return -1;}
        if(sum(v,bit(p.n)-1)>p.A*D){
            Proof check{v,c};
            for(int i=0;i<p.n;i++)assert(v[i]<=D);
            for(int m=2;m<=p.L;m++){
                const Graph& g=r.graphs[m];
                assert(check.ok(g,g.live,m,D));
            }
            ++proofs;
            return 0;
        }
        // Integral optimum is itself a candidate; check all ranks.
        Mask used=0;
        vector<Mask> proposed;
        for(int i=0;i<p.n;i++)if(lp.value[i]>0.99999){
            proposed.push_back(lp.sets[lp.basis[i]]);
            used|=proposed.back();
        }
        if(int(proposed.size())==p.A && used==bit(p.n)-1){
            path=proposed;return 1;
        }
        // Choose the rank and size that splits the fractional solution
        // most evenly. The union of the branches, not this suggestion,
        // is the reason an exclusion is sound.
        double mass[82][83]{};
        for(int i=0;i<p.n;i++){
            Mask group=lp.sets[lp.basis[i]];
            int size=countbits(group);
            for(Mask t=group;t;t&=t-1)mass[first(t)][size]+=lp.value[i];
        }
        int x=-1,k=-1;
        double best=1e-6;
        for(int y:p.by_size){
            int remaining=0;
            for(int m=2;m<=p.upper;m++)remaining+=bool(p.graphs[m].live&bit(y));
            if(remaining<2)continue;
            double active=1-mass[y][1];
            for(int m=2;m<=p.upper;m++)if(p.graphs[m].live&bit(y)){
                double balance=min(mass[y][m],active-mass[y][m]);
                if(balance>best){best=balance;x=y;k=m;}
            }
        }
        if(x<0){
            ++failed;
            return -1;
        }
        int status=0;
        Mask origin[83]{},replay[83]{};
        for(int m=2;m<=p.L;m++){
            origin[m]=p.graphs[m].live;
            replay[m]=r.graphs[m].live;
        }
        for(bool keep:{true,false}){
            for(int m=2;m<=p.L;m++){
                p.graphs[m].live=origin[m];
                r.graphs[m].live=replay[m];
                if((k==m)!=keep){
                    p.graphs[m].live&=~bit(x);
                    r.graphs[m].live&=~bit(x);
                }
            }
            int value=solve(&lp,level+1);
            if(value==1)return 1;
            if(value<0)status=-1;
        }
        for(int m=2;m<=p.L;m++){
            p.graphs[m].live=origin[m];
            r.graphs[m].live=replay[m];
        }
        return status;
    }
};
int main(){
    Case a;
    int rows,rounds,trials;
    U limit;
    while(cin>>rows>>rounds>>limit>>trials && read(a)){
        Whole w(a,limit,rows,rounds,trials);
        int status=-1;
        try{
            Clique{w.b,false}.tighten(w.p);
            status=w.solve(nullptr,0);
        }catch(Limit&){}
        cout<<w.nodes<<' '<<w.proofs<<' '<<w.depth<<' '<<w.failed<<' '<<status<<' '<<w.b.work<<' '<<w.c.work<<' '<<w.steps;
        if(status==1)for(auto x:w.path)cout<<' '<<U(x)<<' '<<U(x>>64);
        cout<<endl;
    }
}
