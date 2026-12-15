#define W791_LIBRARY
#include "support.cpp"
struct Local {
    Step model;
    Mask allowed[N]{};
    Deck u[N];
    Local(vector<pair<int,int>> log):model(log){
        for(int i=0;i<N;i++){
            u[i]=model.u;
            swap(u[i][model.x[i]],u[i][model.y[i]]);
            allowed[i]=1;
        }
        Deck d;
        for(int r=0;r<N;r++) d[r]=r;
        for(auto [i,j]:log){
            if(i!=j){
                for(int r:{i,j,int(d[i]),int(d[j]),model.x[i],model.y[i]}) allowed[r]|=bit(i);
                for(int r=0;r<N;r++)
                    assert(bool(allowed[r]&bit(i))==(r==i || r==j || u[i][r]!=u[0][r] ||
                            model.pos[i][r]!=model.pos[0][r]));
            }
            swap(d[i],d[j]);
        }
    }
    // Position method. Track reachable destinations of each starting
    // slot separately for the printed card and for every other card.
    Mask viaPositions(CardSets &pos,int g,Mask fixed,Mask banned=0) const {
        Mask readers=pos[g]&~banned;
        CardSets to{};
        Mask moved=0;
        for(Mask v=readers;v;v&=v-1){
            int r=low(v);
            for(Mask q=(fixed?fixed:allowed[r]);q;q&=q-1){
                int k=low(q);
                moved|=bit(model.pos[k][r]);
                for(int j=0;j<N;j++) if(j!=r) to[j]|=bit(model.pos[k][j]);
            }
        }
        for(int c=0;c<N;c++){
            Mask z=0;
            for(Mask v=pos[c];v;v&=v-1) z|=to[low(v)];
            pos[c]=c==g?moved:z;
        }
        return readers;
    }
    // Deck method. Force the printed glyph into each possible reader,
    // delete it elsewhere, union all allowed gathers.
    Mask viaDeck(CardSets &d,int g,Mask fixed,Mask banned=0) const {
        Mask readers=0;
        CardSets next{};
        for(int r=0;r<N;r++) if(!(banned&bit(r)) && (d[r]&bit(g))){
            readers|=bit(r);
            for(Mask v=(fixed?fixed:allowed[r]);v;v&=v-1){
                for(int j=0;j<N;j++){
                    int from=u[low(v)][j];
                    next[j]|=from==r?bit(g):d[from]&~bit(g);
                }
            }
        }
        d=next;
        return readers;
    }
};
struct Both {CardSets pos,d;};
struct Answer {int lb=0,clock=-1,n=0,singles=0,splits=0;};
Answer run(const Local &m,const Packet &p,int f,int depth){
    Answer ans;
    vector<Both> s[9];
    int end=0;
    for(int h=0;h<9;h++){
        end=max(end,int(p.w[h].size())-f);
        Both start{};
        for(int r=0;r<N;r++) {start.d[r]=bit(p.d[r]);start.pos[p.d[r]]=bit(r);}
        s[h].push_back(start);
    }
    Mask singles=0;
    vector<Mask> other;
    for(int t=0;t<end;t++){
        for(int h=0;h<9;h++) if(f+t<(int)p.w[h].size()){
            int g=p.w[h][f+t];
            Mask sites=0;
            if(t<depth){
                vector<Both> future;
                set<CardSets> seen;
                for(auto &state:s[h]){
                    int r=low(state.pos[g]);
                    assert(state.pos[g]==bit(r) && state.d[r]==bit(g));
                    ans.splits+=pop(m.allowed[r])-1;
                    assert(ans.splits<=200000);
                    for(Mask v=m.allowed[r];v;v&=v-1){
                        Both z=state;
                        Mask fixed=v&-v;
                        Mask a=m.viaPositions(z.pos,g,fixed),b=m.viaDeck(z.d,g,fixed);
                        assert(a==b);
                        for(int j=0;j<N;j++) assert(z.pos[low(z.d[j])]==bit(j));
                        sites|=a;
                        if(seen.insert(z.d).second) future.push_back(z);
                    }
                }
                s[h].swap(future);
            }else{
                for(auto &state:s[h]){
                    Mask a=m.viaPositions(state.pos,g,0),b=m.viaDeck(state.d,g,0);
                    assert(a==b && a);
                    sites|=a;
                }
            }
            if(p.known[0]) assert(sites&bit(p.truth[h][t]));
            ans.n++;
            if(pop(sites)==1) singles|=sites;
            else other.push_back(sites);
        }
        ans.lb=max(ans.lb,pack(singles,other));
        ans.singles=pop(singles);
        if(ans.lb>37){ans.clock=t;break;}
    }
    return ans;
}
#ifndef W791_LOCAL_LIBRARY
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
            int k=p.known[1];
            auto ans=run(k?back:fwd,p,p.known[0],p.known[2]);
            assert(ans.lb<=30 && ans.n==1027);
            cout<<p.name<<" "<<ans.n<<" "<<ans.splits<<endl;
            continue;
        }
        for(int f:{1,3}) for(int r:{0,1}){
            int total=0;
            for(int depth=0;depth<=4;depth++){
                Answer a=run(r?back:fwd,p,f,depth);
                total+=a.splits;
                assert(total<=200000);
                cout<<p.name<<" "<<f<<" "<<r<<" "<<depth<<" "<<a.lb<<" "<<a.clock<<" "
                     <<a.singles<<" "<<a.n<<" "<<a.splits<<endl;
                if(a.lb>37) break;
            }
            assert(double(clock())/CLOCKS_PER_SEC<1500);
        }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
#endif
