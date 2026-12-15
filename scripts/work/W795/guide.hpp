// Anonymous turn-order heuristic for the arbitrary digit relaxation.
// Every feasible turn stays in the exact search regardless of its weight.
struct Guide{
    struct Option{uint8_t a,o;};
    using Vec=array<double,11>;
    struct Link{
        int g,v,m;
        vector<Option> active;
        Vec in{},out{};
    };
    using Scores=array<array<double,82>,83>;
    Scores weight{},belief{};
    bool ready=false;
    void init(Problem& p,Domain d,int m[][82],int o[][82]){
        vector<Link> links;
        vector<int> at(p.k*p.T*11,-1);
        vector<Vec> prod(p.T*11);
        for(int g=0;g<p.k;g++)for(Bits b=d[g];b;b&=b-1)weight[g][ix(b)]=1.;
        for(auto [g,y,t]:p.events){
            for(Bits b=d[g];b;b&=b-1){
                int a=ix(b),r=m[y][a],v=t*11+r;
                if(prefer)weight[g][a]*=r==1?.08:r-1;
                if(r==1)continue;
                int& j=at[g*p.T*11+v];
                if(j<0){
                    j=int(links.size());
                    links.push_back({g,v,r,{}});
                    links.back().in.fill(1./r);
                }
                links[j].active.push_back({uint8_t(a),uint8_t(o[y][a])});
            }
        }
        for(auto& e:links){
            Bits seen=0;int used=0;
            for(auto x:e.active)if(!(seen&(Bits(1)<<x.a))){
                seen|=Bits(1)<<x.a;
                e.active[used++]=x;
                if(!prefer)weight[e.g][x.a]*=e.m;
            }
            e.active.resize(used);
        }
        // Constraints connect each turn either to one exact digit or to every digit.
        // Leave out the receiving edge in both message directions.
        for(int it=0;it<48;it++){
            belief=weight;
            for(auto& e:links)for(auto x:e.active)belief[e.g][x.a]*=e.in[x.o];
            for(int g=0;g<p.k;g++){
                double v=accumulate(belief[g].begin(),belief[g].end(),0.);
                if(!(v>0) || !isfinite(v))return;
                for(int a=0;a<p.n;a++)belief[g][a]/=v;
            }
            for(auto& v:prod)v.fill(1.);
            for(auto& e:links){
                double off=1.;
                e.out.fill(0.);
                for(auto x:e.active){
                    double b=belief[e.g][x.a];off-=b;
                    e.out[x.o]+=b/e.in[x.o];
                }
                for(int i=0;i<e.m;i++){
                    e.out[i]+=max(off,1e-10);
                    prod[e.v][i]*=e.out[i];
                }
            }
            double change=0.;
            for(auto& e:links){
                Vec next{};
                double total=0.;
                for(int i=0;i<e.m;i++)total+=(next[i]=prod[e.v][i]/e.out[i]);
                if(!(total>0) || !isfinite(total))return;
                for(int i=0;i<e.m;i++){
                    change=max(change,abs(e.in[i]-next[i]/total));
                    e.in[i]=max(1e-6,.4*e.in[i]+.6*next[i]/total);
                }
            }
            if(change<1e-6)break;
            if(p.elapsed()>p.limit)throw Cap{};
        }
        ready=true;
    }
    int first(int j,Bits b){
        if(!ready)return 0;
        double top=0.;
        for(;b;b&=b-1)top=max(top,belief[j][ix(b)]);
        return top<.55?0:int(top*10000.);
    }
    int loss(int g,int a){
        return ready?int(-600*log(max(1e-16,belief[g][a]))):0;
    }
};
