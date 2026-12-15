#define W791_LOCAL_LIBRARY
#include "local.cpp"
// Arc consistency between a single card's trajectory and the allowed actions
// on every clock. No assumption that independent card paths jointly suffice.
struct Opt {int r,k;};
const Mask ALL=bit(N)-1;
inline Mask exchangeEnds(Mask z,int x,int y){
    if(((z>>x)^(z>>y))&1) return z^(bit(x)|bit(y));
    return z;
}
Mask permute(Mask z,const Deck &u){
    Mask out=0;
    for(;z;z&=z-1) out|=bit(u[low(z)]);
    return out;
}
struct Track {
    const Local &m;
    const Packet &p;
    int f,len;
    int splits=0,empty=0,large=0,packed=0,rounds=0;
    long long changes=0,checks=0;
    bool reduce(int h,int g,vector<vector<Opt>>& choices){
        auto &P=m.model;
        auto &row=p.w[h];
        Mask forward[61]{bit(p.where[g])};
        for(int t=0;t<len;t++){
            bool print=row[f+t]==g;
            Mask y=permute(forward[t],P.pos[0]);
            for(auto [r,k]:choices[t]){
                Mask b=bit(P.pos[0][r]);
                Mask possible=exchangeEnds(y&(print?b:~b),P.x[k],P.y[k]);
                forward[t+1]|=possible;
                // Check the forward image using explicit omission positions.
                Mask prior=forward[t]&(print?bit(r):~bit(r));
                assert(permute(prior,P.pos[k])==possible);
            }
            if(p.known[0]){
                int r=p.truth[h][t];
                assert(bool(forward[t]&bit(r)) || !print);
            }
            if(!forward[t+1]) return false;
        }
        Mask suffix=ALL;
        for(int t=len-1;t>=0;t--){
            Mask back=0,physical=0;
            bool print=row[f+t]==g;
            int n=0;
            auto &opts=choices[t];
            for(auto [r,k]:opts){
                Mask dest=bit(P.pos[0][r]);
                Mask v=exchangeEnds(suffix,P.x[k],P.y[k])&(print?dest:~dest);
                Mask exact=permute(suffix,m.u[k])&(print?bit(r):~bit(r));
                // Interchange suffix coordinates back, then invert the full
                // gather. The independent computation uses the omitted row.
                bool keep=(v&permute(forward[t],P.pos[0]))!=0;
                assert(keep==bool(exact&forward[t]));
                checks++;
                if(keep){
                    opts[n++]={r,k};
                    back|=v;
                    physical|=exact;
                }
            }
            changes+=opts.size()-n;
            opts.resize(n);
            if(!n) return false;
            suffix=permute(back,P.u);
            assert(suffix==physical);
        }
        return true;
    }
    bool panel(int h,Mask out,vector<Mask> &sets,Mask &in){
        vector<vector<Opt>> opts(len);
        auto &row=p.w[h];
        Both z{};
        for(int j=0;j<N;j++){z.pos[p.d[j]]=bit(j);z.d[j]=bit(p.d[j]);}
        Mask cards=0;
        for(int t=0;t<len;t++){
            int g=row[f+t];
            Mask sites=m.viaPositions(z.pos,g,0,out);
            assert(sites==m.viaDeck(z.d,g,0,out));
            if(!sites) return false;
            cards|=bit(g);
            for(Mask v=sites;v;v&=v-1){
                int r=low(v);
                for(Mask u=m.allowed[r];u;u&=u-1) opts[t].push_back({r,low(u)});
            }
        }
        long long old;
        do{
            old=changes;
            rounds++;
            for(Mask v=cards;v;v&=v-1) if(!reduce(h,low(v),opts)) return false;
        }while(old!=changes);
        for(int t=0;t<len;t++){
            Mask sites=0;
            for(auto a:opts[t]) sites|=bit(a.r);
            if(p.known[0]) assert(sites&bit(p.truth[h][t]));
            if(pop(sites)==1) in|=sites;
            else sets.push_back(sites);
        }
        return true;
    }
    int visit(Mask in,Mask out){
        assert(!(in&out));
        if(pop(in)>37){large++;return 0;}
        if(pop(in)==37) out=ALL^in;
        Mask start=in;
        vector<Mask> required;
        for(int h=0;h<9;h++){
            if(!panel(h,out,required,in)){empty++;return 0;}
            if(pop(in)>37){large++;return 0;}
            if(pack(in,required)>37){packed++;return 0;}
        }
        if(pop(in)==37 && start!=in) return visit(in,out);
        stable_sort(required.begin(),required.end(),[](Mask x,Mask y){return pop(x)<pop(y);});
        if(pack(in,required)>37){packed++;return 0;}
        for(Mask v:required) if(!(v&in)){
            if(splits==200000 || double(clock())/CLOCKS_PER_SEC>=1400) return 2;
            Mask x=v&-v;
            assert(!(x&(out|in)) && pop(x)==1);
            splits++;
            int a=visit(in|x,out);
            if(a) return a;
            return visit(in,out|x);
        }
        return 1;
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
            Track z{p.known[1]?back:fwd,p,p.known[0],60};
            assert(z.visit(slots,ALL^slots)==1);
            cout<<p.name<<" "<<z.changes<<" "<<z.checks<<endl;
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            Track z{r?back:fwd,p,f,40};
            for(int len:{40,60}){
                z.len=len;
                int prior=z.splits,leaves=z.empty+z.large+z.packed;
                double begin=double(clock())/CLOCKS_PER_SEC;
                int code=z.visit(0,0);
                if(!code) assert(z.splits+1-prior==z.empty+z.large+z.packed-leaves);
                cout<<p.name<<" "<<f<<" "<<r<<" "<<len<<" "<<code<<" "<<z.splits<<" "<<z.empty<<" "
                    <<z.large<<" "<<z.packed<<" "<<z.rounds<<" "<<z.changes<<" "<<z.checks<<" "
                    <<double(clock())/CLOCKS_PER_SEC-begin<<endl;
                if(code!=1) break;
            }
        }
    }
}
