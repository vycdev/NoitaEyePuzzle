#include "model.hpp"

struct Equation {
    int left,right;
    Mask support;
    array<uint8_t,N> coef;
};
struct Limit {};
struct Budget {
    int left;
    double end;
    void charge(){
        if(left<=0 || (!(left&1023) && double(clock())/CLOCKS_PER_SEC>=end))throw Limit{};
        --left;
    }
};
struct Solver {
    int m,n;
    Budget &budget;
    vector<int> label,panel;
    int local;
    vector<array<uint8_t,N>> prefix;
    vector<int> occ[N];
    vector<Equation> eq[N];
    vector<Proof> proof;
    vector<Mask> legal;
    Solver(const Packet &p,int size,Budget &b):m(size),n(p.n),budget(b){
        // All pairs include in particular adjacent equal-rank visits and
        // the first visits in different panels. Duplicate rows cost no soundness.
        local=p.local;
        int group=0;
        for(auto &row:p.rows){
            ++group;
            int64_t s=p.origin;
            array<uint8_t,N> sum{};
            for(int y:row){
                s=(16807*s)%P;
                int a=(s*(m-p.mode)+int64_t(p.mode)*(P/2))/P;
                occ[y].push_back(int(label.size()));
                label.push_back(y);
                panel.push_back(local?group:0);
                sum[y]=(sum[y]+a)%m;
                prefix.push_back(sum);
            }
        }
        for(int y=0;y<n;y++){
            for(int i:occ[y]) for(int j:occ[y]) if(i<j && panel[i]==panel[j]){
                auto e=diff(i,j);
                if(e.support)eq[y].push_back(e);
            }
            stable_sort(eq[y].begin(),eq[y].end(),[](const Equation&a,const Equation&b){
                return countbits(a.support)<countbits(b.support);
            });
        }
    }
    Equation diff(int i,int j)const{
        Equation e{i,j,0,{}};
        for(int z=0;z<n;z++){
            int v=prefix[j][z]-prefix[i][z];
            if(v<0)v+=m;
            if(v)e.support|=bit(z);
            e.coef[z]=v;
        }
        return e;
    }
    int residue(const Equation &e,Mask yes)const{
        int d=0;
        for(Mask t=yes&e.support;t;t&=t-1)d+=e.coef[low(t)];
        return d%m;
    }
    // Are there exactly k optional coefficients making the difference zero?
    // Drop zeros, keep all counts possible after padding. Return as soon as
    // we have a witness. State v[j] is a set of sums mod m.
    bool possible(const Equation&e,int d,Mask free,int k)const{
        Mask opts=e.support&free;
        int a=max(0,k-countbits(free^opts)), b=min(k,countbits(opts));
        if(!a&&!d)return true;
        if(!b)return false;
        Word v[N+1]={1};
        Word mask=(Word(1)<<m)-1,goal=Word(1)<<((m-d)%m);
        int h=0;
        for(;opts;opts&=opts-1){
            int x=e.coef[low(opts)];
            for(int j=min(++h,b);j>0;j--){
                v[j]|=((v[j-1]<<x)&mask)|(v[j-1]>>(m-x));
                if(j>=a && (v[j]&goal))return true;
            }
        }
        return false;
    }
    bool impossible(int y,Mask live){
        for(const auto&e:eq[y]){
            if(!possible(e,e.coef[y],live^bit(y),m-1)){
                proof.push_back({Proof::Remove,e.left,e.right});
                return true;
            }
        }
        return false;
    }
    void dfs(Mask yes,Mask free){
        budget.charge();
        int k=m-countbits(yes);
        assert(k>=0 && countbits(free)>=k);
        if(k==countbits(free))yes|=free;
        if(!k || k==countbits(free)){free=0;k=0;}
        Mask branch=0;
        int best=N+1,part=0;
        // A nonzero residual forces selection from its support.
        for(Mask t=yes;t;t&=t-1){
            int y=low(t);
            for(const auto&e:eq[y]){
                int d=residue(e,yes);
                Mask cand=e.support&free;
                int c=countbits(cand);
                if(!d && c<=countbits(free)-k)continue;
                // Long rows may be left to descendants. Full leaves use all rows.
                if(c>12 && c>best)continue;
                if(!possible(e,d,free,k)){
                    proof.push_back({Proof::Conflict,e.left,e.right});return;
                }
                if(d && c<best){best=c;branch=cand;part=1;}
            }
        }
        // Distinct ranks cannot occupy the same ordinal. Check the first
        // observed occurrences. Other visits are tied by the equations.
        for(Mask t=yes;t;t&=t-1){
            int y=low(t);
            if(occ[y].empty())continue;
            for(Mask u=t&(t-1);u;u&=u-1){
                int z=low(u);
                if(occ[z].empty())continue;
                int prev=-1;
                for(int i:occ[y]){
                    if(panel[i]==prev)continue;
                    prev=panel[i];
                    for(int j:occ[z])if(panel[j]==prev){
                        auto e=diff(i,j);
                        if(!residue(e,yes)){
                            Mask cand=e.support&free;
                            if(!cand){proof.push_back({Proof::Conflict,e.left,e.right});return;}
                            if(countbits(cand)<best){best=countbits(cand);branch=cand;part=2;}
                        }
                        break;
                    }
                }
            }
        }
        if(!free){
            proof.push_back({Proof::Legal,0,0});legal.push_back(yes);return;
        }
        if(!part)branch=free;
        int z=low(branch);
        for(Mask t=branch;t;t&=t-1)if(occ[low(t)].size()>occ[z].size())z=low(t);
        proof.push_back({Proof::Split,z,0});
        dfs(yes|bit(z),free^bit(z));
        dfs(yes,free^bit(z));
    }
    void run(){
        Mask live=bit(n)-1;
        bool changed=true;
        while(changed && countbits(live)>=m){
            changed=false;
            for(int y=0;y<n && countbits(live)>=m;y++)if(live&bit(y)){
                budget.charge();
                if(impossible(y,live)){live^=bit(y);changed=true;}
            }
        }
        while(countbits(live)>=m){
            int y=low(live);
            live^=bit(y);
            dfs(bit(y),live);
        }
    }
};
int main(){
    int upper,cap,len,queries;
    Packet p;
    while(cin>>p.n>>p.origin>>p.mode>>p.local>>len>>upper>>cap>>queries){
        assert(2<=p.n && p.n<=N && 1<=upper && upper<=min(p.n,62));
        p.rows.resize(len);
        for(auto &row:p.rows){
            int l;cin>>l;row.resize(l);
            for(int &y:row){cin>>y;assert(y>=0&&y<p.n);}
        }
        Budget b{cap,1799};
        for(int i=0;i<queries;i++){
            int m,y;cin>>m;
            Mask u=0;
            for(int j=0;j<m;j++){cin>>y;u|=bit(y);}
            assert(countbits(u)==m && m<=62);
            Solver s(p,m,b);
            bool ok=true;
            for(Mask t=u;t;t&=t-1)for(auto &e:s.eq[low(t)])ok &= !s.residue(e,u);
            if(ok){
                s.dfs(u,0);
                ok=!s.legal.empty();
            }
            assert(supplied(p,u)==ok);
            cout<<"Q "<<ok<<"\n";
        }
        for(int m=2;m<=upper;m++){
            int start=b.left;
            clock_t c=clock();
            try{
                Solver s(p,m,b);
                s.run();
                clock_t v=clock();
                auto a=verify(p,m,s.proof);
                assert(a.pools==s.legal);
                clock_t f=clock();
                cout<<"S "<<m<<" "<<start-b.left<<" "<<a.removed<<" "<<a.splits<<" "<<a.gaps<<" "
                    <<a.cross<<" "<<a.collisions<<" "<<digits(a.volume)<<" "<<v-c<<" "<<f-v;
                for(auto u:a.pools)cout<<" "<<digits(u);
                cout<<"\n";
            }catch(Limit&){cout<<"CAP "<<m<<" "<<start-b.left<<"\n";break;}
        }
        cout<<"END "<<CLOCKS_PER_SEC<<" "<<clock()<<endl;
    }
}
