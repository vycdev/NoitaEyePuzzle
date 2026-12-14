#define DENSE_LIBRARY
#include "dense.cpp"
// In a bank of known cyclic shape allow every translation simultaneously.
// Check both recurrence directions on every surviving graph shape.
struct Channel {
    Forward f;
    Reverse b;
    int n,m,A,K;
    Panel ds;
    long long layers=0,tests=0;
    struct State{Mask loose[16],locked[16];};
    State table[150];
    void witness(Mask T){
        int i=0;
        auto &end=table[m-1];
        while(!(end.loose[i]|end.locked[i]))i++;
        int r=first(end.loose[i]|end.locked[i]);
        f.steps[m-1]=ds[i];
        bool locked=!(end.loose[i]&bit(r));
        for(int t=m-1;t>0;t--){
            f.steps[t-1]=ds[i];
            r=(r+ds[i]+f.q[t-1]-f.q[t]+n)%n;
            auto &state=table[t-1];
            if(locked){
                int j=0;
                while(j<K && !(state.loose[j]&bit(r)))j++;
                assert(j<K);
                i=j;locked=false;
            }else{
                locked=!(state.loose[i]&bit(r));
                assert(!locked || (state.locked[i]&bit(r)));
            }
        }
        f.replay(f.shift(T,(f.q[0]+n-r)%n),false);
    }
    bool left(Mask T){
        for(int i=0;i<K;i++){
            table[0].loose[i]=T;
            table[0].locked[i]=0;
        }
        for(int t=1;t<m;t++){
            auto &old=table[t-1],&now=table[t];
            Mask changes=0,live=0;
            for(int i=0;i<K;i++)changes|=old.loose[i];
            for(int i=0;i<K;i++){
                int jump=(f.q[t]-f.q[t-1]-ds[i]+2*n)%n;
                now.loose[i]=T&f.shift(old.loose[i]|old.locked[i],jump);
                // A gratuitous "change" to the same speed is dominated by
                // continuing it. It cannot admit an illegal speed sequence.
                now.locked[i]=T&f.shift(changes,jump);
                live|=now.loose[i]|now.locked[i];
            }
            layers++;
            if(!live)return false;
        }
        return true;
    }
    bool right(Mask T){
        // Suffix sets indexed by the outgoing speed. At t+1 the next
        // change is allowed only if we did not change at t.
        Mask forced[16],any[16],hold[16];
        for(int i=0;i<K;i++)forced[i]=any[i]=T;
        for(int t=m-2;t>=0;t--){
            Mask switchable=0,live=0;
            for(int i=0;i<K;i++){
                int back=(b.q[t]-b.q[t+1]+n+ds[i])%n;
                hold[i]=T&b.shift(any[i],back);
                switchable|=T&b.shift(forced[i],back);
            }
            for(int i=0;i<K;i++){
                forced[i]=hold[i];
                any[i]=forced[i]|switchable;
                live|=any[i];
            }
            layers++;
            if(!live)return false;
        }
        return true;
    }
    bool inspect(Mask T,Mask mayDrop){
        f.tick();b.tick();tests++;
        bool a=left(T),r=right(T);
        assert(a==r);
        if(!a)return false;
        if(countbits(T)==A){
            witness(T);return true;
        }
        while(mayDrop){
            Mask v=bit(first(mayDrop));
            mayDrop^=v;
            if(inspect(T^v,mayDrop))return true;
        }
        return false;
    }
    bool multi(Mask T,const Panel &S){
        ds.clear();
        for(int d:S){ds.push_back(d);ds.push_back(n-d);}
        K=ds.size();assert(K<=16);
        return inspect(T,T);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,A,k,N,stop;
    while(cin>>n>>A>>k>>N>>stop){
        Panel B(n);for(int &x:B)cin>>x;
        vector<pair<Mask,Panel>> menu(k);
        for(auto &item:menu){
            uint64_t hi,lo;int s;cin>>hi>>lo>>s;
            item.first=(Mask(hi)<<64)|lo;
            item.second.resize(s);
            for(int &x:item.second)cin>>x;
        }
        Channel z;
        z.n=n;z.A=A;
        cout<<"[";
        for(int p=0;p<N;p++){
            int m;cin>>m;assert(m>=2 && m<=150);
            Panel w(m);for(int &x:w)cin>>x;
            if(stop==2)continue;
            z.m=m;
            z.f.setup(B,w,A);z.b.setup(B,w,A);
            int multi=0,x=0,y=0;
            try{
                for(auto &row:menu)if(z.multi(row.first,row.second)){multi=1;break;}
            }catch(Cap&){multi=-1;}
            if(multi==0){
                try{
                    for(int d=1;d<=n/2;d++){
                        z.f.support({d});
                        if(z.f.test()){x=1;break;}
                    }
                }catch(Cap&){x=-1;}
                try{
                    for(int d=n/2;d>=1;d--){
                        z.b.support({d});
                        if(z.b.test()){y=1;break;}
                    }
                }catch(Cap&){y=-1;}
                assert(x<0 || y<0 || x==y);
            }else x=y=multi;
            cout<<"["<<x<<","<<y<<","<<multi<<"],";
            if(stop==1 && !x && !y)stop=2;
        }
        cout<<"["<<z.f.nodes<<","<<z.f.probes<<","<<z.b.nodes<<","<<z.b.probes<<","<<z.tests<<","<<z.layers<<"]]\n";
    }
}
