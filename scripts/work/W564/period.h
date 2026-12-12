// Count affine-image intersections, never solve for the schedule.
using Vec=vector<int>;
using Rows=vector<Vec>;
using ll=long long;
int inv83(int u){
    for(int k=1;k<83;k++)if(k*u%83==1)return k;
    assert(false);
    return 0;
}
void subtract_row(Vec &v,const Vec &w,int u){
    for(int j=0;j<int(v.size());j++)v[j]=mod(v[j]-u*w[j]);
}
struct Relation{
    int target;
    vector<pair<int,int>> terms;
};
struct Image{
    vector<int> basis;
    vector<Relation> tests;
    void record(int k,const Vec &v){
        Relation r{k,{}};
        for(int i=0;i<int(v.size());i++)if(v[i])r.terms.emplace_back(i,v[i]);
        tests.push_back(r);
    }
    // Insert rows, appending their expression in terms of earlier independent rows.
    void forward(const Rows &x,const Vec &order){
        int n=x[0].size();
        Rows pivot(n),expression(n);
        for(int i:order){
            Vec v=x[i],q(n);
            for(int j=0;j<n;j++)if(v[j]&&!pivot[j].empty()){
                subtract_row(q,expression[j],v[j]);
                subtract_row(v,pivot[j],v[j]);
            }
            int j=0;while(j<n&&!v[j])j++;
            if(j==n){
                for(auto &z:q)z=mod(-z);
                record(i,q);
            }else{
                int h=inv83(v[j]);
                q[basis.size()]=1;
                for(auto &z:q)z=z*h%83;
                for(auto &z:v)z=z*h%83;
                pivot[j]=v;
                expression[j]=q;
                basis.push_back(i);
            }
        }
    }
    // Column operations transform the matrix into coordinates in the chosen row basis.
    void backward(Rows x,const Vec &order){
        int n=x[0].size();
        for(int i:order){
            int k=basis.size(),j=n-1;
            while(j>=k&&!x[i][j])j--;
            if(j<k){record(i,x[i]);continue;}
            basis.push_back(i);
            for(auto &v:x)swap(v[k],v[j]);
            int h=inv83(x[i][k]);
            for(auto &v:x)v[k]=v[k]*h%83;
            for(int col=0;col<n;col++)if(col!=k){
                int z=x[i][col];
                for(auto &v:x)v[col]=mod(v[col]-v[k]*z);
            }
        }
    }
    ll count(const Rows &x,const Rows &domains,bool rev){
        Vec order;
        for(int i=0;i<int(x.size());i++)order.push_back(i);
        sort(order.begin(),order.end(),[&](int a,int b){
            if(domains[a].size()!=domains[b].size())return domains[a].size()<domains[b].size();
            return rev?a>b:a<b;
        });
        if(rev)backward(x,order);else forward(x,order);
        for(auto &r:tests)for(int j=0;j<int(x[0].size());j++){
            int y=0;
            for(auto [k,v]:r.terms)y+=x[basis[k]][j]*v;
            assert(y%83==x[r.target][j]);
        }
#ifdef TWO_CLOCKS
        if(x.size()==69)assert(basis.size()==36);
        // Schedule each row check at the first depth where all terms are known.
        vector<vector<Relation>> groups(basis.size()+1);
        for(auto &r:tests)groups[r.terms.empty()?0:r.terms.back().first+1].push_back(r);
        vector<Bits> sets(x.size());
        for(int i:order)for(int z:domains[i])sets[i]|=Bits(1)<<z;
        Vec values(basis.size());
        ll nodes=0;
        auto visit = [&](auto&& self,int depth)->ll {
            if(++nodes>500000000)return -1;
            for(auto &r:groups[depth]){
                int sum=0;
                for(auto [j,w]:r.terms)sum+=values[j]*w;
                if(!(sets[r.target]>>(sum%83)&1))return 0;
            }
            if(depth==int(basis.size()))return 1;
            ll answer=0;
            for(int v:domains[basis[depth]]){
                values[depth]=v;
                ll sub=self(self,depth+1);
                if(sub<0)return -1;
                answer+=sub;
            }
            return answer;
        };
        return visit(visit,0);
#else
        ll cells=1;
        for(int k:basis){
            cells*=domains[k].size();
            if(cells>100000000)return -1;
        }
        vector<Bits> sets(x.size());
        for(int i:order)for(int z:domains[i])sets[i]|=Bits(1)<<z;
        Vec values(basis.size());
        ll total=0;
        // Only independent output coordinates are enumerated.
        for(ll i=0;i<cells;i++){
            ll tmp=i;
            for(int j=0;j<int(basis.size());j++){
                auto &allowed=domains[basis[j]];
                values[j]=allowed[tmp%allowed.size()];
                tmp/=allowed.size();
            }
            bool pass=true;
            for(auto &r:tests){
                int z=0;
                for(auto [j,w]:r.terms)z+=w*values[j];
                if(!(sets[r.target]>>(z%83)&1)){pass=false;break;}
            }
            total+=pass;
        }
        return total;
#endif
    }
};
ll image_size(const Rows &x,const Rows &domains){
    ll p=Image().count(x,domains,false),q=Image().count(x,domains,true);
    if(p<0||q<0)return -1;
    assert(p==q);
    return p;
}

