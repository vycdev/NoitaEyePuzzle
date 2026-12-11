// W445 coverage_fit semantics. Compute both budgets on the same flat input.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <map>
#include <tuple>
#include <cassert>
using namespace std;
using ll=long long;
using Role=array<int,3>;
constexpr int M=84, S=768;
int n, cnt[M], sig[M], edges[M][M], pos[M][S];
struct Result {
    ll menu=0,admit=0;
    int pairs=0,unused=0;
    Role a{-1,-1,-1},b{-1,-1,-1};
    void add(int p,int d,Role x,Role y){
        ++admit;
        if(admit==1 || make_tuple(-p,d,x,y)<make_tuple(-pairs,unused,a,b))
            pairs=p, unused=d, a=x,b=y;
    }
};
// Each count uses one byte. Shift the queried signature by one per field
// before indexing to avoid borrows, including for a zero count.
const int bias=0x010101;
bool near(int diff){
    int a=(diff&255)-1,b=((diff>>8)&255)-1,c=((diff>>16)&255)-1;
    return abs(a)<=1 && abs(b)<=1 && abs(c)<=1 && abs(a)+abs(b)+abs(c)<=2;
}
ll menus(Result *r){
    map<int,ll> hist[4];
    hist[0][bias]=1;
    for(int i=0;i<n;i++){
        hist[1][bias+sig[i]]++;
        for(int j=0;j<i;j++){
            hist[2][bias+sig[i]+sig[j]]++;
            for(int k=0;k<j;k++) hist[3][bias+sig[i]+sig[j]+sig[k]]++;
        }
    }
    ll d[4][2]={}, comparisons=0;
    for(int z=0;z<=3;z++){
        for(auto [s,num]:hist[z]){
            if(z==3) comparisons+=num*(num-1)/2;
            d[z][0]+=num*num;
            for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++)
                if(abs(a)+abs(b)+abs(c)<=2){
                    auto it=hist[z].find(s+a+256*b+65536*c);
                    if(it!=hist[z].end()) d[z][1]+=num*it->second;
                }
        }
        // Remove intersections by size. Shared labels cancel in the difference.
        for(int k=0;k<z;k++){
            ll ways=1;
            for(int j=1;j<=z-k;j++)ways=ways*(n-2*k-j+1)/j;
            for(int t=0;t<2;t++) d[z][t]-=ways*d[k][t];
        }
    }
    for(int t=0;t<2;t++)r[t].menu=d[3][t];
    return comparisons;
}
int collect(Role role,int *p){
    int m=0;
    for(int i:role) for(int j=0;j<cnt[i];j++)p[m++]=pos[i][j];
    sort(p,p+m);
    return m;
}
int longest(int *x,int nx,int *y,int ny){
    int cursor=-1,i=0,total=0;
    for(int j=0;j<ny;j++){
        while(i<nx && (x[i]<=cursor || x[i]<y[j]-4))i++;
        if(i==nx)break;
        if(x[i]<=y[j]-2)cursor=y[j],total++;
    }
    return total;
}
void solve(Result *r){
    int u[S],v[S];
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++){
        Role a{i,j,k};
        int sa=sig[i]+sig[j]+sig[k],na=cnt[i]+cnt[j]+cnt[k];
        int list[M],bad[M],m=0;
        // Incoming edge count bounds how many times a label can be used as B.
        for(int l=0;l<n;l++){
            int waste=max(0,cnt[l]-edges[i][l]-edges[j][l]-edges[k][l]);
            if(waste<=2 && l!=i && l!=j && l!=k)list[m]=l,bad[m++]=waste;
        }
        bool loaded=false;
        for(int h=0;h<m;h++)for(int q=h+1;q<m;q++){
            int w=bad[h]+bad[q];
            if(w>2)continue;
            int x=list[h],y=list[q],base=cnt[x]+cnt[y],s=sig[x]+sig[y];
            for(int f=q+1;f<m;f++){
                int z=list[f],nb=base+cnt[z],waste=w+bad[f];
                if(waste>2 || 2*waste+na-nb>2 || abs(na-nb)>2)continue;
                if(!near(bias+sa-s-sig[z]))continue;
                Role b{x,y,z};
                if(!loaded){collect(a,u);loaded=true;}
                collect(b,v);
                int p=longest(u,na,v,nb),d=na+nb-2*p;
                if(d<=2)r[1].add(p,d,a,b);
                if(d==0)r[0].add(p,0,a,b);
            }
        }
    }
}
int main(){
    int bodies;
    while(cin>>bodies){
        n=0;
        int label[M],idx[M];
        fill(idx,idx+M,-1);
        for(int i=0;i<M;i++)cnt[i]=sig[i]=0,fill(edges[i],edges[i]+M,0);
        for(int h=0;h<bodies;h++){
            int len,t[S];cin>>len;
            assert(len<240 && bodies==3);
            for(int p=0;p<len;p++){
                int x;cin>>x;
                if(idx[x]<0)label[n]=x,idx[x]=n++;
                int i=t[p]=idx[x];
                pos[i][cnt[i]++]=256*h+p;
                sig[i]+=1<<(8*h);
                for(int d=2;d<=4 && d<=p;d++)edges[t[p-d]][i]++;
            }
        }
        Result r[2];
        ll comparisons=menus(r);
        solve(r);
        cout<<comparisons;
        for(auto &res:r){
            cout<<" "<<res.menu<<" "<<res.admit<<" "<<res.pairs<<" "<<res.unused;
            for(auto role:{res.a,res.b}) for(int i:role)cout<<" "<<(i<0?-1:label[i]);
        }
        cout<<endl;
    }
}
