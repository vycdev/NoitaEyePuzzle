#define W791_LOCAL_LIBRARY
#include "local.cpp"
struct Cover {
    const Local &m;
    const Packet &p;
    int f;
    int splits=0,empty=0,big=0,packfail=0;
    int peak=0;
    int solve(Mask in,Mask out){
        assert(!(in&out));
        peak=max(peak,pop(in));
        if(pop(in)>37){big++;return 0;}
        if(pop(in)==37) out=(bit(N)-1)^in;
        Both states[9]{};
        int total=0;
        for(int h=0;h<9;h++){
            total=max(total,int(p.w[h].size())-f);
            for(int i=0;i<N;i++){
                states[h].d[i]=bit(p.d[i]);
                states[h].pos[p.d[i]]=bit(i);
            }
        }
        vector<Mask> sets;
        Mask entered=in;
        for(int t=0;t<total;t++){
            for(int h=0;h<9;h++) if(t+f<(int)p.w[h].size()){
                int g=p.w[h][t+f];
                auto &z=states[h];
                Mask a=m.viaPositions(z.pos,g,0,out);
                Mask b=m.viaDeck(z.d,g,0,out);
                assert(a==b && !(a&out));
                if(p.known[0]) assert(a&bit(p.truth[h][t]));
                if(!a){empty++;return 0;}
                if(pop(a)==1) in|=a;
                else if(!(a&in)) sets.push_back(a);
            }
            if(pop(in)>37){big++;return 0;}
            if((t%6==5 || t+1==total) && pack(in,sets)>37){packfail++;return 0;}
        }
        if(pop(in)==37 && entered!=in) return solve(in,out);
        // Any unsatisfied requirement must acquire a new slot. Selecting the
        // narrowest one first only changes proof length.
        stable_sort(sets.begin(),sets.end(),[](Mask a,Mask b){return pop(a)<pop(b);});
        if(pack(in,sets)>37){packfail++;return 0;}
        Mask smallest=0;
        for(Mask s:sets) if(!(s&in)){smallest=s;break;}
        if(!smallest) return 1;
        if(splits==200000 || double(clock())/CLOCKS_PER_SEC>=1450) return 2;
        splits++;
        Mask x=smallest&-smallest;
        assert(pop(x)==1 && !(x&(in|out)));
        int first=solve(in|x,out);
        if(first) return first;
        return solve(in,out|x);
    }
};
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
            Cover z{p.known[1]?back:fwd,p,p.known[0]};
            assert(z.solve(slots,(bit(N)-1)^slots)==1);
            cout<<p.name<<" "<<pop(slots)<<endl;
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            double begin=double(clock())/CLOCKS_PER_SEC;
            Cover z{r?back:fwd,p,f};
            int code=z.solve(0,0);
            if(!code) assert(z.splits+1==z.empty+z.big+z.packfail);
            cout<<p.name<<" "<<f<<" "<<r<<" "<<code<<" "<<z.splits<<" "<<z.empty<<" "
                <<z.big<<" "<<z.packfail<<" "<<z.peak<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
        }
    }
}
