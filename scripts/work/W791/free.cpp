// Any single permanent omission per reader. No letter or language assignment.
#define W791_LIBRARY
#include "support.cpp"
using Domains=array<Mask,N>;
struct Model {
    int n;
    vector<pair<int,int>> log;
    Step first;
    Deck gather[N];
    Mask reject[N][N]{};
    Mask independent[N][N]{};
    Mask all=1;
    Model(int n,vector<pair<int,int>> log):n(n),log(log),first(log) {
        for(auto [i,j]:log) if(i!=j) all|=bit(i);
        for(int k=0;k<n;k++){
            gather[k]=first.u;
            swap(gather[k][first.x[k]],gather[k][first.y[k]]);
            for(int r=0;r<n;r++){
                reject[r][first.pos[k][r]]|=bit(k);
                independent[gather[k][r]][r]|=bit(k);
            }
        }
        for(int r=0;r<n;r++) for(int j=0;j<n;j++)
            assert(reject[r][j]==independent[r][j]);
    }
};
struct Event {int t,p,g;};
struct Solve {
    const Model &m;
    const Packet &p;
    int f,limit;
    vector<Event> order;
    int src[9][150]{};
    int split=0,dead=0,deepest=0,failed=-1;
    bool alternate;
    int cap;
    Solve(const Model& m,const Packet& p,int f,int lim,bool alt,int cap):
        m(m),p(p),f(f),limit(lim),alternate(alt),cap(cap){
        map<vector<int>,int> seen;
        for(int h=0;h<(int)p.w.size();h++){
            vector<int> path;
            for(int t=f;t<(int)p.w[h].size();t++){
                path.push_back(p.w[h][t]);
                auto entry=seen.emplace(path,h);
                src[h][t-f]=alt?h:entry.first->second;
                if(alt || entry.second) order.push_back({t-f,h,p.w[h][t]});
            }
        }
        stable_sort(order.begin(),order.end(),[](Event a,Event b){return a.t<b.t;});
    }
    void verify(const Domains &d,Mask bank){
        assert(pop(bank)<=limit);
        for(auto &row:p.w){
            Deck deck=p.d;
            for(int t=f;t<(int)row.size();t++){
                auto it=find(deck.begin(),deck.begin()+m.n,row[t]);
                assert(it!=deck.begin()+m.n);
                int r=it-deck.begin();
                assert((bank&bit(r)) && d[r]);
                int k=low(d[r]);
                for(auto [i,j]:m.log) if(i!=k) swap(deck[i],deck[j]);
                for(Mask u=bank;u;u&=u-1) assert(deck[low(u)]!=row[t]);
            }
        }
    }
    // Return 0=no, 1=physical witness, 2=cap. Each binary partition
    // separates exactly one candidate from every other candidate.
    int search(Domains dom){
        Mask bank=0;
        int hist[9][150];
        auto fork=[&](int r,int k)->int{
            if(split==cap) return 2;
            split++;
            Mask b=bit(k),a=dom[r]^b;
            assert(a && (b&dom[r]));
            dom[r]=a;
            int first=search(dom);
            if(first) return first;
            dom[r]=b;
            return search(dom);
        };
        for(auto [t,h,g]:order){
            int x=p.where[g];
            for(int j=0;j<t;j++){
                int r=hist[src[h][j]][j];
                Mask u=dom[r];
                if(!alternate){
                    Mask different=u&m.first.incident[x];
                    if(different && (u&(u-1))) return fork(r,low(different));
                    x=m.first.pos[low(u)][x];
                }else{
                    // Independent search for the destination via gather rows.
                    int k=low(u);
                    int dst=find(m.gather[k].begin(),m.gather[k].begin()+m.n,x)-m.gather[k].begin();
                    assert(dst<m.n);
                    for(Mask v=u&(u-1);v;v&=v-1){
                        int q=low(v);
                        if(m.gather[q][dst]!=x) return fork(r,q);
                    }
                    x=dst;
                }
            }
            hist[h][t]=x;
            if(bank&bit(x)) continue;
            bank|=bit(x);
            bool ok=pop(bank)<=limit;
            for(Mask v=bank;v;v&=v-1){
                int j=low(v);
                if(alternate){
                    dom[j]&=~m.independent[j][x];
                    dom[x]&=~m.independent[x][j];
                }else{
                    dom[x]&=~m.reject[x][j];
                    dom[j]&=~m.reject[j][x];
                }
                if(!dom[j] || !dom[x]) {ok=false;break;}
            }
            if(!ok){
                dead++;
                deepest=max(deepest,t);
                failed=failed<0?t:min(failed,t);
                return 0;
            }
        }
        verify(dom,bank);
        return 1;
    }
};
void finite(){
    int count=0,accept=0;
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
        set<int> yes;
        // Every assignment and every pair of two-letter panel inputs.
        for(int code=0;code<256;code++){
            int next[4][4];
            for(int r=0;r<4;r++){
                Deck d=p.d;
                for(auto [i,j]:tape) if(i!=((code>>(2*r))&3)) swap(d[i],d[j]);
                for(int s=0;s<4;s++) next[r][s]=d[s];
            }
            for(int word=0;word<256;word++){
                int bank=0,y=0;
                for(int t:{0,4}){
                    int r=(word>>t)&3,s=(word>>(t+2))&3;
                    bank|=(1<<r)|(1<<s);
                    y|=(p.d[r]<<(t))|(next[r][s]<<(t+2));
                }
                bool valid=pop(bank)<=3;
                for(int r=0;r<4;r++) if(bank&(1<<r))
                    for(int s=0;s<4;s++) if(bank&(1<<s)) valid &= next[r][s]!=p.d[r];
                if(valid) yes.insert(y);
            }
        }
        for(int y=0;y<256;y++){
            p.w={{y&3,(y>>2)&3},{(y>>4)&3,(y>>6)&3}};
            Domains dom;dom.fill(m.all);
            for(bool alt:{false,true}){
                Solve z(m,p,0,3,alt,200000);
                assert(z.search(dom)==int(yes.count(y)));
            }
            count++;accept+=yes.count(y);
        }
    }
    cout<<"tiny "<<count<<" "<<accept<<endl;
}
#ifndef W791_FREE_LIBRARY
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    finite();
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            // Supply the two allowed choices per reader for positive controls.
            int f=p.known[0],r=p.known[1],a=p.known[2],b=p.known[3];
            const Model &m=r?back:fwd;
            Domains d;
            for(int x=0;x<N;x++) d[x]=1|(bit((a*x+b)%N)&m.all);
            for(bool alt:{false,true}){
                Solve z(m,p,f,37,alt,200000);
                int code=z.search(d);
                cout<<"check "<<p.name<<" "<<alt<<" "<<code<<" "<<z.split<<endl;
                assert(code==1);
            }
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            const Model &m=r?back:fwd;
            Domains dom;dom.fill(m.all);
            int verdict=-1;
            for(bool alt:{false,true}){
                double begin=double(clock())/CLOCKS_PER_SEC;
                Solve z(m,p,f,37,alt,200000);
                int ret=z.search(dom);
                double end=double(clock())/CLOCKS_PER_SEC;
                assert(end<1500);
                if(!ret) assert(z.dead==z.split+1);
                cout<<p.name<<" "<<f<<" "<<r<<" "<<alt<<" "<<ret<<" "<<z.split<<" "<<z.dead
                    <<" "<<z.failed<<" "<<z.deepest<<" "<<end-begin<<endl;
                if(ret==2) break; // no conclusion to verify
                assert(verdict<0 || verdict==ret);
                verdict=ret;
            }
        }
    }
}
#endif