ll fixed_count(const Packet& x,const Values& domains,int a,int b,int d,int e,int s,int seed){
    int base[135]={};
#ifdef TWO_CLOCKS
    Rows mat(135,Vec(37)),allowed;
#else
    Rows mat(135,Vec(33)),allowed;
#endif
    for(int k=0;k<135;k++){
        int y=s*x[4][k];
        y-=a*s*(k>=4?x[4][k-4]:24)+b*s*(k>=33?x[4][k-33]:24);
        y-=d*(k>=4?base[k-4]:seed)+e*(k>=33?base[k-33]:seed);
        base[k]=mod(y);
        // F column is the negative of the scaled forcing.
        mat[k][k%33]=1;
#ifdef TWO_CLOCKS
        mat[k][33+k%4]=1;
#endif
        if(k>=4)subtract_row(mat[k],mat[k-4],d);
        if(k>=33)subtract_row(mat[k],mat[k-33],e);
        if(k>=66){
            allowed.push_back({});
            for(int z:domains[k])allowed.back().push_back(mod(z-base[k]));
        }
    }
    return image_size(Rows(mat.begin()+66,mat.end()),allowed);
}

void positive(){
    Rows toy={{1,2,0},{0,1,0},{1,3,0},{0,0,0}};
    assert(image_size(toy,{{0,1},{0,1},{1},{0}})==2);
    assert(image_size(toy,{{0,1},{0,1},{3},{0}})==0);
    for(int i=0;i<16;i++){
        int a,b,d,e,s;cin>>a>>b>>d>>e>>s;
        Packet x=original();
        Values v;
        for(int k=66;k<135;k++){
            int z;cin>>z;v[k]={z};
        }
        assert(fixed_count(x,v,a,b,d,e,s,24)==1);
    }
}

void details(const Packet &x,const Matrix &mat,int a,int b,int d,int e,int s){
    Values v;
    for(int k=66;k<135;k++){
        Bits allowed=mask[2][s][0];
        for(int j=0;j<9;j++)if(j!=4&&k<length[j])allowed&=mask[2][s][mat.cols[k][j-(j>4)]];
        v[k]=unpack(allowed);
        assert(!v[k].empty());
    }
    cout<<fixed_count(x,v,a,b,d,e,s,24)<<' '<<fixed_count(x,v,a,b,d,e,s,24*s%83)<<' ';
#ifdef TWO_CLOCKS
    cout<<"0\n";
    return;
#endif
    if(!e){cout<<"-1\n";return;}
    bool used[135]={};
    for(int t=132;t<=134;t++){
        int idx[]={t,t-4,t-33,t-37,t-66};
        int w[]={1,d,e-1,-d,-e};
        Vec counts(83);counts[0]=1;
        for(int i=0;i<5;i++){
            int k=idx[i];
            assert(!used[k]);used[k]=true;
            Vec next(83);
            for(int x0:v[k])for(int j=0;j<83;j++)next[mod(j+w[i]*x0)]+=counts[j];
            counts=next;
        }
        auto rhs=[&](int k){return s*(x[4][k]-a*x[4][k-4]-b*x[4][k-33]);};
        int val=counts[mod(rhs(t)-rhs(t-33))];
        int direct=0;
        for(int i:v[t])for(int j:v[t-4])for(int k:v[t-33])for(int l:v[t-37])for(int m:v[t-66])
            direct+=mod(rhs(t)-i-d*j-e*k)==mod(rhs(t-33)-k-d*l-e*m);
        assert(val==direct);
        cout<<val<<' ';
    }
    for(int k=66;k<135;k++)if(!used[k])cout<<v[k].size()<<' ';
    cout<<endl;
}
