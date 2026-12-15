#define W791_LOCAL_LIBRARY
#include "local.cpp"
// A set intersecting every overestimated support need not produce the moves
// needed to reach those same supports.
struct Needs {
    bool blocked=false;
    Mask forced=0;
    vector<Mask> sets;
};
const Mask ALL=bit(83)-1;
struct Extra {
    const Local &m;
    const Packet &p;
    int f;
    int limit=37,clocks=40,panels=9;
    map<Mask,Needs> cache;
    int splits=0,dead=0,extra=0,peak=0,additional=0;
    Extra(const Local &a,const Packet &b,int frame):m(a),p(b),f(frame){}
    Both reset(){
        Both z{};
        for(int j=0;j<N;j++){
            z.d[j]=bit(p.d[j]);z.pos[p.d[j]]=bit(j);
        }
        return z;
    }
    Mask readers(Both &state,int h,int t,Mask banned){
        int g=p.w[h][f+t];
        Mask full=state.pos[g];
        Mask test=0;
        for(int j=0;j<N;j++) if(state.d[j]&bit(g)) test|=bit(j);
        assert(full==test);
        Mask z=m.viaPositions(state.pos,g,0,banned);
        assert(z==(full&~banned) && z==m.viaDeck(state.d,g,0,banned));
        if(p.known[0]) assert(z&bit(p.truth[h][t]));
        return full;
    }
    Needs trace(Mask out){
        Needs req;
        Both states[9];
        for(auto &s:states)s=reset();
        for(int t=0;t<clocks;t++){
            for(int h=0;h<panels;h++){
                Mask sites=readers(states[h],h,t,out)&~out;
                if(!sites){req.blocked=true;return req;}
                if(pop(sites)==1) req.forced|=sites;
                else req.sets.push_back(sites);
            }
            if(pack(req.forced,req.sets)>limit){req.blocked=true;return req;}
        }
        stable_sort(req.sets.begin(),req.sets.end(),[](Mask x,Mask y){return pop(x)<pop(y);});
        return req;
    }
    // Return the potential first outside readers up to a contradiction,
    // or ALL when there is a trajectory relaxation on the proposed bank.
    Mask departure(Mask in,Mask out){
        for(int h=0;h<panels;h++){
            Both z=reset();
            Mask first=0;
            for(int t=0;t<clocks;t++){
                Mask all=readers(z,h,t,ALL^in);
                first|=all&~(in|out);
                if(!(all&in)) return first;
            }
        }
        return ALL;
    }
    int visit(Mask in,Mask out){
        assert(!(in&out));
        peak=max(peak,pop(in));
        if(pop(in)>limit){dead++;return 0;}
        if(pop(in)==limit) out=ALL^in;
        Mask branch=0;
        {
            if(cache.size()>512) cache.clear();
            auto it=cache.find(out);
            if(it==cache.end()) it=cache.emplace(out,trace(out)).first;
            auto &req=it->second;
            in|=req.forced;
            if(req.blocked || pack(in,req.sets)>limit){dead++;return 0;}
            for(Mask sites:req.sets) if(!(sites&in)){branch=sites;break;}
        }
        if(!branch){
            branch=departure(in,out);
            if(branch==ALL) return 1;
            extra++;
            if(!branch || pop(in)==limit){dead++;return 0;}
            additional++;
        }
        assert(branch && !(branch&(in|out)));
        // Partition by the first chosen bit in this necessary disjunction.
        // The last choice does not require another binary split.
        for(Mask v=branch;v;v&=v-1){
            if(double(clock())/CLOCKS_PER_SEC>=1450) return 2;
            if(v&(v-1)){
                if(splits==200000)return 2;
                splits++;
            }
            Mask b=v&-v;
            assert(!(b&(in|out)) && pop(b)==1);
            int ret=visit(in|b,out);
            if(ret) return ret;
            out|=b;
        }
        return 0;
    }
};
#ifndef W791_EXTRA_LIBRARY
int main(){
    vector<pair<int,int>> log;
    for(int i=N-1;i>0;i--){int j;cin>>j;log.emplace_back(i,j);}
    Local fwd(log);
    reverse(log.begin(),log.end());
    Local back(log);
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            Mask slots=0;
            for(auto &row:p.truth) for(int r:row) slots|=bit(r);
            Extra z(p.known[1]?back:fwd,p,p.known[0]);
            assert(z.visit(slots,ALL^slots)==1);
            cout<<p.name<<" "<<pop(slots)<<endl;
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            double begin=double(clock())/CLOCKS_PER_SEC;
            Extra z(r?back:fwd,p,f);
            int code=z.visit(0,0);
            if(!code) assert(z.dead==z.splits+1);
            cout<<p.name<<" "<<f<<" "<<r<<" "<<code<<" "<<z.splits<<" "<<z.dead<<" "<<z.extra
                <<" "<<z.peak<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
        }
    }
}
#endif
