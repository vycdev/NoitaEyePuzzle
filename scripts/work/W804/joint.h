// Practice-only union of terminal queries. At most one per clock.
// A query changes exactly one terminal output, leaving the others intact.
struct Request{
    int g,t;
    U keep,extra;
};
struct Bundle {
    vector<Request> tests;
    int ng;
    void read(int m,int n){
        int count;
        int ok=scanf("%d%d",&ng,&count);
        assert(ok==2 && ng>0 && ng<n && count>0 && count<=9);
        tests.resize(count);
        bool seen[N]{};
        for(auto& q:tests){
            ok=scanf("%d%d%u%u",&q.g,&q.t,&q.keep,&q.extra);
            assert(ok==4 && q.g>=0 && q.g<ng && q.t>=ng && q.t<n && !seen[q.t]);
            assert(q.keep && !((q.keep|q.extra)>>m));
            seen[q.t]=true;
        }
    }
    // Search uses H and minus k. Collect the sums the two domains allow.
    int candidate(const Domains& d,int m,U full) const {
        int wanted=-1,forced=-1;
        for(int i=0;i<int(tests.size());++i){
            auto q=tests[i];
            U vals=0,hs=d[q.g];
            for(U b=d[q.t];b;b&=b-1){
                int z=low(b);
                vals|=((hs>>z)|(hs<<(m-z)))&full;
                if((vals&q.keep) && (vals&q.extra))break;
            }
            if(vals&q.extra)wanted=i;
            if(!(vals&q.keep)){
                if(forced>=0 || !(vals&q.extra))return -1;
                forced=i;
            }
        }
        return forced<0?wanted:forced;
    }
    void complete(Domains& d,int i,int m) const{
        for(auto& q:tests){
            assert(size_of(d[q.g])==1);
            U can=0;
            for(U b=d[q.t];b;b&=b-1)
                if(((&q==&tests[i])?q.extra:q.keep)&(1u<<((low(d[q.g])+m-low(b))%m)))can|=b&-b;
            assert(can);
            d[q.t]=can;
        }
    }
    // Checker uses -H and +k. Test each disjunct separately by
    // trying every legal row against all remaining predecessor values.
    bool possible(const Domains& d,int m) const {
        for(auto& target:tests){
            bool valid=true;
            for(auto& q:tests){
                bool met=false;
                for(U mask=(&q==&target?q.extra:q.keep);mask && !met;mask&=mask-1)
                    for(U b=d[q.g];b;b&=b-1)if(d[q.t]&(1u<<((low(mask)+low(b))%m))){
                        met=true;break;
                    }
                if(!met){valid=false;break;}
            }
            if(valid)return true;
        }
        return false;
    }
} bundle;
