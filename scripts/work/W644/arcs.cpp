// Use differences only. A common per-tick addition and common history disappear.
#define AS_LIBRARY
#include "bound.cpp"
using Line=array<int,136>;
struct Panel {int n; Line y;};
Panel panels[9]{};
int longest;
constexpr int mod(int a){return (a+249)%83;}
struct Diff {
    Line d{};
    void run(int i,int j,const Rule& rule,bool plain){
        auto &x=panels[i],&y=panels[j];
        int n=min(x.n,y.n);
        for(int t=0;t<n;t++){
            auto at=[&](int lag){
                int k=t-lag-1;
                return k<0?0:plain?d[k]:x.y[k]-y.y[k];
            };
            d[t]=mod(x.y[t]-y.y[t]-at(rule.a[t%5])-rule.sign*at(rule.b[t%5]));
        }
    }
};
int occupancy(int *x,int n){
    if(n==0)return 0;
    sort(x,x+n);
    int best=0;
    for(int i=0;i<n;i++)x[n+i]=x[i]+83;
    for(int i=0,j=0;i<n;++i){
        while(x[j]-x[i]<30)j++;
        best=max(best,j-i);
    }
    return best;
}
struct Record {
    int pooled=0;
    int tri[84]{};
};
Record reference(const Rule& rule,bool plain){
    Diff offsets[9];
    Record rec;
    for(int i=0;i<9;i++)offsets[i].run(i,longest,rule,plain);
    for(int t=0;t<panels[longest].n;t++){
        int x[18],n=0;
        for(int i=0;i<9;i++)if(t<panels[i].n)x[n++]=offsets[i].d[t];
        rec.pooled+=n-occupancy(x,n);
    }
    int r=0;
    for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int k=j+1;k<9;k++){
        int end=max({panels[i].n,panels[j].n,panels[k].n});
        for(int t=0;t<end;t++){
            int x[6],n=0;
            if(t<panels[i].n)x[n++]=offsets[i].d[t];
            if(t<panels[j].n)x[n++]=offsets[j].d[t];
            if(t<panels[k].n)x[n++]=offsets[k].d[t];
            if(!n)continue;
            // Small sorting network followed by largest cyclic gap.
            if(n==1)continue;
            if(x[0]>x[1])swap(x[0],x[1]);
            if(n==2){
                int gap=x[1]-x[0];
                rec.tri[r]+=gap>=30 && gap<=53;
                continue;
            }
            if(x[1]>x[2])swap(x[1],x[2]);
            if(x[0]>x[1])swap(x[0],x[1]);
            int a=x[1]-x[0],b=x[2]-x[1],c=83+x[0]-x[2];
            rec.tri[r]+=(max(a,max(b,c))<54)+(min(a,min(b,c))>=30);
        }
        ++r;
    }
    return rec;
}
// Independently form every pair using prefilled 12-cell difference histories.
// F_ij marks times when j lies in the clockwise arc starting at i.
using Flags=array<uint64_t,3>;
Record pairs(const Rule& r,bool plain){
    Flags F[9][9]{},live[9]{};
    int count[9][136]{},members[136]{};
    for(int i=0;i<9;i++){
        for(int t=0;t<panels[i].n;t++){
            live[i][t/64]|=1ull<<(t%64);
            count[i][t]=1;
            members[t]++;
        }
    }
    for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){
        int h[148]{};
        for(int t=0;t<min(panels[i].n,panels[j].n);t++){
            int v=panels[j].y[t]-panels[i].y[t];
            int a=h[11+t-r.a[t%5]],b=h[11+t-r.b[t%5]];
            int z=((v-a-r.sign*b)%83+83)%83;
            h[t+12]=plain?z:v;
            if(z<=29){F[i][j][t/64]|=1ull<<(t%64);count[i][t]++;}
            if(z==0 || z>=54){F[j][i][t/64]|=1ull<<(t%64);count[j][t]++;}
        }
    }
    Record result;
    for(int t=0;t<136;t++){
        int best=0;
        for(int i=0;i<9;i++)best=max(best,count[i][t]);
        result.pooled+=members[t]-best;
    }
    int p=0;
    for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int k=j+1;k<9;k++){
        int covered=0;
        for(int a=0;a<3;a++){
            auto one=live[i][a]|live[j][a]|live[k][a];
            auto two=F[i][j][a]|F[j][i][a]|F[i][k][a]|F[k][i][a]|F[j][k][a]|F[k][j][a];
            auto three=(F[i][j][a]&F[i][k][a])|(F[j][i][a]&F[j][k][a])|(F[k][i][a]&F[k][j][a]);
            covered+=__builtin_popcountll(one)+__builtin_popcountll(two)+__builtin_popcountll(three);
        }
        result.tri[p++]=panels[i].n+panels[j].n+panels[k].n-covered;
    }
    return result;
}
struct Stats{
    int total=0,minall=9999,mint=9999,den=1,pass=0,pass3=0,triples=0;
    void add(const Record& v){
        ++total;
        int n=0;
        for(auto& g:panels)n+=g.n;
        minall=min(minall,v.pooled);
        pass+=10*v.pooled<=n;
        bool any=false;
        int t=0;
        for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int k=j+1;k<9;k++){
            int d=panels[i].n+panels[j].n+panels[k].n;
            int m=v.tri[t++];
            if(m*den<mint*d){mint=m;den=d;}
            if(m*10<=d){any=true;triples++;}
        }
        pass3+=any;
    }
};
void readpkt(){
    longest=0;
    for(int i=0;i<9;i++){
        cin>>panels[i].n;
        assert(panels[i].n>0 && panels[i].n<=136);
        for(int j=0;j<panels[i].n;j++)cin>>panels[i].y[j];
        if(panels[i].n>panels[longest].n)longest=i;
    }
    assert(cin);
}
Record verify(Rule r,bool plain){
    auto a=reference(r,plain),b=pairs(r,plain);
    if(a.pooled!=b.pooled)cerr<<"pooled "<<a.pooled<<" "<<b.pooled<<"\n";
    for(int i=0;i<84;i++)if(a.tri[i]!=b.tri[i])cerr<<i<<" "<<a.tri[i]<<" "<<b.tri[i]<<"\n";
    assert(a.pooled==b.pooled && equal(a.tri,a.tri+84,b.tri));
    return a;
}
#ifndef ARCS_LIBRARY
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    if(argc>1){
        int n;
        cin>>n;
        for(int i=0;i<n;i++){
            int plain;
            Rule r;
            cin>>plain>>r.sign;
            for(int& v:r.a)cin>>v;
            for(int& v:r.b)cin>>v;
            readpkt();
            Record a=verify(r,plain);
            cout<<a.pooled;
            for(int x:a.tri)cout<<" "<<x;
            cout<<"\n";
        }
        return 0;
    }
    readpkt();
    for(int tonic=0;tonic<12;++tonic){
        Row a={7,3,7,4,9},b={4,0,11,8,5};
        for(auto p:{&a,&b})for(int& z:*p)z=(z+12-tonic)%12;
        Stats st[2];
        for(auto u:variants(a))for(auto v:variants(b))
        for(auto r:{Rule{u,v,1},Rule{u,v,-1},Rule{v,u,-1}})
            for(int h:{0,1})st[h].add(verify(r,h));
        for(auto q:st)cout<<q.total<<" "<<q.minall<<" "<<q.mint<<" "<<q.den<<" "<<q.pass<<" "<<q.pass3<<" "<<q.triples<<endl;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
#endif
