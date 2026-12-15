#define W791_MATCH_LIBRARY
#include "match.cpp"
// Count only. Nonzero omissions are unique resources; several readers may
// use the physical full replay, up to the number of unmarked names + aliases.
struct Inject {
    Matching &test;
    const Model &m;
    const Packet &p;
    int frame,limit;
    double deadline;
    vector<Event> order;
    int src[9][150]{};
    int splits=0,dead=0,hall=0;
    Inject(Matching &q,const Packet &p,int f,int maxsize,double until):
        test(q),m(q.m),p(p),frame(f),limit(maxsize),deadline(until){
        map<vector<int>,int> repr;
        for(int h=0;h<(int)p.w.size();h++){
            vector<int> path;
            for(int t=f;t<(int)p.w[h].size();t++){
                path.push_back(p.w[h][t]);
                auto e=repr.emplace(path,h);
                src[h][t-f]=e.first->second;
                if(e.second)order.push_back({t-f,h,p.w[h][t]});
            }
        }
        stable_sort(order.begin(),order.end(),[](auto u,auto v){return u.t<v.t;});
    }
    bool prune(Domains &d,Mask bank,Mask added){
        if(pop(bank)>limit) return false;
        for(Mask v=bank;v;v&=v-1){
            int r=low(v);
            Mask ban=0,other=0;
            for(Mask j=added&bit(r)?bank:added;j;j&=j-1){
                ban|=m.reject[r][low(j)];
                other|=m.independent[r][low(j)];
            }
            assert(ban==other);
            d[r]&=~ban;
            if(!d[r])return false;
        }
        for(;;){
            Mask taken=0;
            int full=0;
            for(Mask v=bank;v;v&=v-1){
                Mask a=d[low(v)];
                if(a&(a-1))continue;
                if(a==1) full++;
                else if(a&taken)return false;
                else taken|=a;
            }
            if(full>test.copies)return false;
            if(full==test.copies)taken|=1;
            bool changes=false;
            for(Mask v=bank;v;v&=v-1){
                auto &a=d[low(v)];
                if((a&(a-1)) && (a&taken)){
                    a&=~taken;
                    if(!a)return false;
                    changes=true;
                }
            }
            if(!changes)break;
        }
        bool ok=test.copies_test(bank,d);
        assert(ok==test.forest(bank,d));
        if(!ok)hall++;
        return ok;
    }
    bool complete(Domains &d,Mask bank){
        Domains rows;
        int taken[128];fill_n(taken,128,-1);
        for(Mask v=bank;v;v&=v-1){
            int r=low(v);
            rows[r]=(d[r]&~Mask(1))|((d[r]&1)?((bit(test.copies)-1)<<N):0);
            Mask seen=0;
            if(!Matching::add(r,seen,rows,taken))return false;
        }
        Mask found=0;
        for(int k=0;k<128;k++)if(taken[k]>=0){
            int r=taken[k];
            Mask choice=k>=N?1:bit(k);
            assert(!(found&bit(r)) && (choice&d[r]));
            d[r]=choice;
            found|=bit(r);
        }
        assert(found==bank);
        Solve(m,p,frame,limit,false,200000).verify(d,bank);
        return true;
    }
    int search(Domains d,Mask bank){
        if(!prune(d,bank,bank)){dead++;return 0;}
        unsigned char hist[9][150];
        for(auto [t,h,g]:order){
            int x=p.where[g];
            for(int j=0;j<t;j++){
                int r=hist[src[h][j]][j];
                Mask u=d[r],changes=u&m.first.incident[x];
                int dst=m.first.pos[low(u)][x];
                bool ambiguous=changes && (u&(u-1));
                // Check the whole split decision by pulling each candidate
                // destination back through the independent gather.
                bool other=false;
                for(Mask w=u;w;w&=w-1) if(m.gather[low(w)][dst]!=x){other=true;break;}
                assert(ambiguous==other);
                if(ambiguous){
                    if(splits==200000 || (!(splits%128) && double(clock())/CLOCKS_PER_SEC>=deadline))return 2;
                    splits++;
                    Mask one=changes&-changes,rest=u&~one;
                    assert(one && rest && !(one&rest) && (one|rest)==u);
                    d[r]=rest;
                    int a=search(d,bank);
                    if(a)return a;
                    d[r]=one;
                    return search(d,bank);
                }
                x=dst;
            }
            hist[h][t]=x;
            if(!(bank&bit(x))){
                bank|=bit(x);
                if(!prune(d,bank,bit(x))){dead++;return 0;}
            }
        }
        assert(complete(d,bank));
        return 1;
    }
};
void small(){
    int tests=0,yes=0;
    for(int j=0;j<4;j++)for(int k=0;k<3;k++)for(int l=0;l<2;l++)for(int rev:{0,1}){
        vector<pair<int,int>> tape;
        for(int i=N-1;i>=4;i--) tape.emplace_back(i,i);
        tape.insert(tape.end(),{{3,j},{2,k},{1,l}});
        Packet p{};
        for(int i=0;i<N;i++)p.d[i]=i;
        for(auto [i,j]:tape) swap(p.d[i],p.d[j]);
        for(int i=0;i<N;i++)p.where[p.d[i]]=i;
        if(rev)reverse(tape.begin(),tape.end());
        Model m(4,tape);
        set<int> feasible[3];
        for(int word=0;word<256;word++) for(int key=0;key<256;key++){
            int y=0,full=0;
            Mask used=0,banned=0,actions=0;
            bool valid=true;
            Deck d;
            for(int i=0;i<4;i++){
                if(i%2==0)d=p.d;
                int r=(word>>(2*i))&3, a=(key>>(2*r))&3;
                if(!(used&bit(r))){
                    if(!a)full++;
                    else if(actions&bit(a)){valid=false;break;}
                    if(!(m.all&bit(a))){valid=false;break;}
                    actions|=bit(a);
                }
                int g=d[r];
                used|=bit(r);
                y|=g<<(2*i);
                for(auto [i,j]:tape)if(i!=a)swap(d[i],d[j]);
                banned|=bit(find(d.begin(),d.end(),g)-d.begin());
            }
            if(valid && pop(used)<=3 && !(used&banned))for(int n=max(1,full);n<=2;n++)feasible[n].insert(y);
        }
        for(int y=0;y<256;y++)for(int copies:{1,2}){
            p.w={{y&3,(y>>2)&3},{(y>>4)&3,(y>>6)&3}};
            Matching z(m,1,0);z.copies=copies;z.menu=m.all;
            Domains d;d.fill(z.menu);
            Inject solver(z,p,0,3,1500);
            int ret=solver.search(d,0);
            assert(ret==int(feasible[copies].count(y)));
            yes+=ret;tests++;
        }
    }
    cout<<"tiny "<<tests<<" "<<yes<<endl;
}
int main(){
    vector<pair<int,int>> tape;
    for(int i=N-1;i>0;i--){int j;cin>>j;tape.emplace_back(i,j);}
    Model fwd(N,tape);
    reverse(tape.begin(),tape.end());
    Model back(N,tape);
    small();
    int size;cin>>size;
    while(size--){
        Packet p;p.read();
        if(p.known[0]){
            Matching z(p.known[1]?back:fwd,p.known[2],p.known[3]);
            Domains d;
            for(int i=0;i<N;i++){
                int k;cin>>k;
                assert(z.menu&bit(k));d[i]=1|bit(k);
            }
            Inject check(z,p,p.known[0],30,100);
            int ret=check.search(d,0);
            assert(ret==1);
            cout<<"check "<<p.name<<" "<<check.splits<<endl;
            continue;
        }
        int count;cin>>count;
        double deadline=p.name=="eye"?double(clock())/CLOCKS_PER_SEC+300:600;
        for(int i=0;i<count;i++){
            int f,r,step,b,maximum;cin>>f>>r>>step>>b>>maximum;
            Matching z(r?back:fwd,step,b);
            int passes=0,high=0;
            assert(!z.propagate(p,f,passes,high,true));
            assert(high==maximum && pop(z.last_forced)==high);
            Inject solver(z,p,f,30,deadline);
            Domains d;d.fill(z.menu);
            double begin=double(clock())/CLOCKS_PER_SEC;
            int ret=begin>=deadline?2:solver.search(d,z.last_forced);
            if(!ret)assert(solver.splits+1==solver.dead);
            cout<<p.name<<" "<<f<<" "<<r<<" "<<step<<" "<<b<<" "<<ret<<" "<<solver.splits<<" "
                <<solver.dead<<" "<<solver.hall<<" "<<double(clock())/CLOCKS_PER_SEC-begin<<endl;
        }
    }
}
