#define W791_FREE_LIBRARY
#include "free.cpp"
// Pair safety plus distinct nontrivial omissions. Capacity of full replay is
// bounded by the maximum number of unmarked names plus inactive aliases.
struct Matching {
    const Model &m;
    Mask menu;
    int copies;
    int checks=0; Mask last_forced=0;
    Matching(const Model &m,int step,int offset):m(m),menu(1),copies(step==1?25:15){
        for(int i=0;i<(step==1?9:15);i++){
            int k=(step*i+offset)%N;
            if(k==0 || k==5) copies++;
            else menu|=bit(k);
        }
    }
    // Ordinary matching with labelled copies of the full move.
    static bool add(int r,Mask &seen,const Domains &rows,int *owner){
        for(Mask free=rows[r];free;free&=free-1){
            if(seen&free&-free)continue;
            int k=low(free);seen|=bit(k);
            if(owner[k]<0 || add(owner[k],seen,rows,owner)){
                owner[k]=r;return true;
            }
        }
        return false;
    }
    bool copies_test(Mask bank,const Domains &allow){
        Domains rows;
        int taken[128];fill_n(taken,128,-1);
        for(Mask v=bank;v;v&=v-1){
            int r=low(v);
            rows[r]=(allow[r]&~Mask(1))|((allow[r]&1)?((bit(copies)-1)<<N):0);
            Mask seen=0;
            if(!add(r,seen,rows,taken)) return false;
        }
        return true;
    }
    // Independent alternating forests, matching the mandatory rows
    // first. Any augmenting path retains all already matched readers.
    bool forest(Mask bank,const Domains &allow){
        Mask mandatory=0;
        for(Mask v=bank;v;v&=v-1) if(!(allow[low(v)]&1))mandatory|=bit(low(v));
        int owner[N],use[N]; fill_n(owner,N,-1);fill_n(use,N,-1);
        int matched=0;
        for(Mask group:{mandatory,bank^mandatory}){
            for(Mask v=group;v;v&=v-1){
                if(group!=mandatory && pop(bank)-matched<=copies) return true;
                int root=low(v),end=-1,parent[N];
                Mask frontier=bit(root),seen=1;
                while(frontier && end<0){
                    int r=low(frontier);frontier&=frontier-1;
                    for(Mask x=allow[r]&~seen;x;x&=x-1){
                        int k=low(x);seen|=bit(k);parent[k]=r;
                        if(owner[k]<0){end=k;break;}
                        frontier|=bit(owner[k]);
                    }
                }
                if(end<0){
                    if(group==mandatory) return false;
                    continue;
                }
                matched++;
                while(end>=0){
                    int r=parent[end];
                    owner[end]=r;
                    swap(use[r],end);
                }
            }
        }
        return pop(bank)-matched<=copies;
    }
    Mask try_bank(Mask bank,int newslot,bool matching){
        Domains allow;
        for(Mask v=bank;v;v&=v-1){
            int r=low(v);
            Mask a=menu;
            for(Mask x=bank;x;x&=x-1) a&=~m.reject[r][low(x)];
            Mask b=0;
            for(Mask x=menu;x;x&=x-1){
                int k=low(x);
                const auto &u=m.gather[k];
                bool ok=true;
                for(Mask j=bank;j;j&=j-1) if(u[low(j)]==r){ok=false;break;}
                if(ok)b|=bit(k);
            }
            assert(a==b);
            if(!a) return 0;
            allow[r]=a;
        }
        if(matching){
            checks++;
            bool yes=copies_test(bank,allow);
            assert(yes==forest(bank,allow));
            if(!yes) return 0;
        }
        return newslot<0?1:allow[newslot];
    }
    // Return 0 if support stabilizes, otherwise a reason code:
    // 1 size, 2 unsafe forced set, 3 no matching, 4 no possible reader.
    int propagate(const Packet &p,int f,int &iterations,int &maximum,bool matching){
        Mask forced=0;
        for(;;){
            iterations++;
            int n=pop(forced);
            maximum=max(maximum,n);
            if(n>30) return 1;
            if(!try_bank(forced,-1,false))return 2;
            if(matching && !try_bank(forced,-1,true))return 3;
            Mask possible=0;
            Domains allow{};
            for(int r=0;r<N;r++){
                Mask bank=forced|bit(r);
                if(pop(bank)>30) continue;
                allow[r]=try_bank(bank,r,matching);
                if(allow[r]) possible|=bit(r);
            }
            Mask prior=forced;
            for(int h=0;h<9;h++){
                CardSets d{};
                for(int r=0;r<N;r++) d[r]=bit(p.d[r]);
                vector<Mask> history;
                for(int t=0;t+f<(int)p.w[h].size();t++){
                    int g=p.w[h][t+f];
                    Mask sites=bit(p.where[g]);
                    for(Mask opts:history){
                        Mask next=0;
                        for(Mask v=sites;v;v&=v-1){
                            int x=low(v);
                            Mask change=m.first.incident[x];
                            if(opts&~change)next|=bit(m.first.pos[0][x]);
                            for(Mask a=change&opts;a;a&=a-1)next|=bit(m.first.pos[low(a)][x]);
                        }
                        sites=next;
                    }
                    Mask check=0;
                    for(int i=0;i<N;i++) if(d[i]&bit(g)) check|=bit(i);
                    assert(check==sites);
                    sites&=possible;
                    if(p.known[0])assert(sites&bit(p.truth[h][t]));
                    if(!sites)return 4;
                    if(pop(sites)==1 && !(sites&forced)){
                        forced|=sites;
                        maximum=max(maximum,pop(forced));
                        if(pop(forced)>30)return 1;
                        if(!try_bank(forced,-1,false))return 2;
                        if(matching && !try_bank(forced,-1,true))return 3;
                    }
                    Mask opts=0;
                    for(Mask x=sites;x;x&=x-1)opts|=allow[low(x)];
                    history.push_back(opts);
                    CardSets next{};
                    for(Mask k=opts;k;k&=k-1){
                        auto &u=m.gather[low(k)];
                        for(int i=0;i<N;i++)next[i]|=d[u[i]];
                    }
                    d=next;
                }
            }
            if(forced==prior) {last_forced=forced;return 0;}
        }
    }
};
#ifndef W791_MATCH_LIBRARY
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            Matching z(p.known[1]?back:fwd,p.known[2],p.known[3]);
            Mask bank=0,used=0;
            for(auto &row:p.truth)for(int r:row)bank|=bit(r);
            for(int i=0;i<N;i++){
                int k;cin>>k;
                assert(z.menu&bit(k));
                if(k){assert(!(used&bit(k)));used|=bit(k);}
            }
            int passes=0,maximum=0;
            assert(z.try_bank(bank,-1,true));
            assert(!z.propagate(p,p.known[0],passes,maximum,true));
            cout<<"check "<<p.name<<" "<<z.checks<<endl;
            continue;
        }
        for(int f:{1,3}) for(int rev:{0,1}) for(int step:{1,2})for(int b=0;b<N;b++){
            Matching z(rev?back:fwd,step,b);
            int passes=0,maximum=0;
            int code=z.propagate(p,f,passes,maximum,true);
            cout<<p.name<<" "<<f<<" "<<rev<<" "<<step<<" "<<b<<" "<<code<<" "<<passes<<" "
                <<maximum<<" "<<z.checks<<"\n";
            assert(double(clock())/CLOCKS_PER_SEC<1500);
        }
        cout<<"cpu "<<p.name<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
#endif
