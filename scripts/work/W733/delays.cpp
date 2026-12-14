// Two arbitrary tap delays. A uses differences, B treats all streams symmetrically.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <tuple>
using namespace std;
using bits = __uint128_t;
using count_t = long long;
constexpr int MAXT=180, MAXP=9;
struct Input {
    int m,h,n,f;
    int y[MAXP][MAXT];
    bool in[83];
    bool read(){
        int k;
        if(!(cin>>m>>h>>n>>f>>k)) return false;
        assert(1<m&&m<=82&&n<=MAXP&&0<=f&&f<h&&h<=MAXT);
        fill(in,in+m,false);
        for(int i=0,x;i<k;i++){cin>>x; in[x]=true;}
        for(int i=0;i<n;i++){
            int l;cin>>l; assert(l<=h && (i!=0 || l==h));
            for(int t=0;t<h;t++){
                y[i][t]=-1;
                if(t<l) cin>>y[i][t];
                if(t<f) assert(y[i][t]<0 || y[i][t]==y[0][t]);
            }
        }
        return true;
    }
};
struct Tally{
    vector<count_t> hist, primary;
    vector<array<int,4>> good;
    count_t nodes=0;
    int h;
    Tally(int h):hist(h+1),primary(h+1),h(h){}
    void add(int i,int a,int j,int b,int stop){
        nodes++;
        hist[stop]++;
        if(i>0&&i<=2&&j<=2) primary[stop]++;
        if(stop==h) good.push_back({i,a,j,b});
    }
    void emit(){
        for(auto &v:{hist,primary}) for(auto x:v) cout<<x<<' ';
        sort(good.begin(),good.end());
        cout<<nodes<<' '<<good.size();
        for(auto &s:good) for(int x:s) cout<<' '<<x;
        cout<<'\n';
    }
};

struct Relative {
    const Input& r;
    bits ok[82];
    int dy[MAXT][MAXP],d[MAXT][MAXP]={};
    int num[MAXT];
    Relative(const Input& r):r(r){
        for(int v=0;v<r.m;v++){
            ok[v]=0;
            for(int x=0;x<r.m;x++) if(r.in[x]&&r.in[(x+v)%r.m]) ok[v]|=bits(1)<<x;
        }
        for(int t=0;t<r.h;t++){
            num[t]=0;
            for(int k=1;k<r.n;k++) if(r.y[k][t]>=0){
                num[t]=k;
                dy[t][k]=r.y[k][t]-r.y[0][t]+2*r.m*r.m;
            }else dy[t][k]=-1;
        }
    }
    int check(int start,int i,int a,int j,int b){
        for(int t=start;t<r.h;t++){
            bits live=ok[0];
            for(int p=1;p<=num[t];p++) if(dy[t][p]>=0){
                int z=dy[t][p];
                if(a && t>=i+r.f) z-=a*d[t-i][p];
                if(b && t>=j+r.f) z-=b*d[t-j][p];
                d[t][p]=z%r.m;
                live &= ok[d[t][p]];
                if(!live) return t;
            }
        }
        return r.h;
    }
    void solve(Tally& o){
        const int L=r.h-1-r.f,q=r.m-1;
        int z=check(r.f,0,0,0,0);
        o.add(0,0,0,0,z);
        // d is reused only BEFORE the new first effect. Work in descending delay order.
        for(int i=L;i>=1;i--){
            if(i+r.f>z){
                o.hist[z]+=q*(1LL+q*(L-i));
                if(i<=2) o.primary[z]+=q*(1LL+q*(2-i));
                continue;
            }
            for(int a=1;a<=q;a++){
                int k=check(i+r.f,i,a,0,0);
                o.add(i,a,0,0,k);
                int maxj=min(k-r.f,L);
                o.hist[k]+=(L-maxj)*q;
                if(i==1 && maxj<2) o.primary[k]+=q;
                for(int j=maxj;j>i;j--) for(int b=1;b<=q;b++)
                    o.add(i,a,j,b,check(j+r.f,i,a,j,b));
            }
        }
    }
};

struct Absolute {
    const Input& r;
    bits shift[82];
    int z[MAXP][MAXT];
    Absolute(const Input& r):r(r){
        for(int y=0;y<r.m;y++){
            shift[y]=0;
            for(int x=0;x<r.m;x++) if(r.in[x]) shift[y]|=bits(1)<<((x-y+r.m)%r.m);
        }
    }
    int eval(int i,int a,int j,int b){
        // Causally invert all observed ranks under zero key, then try simultaneous shifts.
        for(int t=0;t<r.h;t++){
            bits common=~bits(0);
            for(int p=r.n-1;p>=0;p--) if(r.y[p][t]>=0){
                int u=r.y[p][t];
                if(i&&t>=i) u+=(r.m-a)*z[p][t-i];
                if(j&&t>=j) u+=(r.m-b)*z[p][t-j];
                z[p][t]=u%r.m;
                common &= shift[z[p][t]];
                if(!common) return t;
            }
        }
        return r.h;
    }
    void solve(Tally& o){
        // Enumerate by LAST delay. Reuse earlier outcomes only for delayed failures.
        int L=r.h-r.f, Z=eval(0,0,0,0);
        o.add(0,0,0,0,Z);
        vector<vector<int>> before(L,vector<int>(r.m,Z));
        for(int j=1;j<L;j++){
            for(int b=1;b<r.m;b++){
                int s=(Z<j+r.f)?Z:eval(j,b,0,0);
                before[j][b]=s;
                o.add(j,b,0,0,s);
            }
            for(int i=1;i<j;i++) for(int a=1;a<r.m;a++){
                int s=before[i][a];
                if(s<j+r.f){
                    o.hist[s]+=r.m-1;
                    if(j<=2) o.primary[s]+=r.m-1;
                }else for(int b=1;b<r.m;b++) o.add(i,a,j,b,eval(i,a,j,b));
            }
        }
    }
};

int main(int argc,char** argv){
    assert(argc==2);
    ios::sync_with_stdio(false); cin.tie(nullptr);
    Input r;
    while(r.read()){
        Tally o(r.h);
        if(argv[1][0]=='A') Relative(r).solve(o);
        else Absolute(r).solve(o);
        o.emit();
    }
}
