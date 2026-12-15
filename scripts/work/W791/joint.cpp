#define W791_SPARSE_LIBRARY
#include "sparse.cpp"
struct Reason {
    Conflict c;
    int size;
    Domains clause;
};
struct Joint:Sparse {
    using Sparse::Sparse;
    long long cuts=0,disjoint=0,screened=0;
    // Inspect all unsafe ordered pairs among these early default readings.
    vector<Conflict> conflicts(const Deck &move,Conflict primary){
        vector<Conflict> out{primary};
        Deck h0{},t0{};
        Mask used=0;
        int hist[9][150];
        for(auto [t,h,g]:events){
            if(t>=12) break;
            int x=p.where[g];
            for(int j=0;j<t;j++) x=m.first.pos[hist[h][j]][x];
            hist[h][t]=move[x];
            if(!(used&bit(x))){
                used|=bit(x);
                h0[x]=h;t0[x]=t+1;
            }
        }
        for(Mask v=used;v;v&=v-1){
            int x=low(v),y=m.first.pos[move[x]][x];
            if(!(used&bit(y)) || x==primary.a) continue;
            Conflict c;
            c.a=x;c.b=y;
            for(int r:{x,y}) c.n[h0[r]]=max(c.n[h0[r]],int(t0[r]));
            out.push_back(c);
        }
        return out;
    }
    // When just one action remains, what omissions could alter each default
    // print? One bit per action in the initial necessary disjunction.
    // Unknowns never interact with another new omission at this depth.
    Domains last(const Deck &move,Domains initial,const vector<Conflict>& cs){
        Deck sites[9]{};
        Mask delta[9][12]{};
        Mask action[N]{},redirect[N]{};
        Mask active=0,remain=0;
        vector<pair<int,int>> choices;
        for(int r=0;r<m.n;r++){
            if(move[r]) active|=bit(move[r]);
            for(Mask v=initial[r];v;v&=v-1){
                if(choices.size()>=128) return initial;
                Mask label=bit(choices.size());
                remain|=label;
                action[r]|=label;
                int k=low(v);
                choices.emplace_back(r,k);
                // Old positions of the two cards whose destinations change.
                redirect[m.first.u[m.first.x[k]]]|=label;
                redirect[m.first.u[m.first.y[k]]]|=label;
            }
        }
        if(!remain) return initial;
        for(auto [t,h,g]:events){
            if(t>=12) break;
            int x=p.where[g];
            for(int j=0;j<t;j++){
                int r=sites[h][j];
                Mask direct=action[r]&redirect[x];
                Mask indirect=delta[h][j];
                if(!(active&m.first.incident[x])) indirect&=redirect[x];
                delta[h][t]|=direct|indirect;
                x=m.first.pos[move[r]][x];
            }
            sites[h][t]=x;
        }
        for(auto c:cs){
            if(c.a<0 || *max_element(c.n,c.n+9)>12) continue;
            Mask may=action[c.a]&redirect[c.a];
            // Use the two observed slots at ends of the prefixes, including
            // any earlier occurrence when both are in the same panel.
            for(int r:{c.a,c.b}){
                Mask could=remain;
                bool found=false;
                for(int h=0;h<(int)p.w.size();h++)
                    for(int t=0;t<c.n[h];t++) if(sites[h][t]==r){
                        could&=delta[h][t];
                        found=true;
                    }
                assert(found);
                may|=could;
            }
            // Independent physical check of the promised contradiction at
            // the specified pair, not a second search for assignments.
            for(Mask v=remain&~may;v;v&=v-1){
                auto [r,k]=choices[low(v)];
                Deck single=move;
                single[r]=k;
                check(c,single,{}, {},true);
                screened++;
            }
            remain&=may;
            if(!remain) break;
        }
        Domains filtered{};
        for(Mask v=remain;v;v&=v-1){
            auto [r,k]=choices[low(v)];
            filtered[r]|=bit(k);
        }
        return filtered;
    }
    int solve_joint(Deck move,Domains allowed,int left){
        depth[left]++;
        Conflict c=find_failure(move);
        if(c.a==-1) return Sparse::visit(move,allowed,0);
        dead++;
        if(!left){check(c,move,allowed,{},true);return 0;}
        auto list=conflicts(move,c);
        vector<Reason> reasons;
        for(auto q:list){
            Domains clause=causes(q,move,allowed);
            int size=0;
            for(int r=0;r<m.n;r++) size+=pop(clause[r]);
            reasons.push_back({q,size,clause});
        }
        sort(reasons.begin(),reasons.end(),[](auto &a,auto &b){return a.size<b.size;});
        Domains clause=reasons[0].clause;
        check(reasons[0].c,move,allowed,clause,false);
        if(!reasons[0].size) {cuts++;return 0;}
        if(left==1) clause=last(move,clause,list);
        else {
            // Different actions may share a reader; ignoring this additional
            // incompatibility only weakens the lower bound.
            Domains used{};
            int packed=0;
            for(auto &q:reasons){
                bool ok=true;
                for(int r=0;r<m.n;r++) if(used[r]&q.clause[r]) {ok=false;break;}
                if(!ok) continue;
                if(packed) check(q.c,move,allowed,q.clause,false);
                for(int r=0;r<m.n;r++) used[r]|=q.clause[r];
                if(++packed>left){disjoint++;return 0;}
            }
        }
        for(int r=0;r<m.n;r++) for(Mask v=clause[r];v;v&=v-1){
            if(splits==cap) return 2;
            splits++;
            int k=low(v);
            assert(!move[r] && (allowed[r]&bit(k)) && k);
            move[r]=k;
            allowed[r]^=bit(k);
            int ret=solve_joint(move,allowed,left-1);
            if(ret) return ret;
            move[r]=0;
        }
        return 0;
    }
    int run(int active,Deck given={}){
        Domains possible;possible.fill(m.all&~Mask(1));
        return solve_joint(given,possible,active);
    }
};
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    small<Joint>();
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            Deck known{};
            for(int r=0;r<N;r++){int k;cin>>k;known[r]=k;}
            Joint z(p.known[1]?back:fwd,p,p.known[0],37,200000,true);
            int code=z.run(2,known);
            cout<<p.name<<" "<<code<<" "<<z.splits<<endl;
            assert(code==1);
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}) for(int active:{5,4,3}){
            double begin=double(clock())/CLOCKS_PER_SEC;
            Joint z(r?back:fwd,p,f,37,200000,true);
            int code=z.run(active);
            if(!code) assert(z.dead==z.splits+1);
            cout<<p.name<<" "<<f<<" "<<r<<" "<<active<<" "<<code<<" "<<z.splits<<" "<<z.dead
                <<" "<<z.cuts<<" "<<z.disjoint<<" "<<z.screened
                <<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
            assert(double(clock())/CLOCKS_PER_SEC<1500);
            if(!code) break;
        }
    }
}
