// Second route: integer exterior products and control coverage bounds.
#include <iostream>
#include <array>
#include <vector>
#include <cassert>
#include <cmath>
#include <algorithm>
using namespace std;
using I=__int128;
using Point=array<long long,4>;
using Plane=array<I,4>;
Point minusP(Point a,Point b){
    return {a[0]-b[0],a[1]-b[1],a[2]-b[2],a[3]-b[3]};
}
Plane plane(Point x,Point y,Point z){
    Plane out={};
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
        I minor=I(x[i])*y[j]-I(x[j])*y[i];
        int u=0,v=3;
        while(u==i||u==j)u++;
        while(v==i||v==j)v--;
        if((i+j)%2==0)minor=-minor;
        out[v]+=minor*z[u];
        out[u]-=minor*z[v];
    }
    return out;
}
struct Rule{unsigned drop;uint64_t kept;};
int cnt(uint64_t a){return __builtin_popcountll(a);}
// Compute the top of each signed 192-bit product after dropping
// 48 low bits. Its absolute error in shifted units is <1.
I high(I h,long long x){
    I q=h>>48;
    long long rem=h&((1LL<<48)-1);
    return q*x+((I(rem)*x)>>48);
}
int main(int,char** argv){
    int bits=string(argv[0]).find("coarse")==string::npos?36:24;
    int n,m,f;
    assert(cin>>n>>m>>f);
    int N=n*3;
    vector<Point> a(N);
    long long maxval=0; bool exact=true;
    for(auto& row:a)for(auto& x:row){
        double y;assert(cin>>y && abs(y)<=16);
        x=llround(y*(1LL<<bits)); exact=exact && x==y*(1LL<<bits);
        maxval=max(maxval,abs(x));
    }
    // Exact scaled coordinate differences within 1 of integer differences.
    // 24 terms * 4 telescoping products with the other factors bounded by B.
    I B=2*maxval+1;
    // Factor 96 = 3 * 32 before the 48-bit shift so that the
    // unshifted tolerance also fits for inputs up to the allowed 16.
    I tol=exact?0:3*B*B*B;
    tol=bits==36?(tol>>43)+5:tol*32;
    vector<Rule> rules;
    int count=0,ties=0;
    bool rank=false;
    for(int i=0;i<N;i++)for(int j=i+1;j<N;j++)
    for(int k=j+1;k<N;k++)for(int l=k+1;l<N;l++){
        auto h=plane(minusP(a[j],a[i]),minusP(a[k],a[i]),minusP(a[l],a[i]));
        Rule b[2]={};
        ++count;
        for(int q=0;q<N;q++){
            if(q==i||q==j||q==k||q==l)continue;
            Point d=minusP(a[q],a[i]);
            I v=bits==36 ? high(h[0],d[0])+high(h[1],d[1])+high(h[2],d[2])+high(h[3],d[3]) : h[0]*d[0]+h[1]*d[1]+h[2]*d[2]+h[3]*d[3];
            if(v>=-tol && v<=tol){ties++;continue;}
            rank=true;
            if(q<n)b[v<0].drop|=1u<<q;
            else b[v>0].kept|=1ull<<(q-n);
        }
        for(auto r:b)if(cnt(r.drop)<=n-m)rules.push_back(r);
    }
    assert(rank);
    cout<<count<<" planes, "<<ties<<" extra boundary incidences, "<<rules.size()<<" total masks"<<endl;
    // Bucket by retained controls in each arm, without deduplication.
    uint64_t D=(1ull<<n)-1;
    for(int k=n;k>=m;k--){
        vector<Rule> bins[33][33];
        int best=2*n,seen=0;
        for(auto r:rules)if(cnt(r.drop)<=n-k){
            int d=cnt(r.kept&D),t=cnt(r.kept&~D);
            bins[d][t].push_back(r);
            best=min(best,d+t);seen++;
        }
        cout<<k<<" "<<seen<<" "<<2*n-best;
        unsigned long long pairs=0;
        for(int d=0;d<=n;d++)for(int t=0;t<=n;t++)if(!bins[d][t].empty())
        for(int u=d;u<=min(n,n+f-d);u++)for(int v=0;v<=min(n,n+f-t);v++)
        if(!bins[u][v].empty())for(auto x:bins[d][t])for(auto y:bins[u][v]){
            pairs++;
            auto keep=x.kept&y.kept;
            if(cnt(keep&D)<=f && cnt(keep&~D)<=f && cnt(x.drop|y.drop)<=n-k){
                cout<<" possible "<<pairs<<endl;
                return 0;
            }
        }
        cout<<" excluded "<<pairs<<endl;
    }
}
