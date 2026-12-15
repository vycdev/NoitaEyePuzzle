#define W791_FREE_LIBRARY
#include "free.cpp"
// A missing exchange that changes neither observed prefix nor the offending
// move cannot remove a conflict. Branch only on possible first changes.
struct Conflict {
    int a=-1,b=-1;
    // Need to preserve each panel up to and including this many events.
    int n[9]{};
};
struct Sparse {
    const Model &m;
    const Packet &p;
    int f,limit,cap;
    int splits=0,dead=0,depth[6]{};
    bool audit;
    vector<Event> events;
    Sparse(const Model &m,const Packet &p,int f,int lim,int cap,bool check):
        m(m),p(p),f(f),limit(lim),cap(cap),audit(check){
        for(int h=0;h<(int)p.w.size();h++)
            for(int t=f;t<(int)p.w[h].size();t++) events.push_back({t-f,h,p.w[h][t]});
        stable_sort(events.begin(),events.end(),[](Event a,Event b){return a.t<b.t;});
    }
    Conflict find_failure(const Deck &move) const {
        Deck first_panel,first_len,from;
        Mask used=0,banned=0;
        Conflict c;
        int hist[9][150];
        for(auto [t,h,g]:events){
            int x=p.where[g];
            for(int j=0;j<t;j++) x=m.first.pos[hist[h][j]][x];
            hist[h][t]=move[x];
            if(used&bit(x)) continue;
            used|=bit(x);
            first_panel[x]=h; first_len[x]=t+1;
            int y=m.first.pos[move[x]][x];
            if((banned&bit(x)) || (used&bit(y))){
                c.a=banned&bit(x)?from[x]:x;
                c.b=banned&bit(x)?x:y;
                for(int r:{c.a,c.b}){
                    int j=first_panel[r];
                    c.n[j]=max(c.n[j],int(first_len[r]));
                }
                return c;
            }
            if(pop(used)>limit){
                c.a=-2;
                for(Mask v=used;v;v&=v-1){
                    int r=low(v),j=first_panel[r];
                    c.n[j]=max(c.n[j],int(first_len[r]));
                }
                return c;
            }
            from[y]=x; banned|=bit(y);
        }
        return c;
    }
    Domains causes(const Conflict &c,const Deck &move,const Domains &allowed) const {
        Domains clause{};
        for(int h=0;h<(int)p.w.size();h++){
            array<int,150> readers;
            for(int t=0;t<c.n[h];t++){
                int x=p.where[p.w[h][t+f]];
                for(int j=0;j<t;j++){
                    int r=readers[j];
                    if(!move[r]) clause[r]|=m.first.incident[x];
                    x=m.first.pos[move[r]][x];
                }
                readers[t]=x;
            }
        }
        if(c.a>=0 && !move[c.a]) clause[c.a]|=m.first.incident[c.a];
        for(int r=0;r<m.n;r++) clause[r]&=allowed[r];
        return clause;
    }
    void check(const Conflict &c,const Deck &move,const Domains &allowed,const Domains &clause,bool final) const {
        // With the proposed disjunction forbidden, a physical default prefix
        // is forced: all still allowed omissions leave *every later queried*
        // card in the same position after each exchange sequence.
        Mask used=0;
        for(int h=0;h<(int)p.w.size();h++){
            Deck deck=p.d;
            int n=c.a==-1?int(p.w[h].size())-f:c.n[h];
            for(int t=0;t<n;t++){
                int r=find(deck.begin(),deck.begin()+m.n,p.w[h][f+t])-deck.begin();
                assert(r<m.n);
                used|=bit(r);
                Deck next;
                for(int j=0;j<m.n;j++) next[j]=deck[m.gather[move[r]][j]];
                if(!final && !move[r]){
                    // Only the two transported endpoints differ.
                    Mask future=0;
                    for(int i=t+1;i<n;i++) future|=bit(p.w[h][f+i]);
                    for(Mask choices=allowed[r]&~clause[r];choices;choices&=choices-1){
                        int k=low(choices);
                        assert(!(future & (bit(next[m.first.x[k]])|bit(next[m.first.y[k]]))));
                    }
                }
                deck=next;
            }
        }
        if(c.a==-2) assert(pop(used)>limit);
        else if(c.a==-1){
            assert(pop(used)<=limit);
            for(Mask s=used;s;s&=s-1) for(Mask v=used;v;v&=v-1)
                assert(m.gather[move[low(s)]][low(v)]!=low(s));
        }else{
            int r=c.a;
            assert((used&bit(r)) && (used&bit(c.b)) && m.gather[move[r]][c.b]==r);
            if(!final && !move[r]) for(Mask s=allowed[r]&~clause[r];s;s&=s-1)
                assert(m.gather[low(s)][c.b]==r);
        }
    }
    int visit(Deck move,Domains allowed,int left){
        depth[left]++;
        Conflict c=find_failure(move);
        if(c.a==-1){
            check(c,move,allowed,{},true);
            // Also reconstruct by literal log replay.
            Domains key;
            Mask bank=0;
            for(int r=0;r<m.n;r++) key[r]=bit(move[r]);
            for(auto &row:p.w){
                Deck deck=p.d;
                for(int t=f;t<(int)row.size();t++){
                    int r=find(deck.begin(),deck.begin()+m.n,row[t])-deck.begin();
                    assert(r<m.n);
                    bank|=bit(r);
                    Deck old=deck;
                    for(int j=0;j<m.n;j++) deck[j]=old[m.gather[move[r]][j]];
                }
            }
            Solve(m,p,f,limit,false,cap).verify(key,bank);
            return 1;
        }
        Domains clause=left?causes(c,move,allowed):Domains{};
        if(audit) check(c,move,allowed,clause,!left);
        dead++; // Default and the rest of the domain outside the clause.
        for(int r=0;r<m.n;r++) for(Mask v=clause[r];v;v&=v-1){
            if(splits==cap) return 2;
            splits++;
            int k=low(v);
            assert(!move[r] && (allowed[r]&bit(k)) && k);
            move[r]=k;
            allowed[r]^=bit(k);
            int ret=visit(move,allowed,left-1);
            if(ret) return ret;
            move[r]=0;
        }
        return 0;
    }
    int run(int active,Deck given={}){
        Domains possible;possible.fill(m.all&~Mask(1));
        return visit(given,possible,active);
    }
};
template<class Solver> void small(){
    int tested=0,hit=0;
    for(int j=0;j<4;j++) for(int k=0;k<3;k++) for(int l=0;l<2;l++) for(int rev:{0,1}){
        vector<pair<int,int>> tape;
        for(int i=N-1;i>=4;i--) tape.emplace_back(i,i);
        tape.insert(tape.end(),{{3,j},{2,k},{1,l}});
        Packet p;
        for(int i=0;i<N;i++) p.d[i]=i;
        for(auto [i,j]:tape) swap(p.d[i],p.d[j]);
        for(int i=0;i<N;i++) p.where[p.d[i]]=i;
        if(rev) reverse(tape.begin(),tape.end());
        Model m(4,tape);
        set<int> yes[3];
        for(int z=0;z<256;z++){
            int activity=0;
            for(int r=0;r<4;r++) activity+=((z>>(r*2))&3)!=0;
            if(activity>2) continue;
            for(int word=0;word<256;word++){
                Mask used=0,banned=0;
                int out=0;
                Deck d;
                for(int t=0;t<4;t++){
                    if(t==0 || t==3) d=p.d;
                    int r=(word>>(2*t))&3,g=d[r];
                    out|=g<<(2*t);used|=bit(r);
                    for(auto [i,j]:tape) if(i!=((z>>(2*r))&3)) swap(d[i],d[j]);
                    banned|=bit(find(d.begin(),d.end(),g)-d.begin());
                }
                if(pop(used)<=3 && !(used&banned)) for(int i=activity;i<=2;i++) yes[i].insert(out);
            }
        }
        for(int y=0;y<256;y++) for(int a=0;a<3;a++){
            p.w={{y&3,(y>>2)&3,(y>>4)&3},{(y>>6)&3}};
            Solver z(m,p,0,3,200000,true);
            int result=z.run(a);
            assert(result==int(yes[a].count(y)));
            tested++;hit+=result;
        }
    }
    cout<<"tiny "<<tested<<" "<<hit<<endl;
}
#ifndef W791_SPARSE_LIBRARY
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    small<Sparse>();
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            Deck known{};
            for(int r=0;r<N;r++){int k;cin>>k;known[r]=k;}
            Sparse z(p.known[1]?back:fwd,p,p.known[0],37,200000,true);
            int code=z.run(2,known);
            cout<<p.name<<" "<<code<<" "<<z.splits<<endl;
            assert(code==1);
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            double begin=double(clock())/CLOCKS_PER_SEC;
            Sparse z(r?back:fwd,p,f,37,200000,true);
            int code=z.run(5);
            if(!code) assert(z.dead==z.splits+1);
            cout<<p.name<<" "<<f<<" "<<r<<" "<<code<<" "<<z.splits<<" "<<z.dead;
            for(auto n:z.depth) cout<<" "<<n;
            cout<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
            assert(double(clock())/CLOCKS_PER_SEC<1500);
        }
    }
}
#endif
