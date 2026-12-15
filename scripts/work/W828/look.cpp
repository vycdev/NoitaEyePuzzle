// Second-word projection for three incoming shifts. A enumerates unlabeled
// partitions by restricted growth. B peels subsets anchored by highest bit.
#define main grid_entry
#include "wide.cpp"
#undef main

struct Word {Bits mask;int t,h;};
struct Set { int panel[3]; };
struct Projection {
    vector<Set> divisions;
    Word row[9][82]{};
    vector<pair<int,Bits>> later[9][82];
    Bits possible[512]={};
    Search follow;
    uint64_t pairs=0,passed=0;
    double deadline;
    void tick(){
        if(follow.choices>=LIMIT) throw Cap{};
        ++follow.choices;
    }
    void grow(int i,Set part,int k){
        if(i==9){divisions.push_back(part);return;}
        for(int z=0;z<min(3,k+1);z++) {
            part.panel[z]|=1<<i;
            grow(i+1,part,max(k,z+1));
            part.panel[z]^=1<<i;
        }
    }
    void peel(int live,Set part,int k){
        if(!live){divisions.push_back(part);return;}
        int first=31-__builtin_clz(live);
        for(int s=live;s;s=(s-1)&live) {
            if(!(s>>first&1))continue;
            part.panel[k]=s;
            peel(live^s,part,k+1);
            if(k==2) break;
        }
    }
    bool edge(int i,int p0,int b,Word &out){
        int n=tr->len[i],t=p0,h=0;
        Bits mask=0;
        if(!replay) {
            for(;t<n && tr->y[i][t]!=b;t++) {
                int x=(tr->y[i][t]+82-b)%82;
                mask|=bits[x];h+=x;
            }
        } else {
            t=n;
            for(int j=n-1;j>=p0;j--) if(tr->y[i][j]==b)t=j;
            h=(82-b)*(t-p0);
            for(int j=t-1;j>=p0;j--){
                int v=tr->y[i][j];
                h+=v;mask|=bits[(81+v-b)%82];
            }
        }
        if(t==p0 || t-p0>32) return false;
        out={mask,min(t+1,n),h%82};
        return true;
    }
    void init(){
        if(replay)peel(511,{},0);else grow(0,{},0);
        assert(divisions.size()==3281);
        for(int i=0;i<9;i++)for(int b=0;b<82;b++){
            Word &q=row[i][b];
            if(!edge(i,0,b,q))continue;
            for(int d=0;d<82 && q.t<tr->len[i];d++){
                Word m;
                if(edge(i,q.t,d,m) && weight(q.mask|m.mask)<=36)
                    later[i][b].push_back({d,m.mask});
            }
            if(q.t==tr->len[i] || !later[i][b].empty()) possible[1<<i]|=bits[b];
        }
        for(int i=1;i<512;i++)if(i&(i-1))possible[i]=possible[i&-i]&possible[i^(i&-i)];
    }
    bool viable(const Pos &code,Bits u) {
        if(++pairs%4096==0 && elapsed()>=deadline)throw Cap{};
        Bits domain[9];
        int order[9],count=0;
        Pos at={},h={};
        for(int i:priority[replay]){
            const Word &first=row[i][code[i]];
            h[i]=first.h;at[i]=first.t;
            if(at[i]==tr->len[i])continue;
            Bits legal=0;
            for(auto &option:later[i][code[i]])
                if(weight(u|option.second)<=36) legal|=bits[option.first];
            if(!legal)return false;
            domain[i]=legal;
            order[count++]=i;
        }
        if(!count)return true;
        if(!replay){
            sort(order,order+count,[&](int i,int j){return weight(domain[i])<weight(domain[j]);});
            for(int a=0;a<82;a++){
                Bits good=all;
                for(int j=0;j<count && good;j++){
                    int i=order[j],k=a*h[i]%82;
                    good&=(domain[i]>>k)|(domain[i]<<(82-k));
                }
                if(good){
                    tick();passed++;
                    return follow.visit(at,h,1,u,-1);
                }
            }
        } else {
            // Start with an endpoint on one panel; keep all multipliers
            // consistent with the relative shifts, including nonunits.
            int leader=order[0];
            for(int j=1;j<count;j++) if(weight(domain[order[j]])<weight(domain[leader]))leader=order[j];
            for(Bits options=domain[leader];options;options&=options-1) {
                int b=low(options);
                for(int a=0;a<82;a++) {
                    int d=(b+82*82-a*h[leader])%82;
                    int j=0;
                    while(j<count){
                        int i=order[j];
                        if(!(domain[i]&bits[(d+a*h[i])%82]))break;
                        ++j;
                    }
                    if(j==count){
                        tick();passed++;
                        return follow.visit(at,h,1,u,-1);
                    }
                }
            }
        }
        return false;
    }
    bool choose(const Set &part,int k,Bits taken,Bits u,Pos &codes) {
        int members=part.panel[k];
        bool last=k==2 || !part.panel[k+1];
        for(Bits z=possible[members]&~taken;z;z&=z-1) {
            int b=low(z);
            Bits next=u;
            for(int s=members;s;s&=s-1){
                int i=__builtin_ctz(s);
                codes[i]=b;next|=row[i][b].mask;
            }
            if(weight(next)>36)continue;
            if(last){
                if(viable(codes,next))return true;
            }else{
                tick();
                if(choose(part,k+1,taken|bits[b],next,codes))return true;
            }
        }
        return false;
    }
    int solve(){
        init();
        Pos codes={};
        try{
            for(auto part:divisions) {
                if(elapsed()>=deadline)throw Cap{};
                int k=1+int(part.panel[1]!=0)+int(part.panel[2]!=0);
                stable_sort(part.panel,part.panel+k,[&](int i,int j){return weight(possible[i])<weight(possible[j]);});
                if(!possible[part.panel[0]])continue;
                tick();
                if(choose(part,0,0,0,codes))return 1;
            }
        }catch(Cap&){return -1;}
        return 0;
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    replay=stoi(argv[1]);clockLaw=0;
    setup();
    Mask identity;
    identity.fill(id);mask=&identity;
    int count;cin>>count;
    while(count--){
        Trace t{};
        for(int i=0;i<9;i++) {
            cin>>t.len[i];assert(t.len[i]>0 && t.len[i]<=140);
            for(int j=0;j<t.len[i];j++){int v;cin>>v;assert(0<=v&&v<82);t.y[i][j]=v;}
        }
        tr=&t;
        Projection z{};
        z.deadline=stod(argv[2]);
        int ok=z.solve();
        cout<<ok<<" "<<z.follow.choices<<" "<<z.pairs<<" "<<z.passed<<" "<<z.follow.nodes<<" "<<elapsed()<<endl;
    }
}
