// Simultaneously check all possible source starts with two bit sets.
#include <cstdint>
#include <iostream>
#include <algorithm>
#include <cassert>
#include <vector>
#include <set>
using namespace std;
using Bits = unsigned __int128;
struct Edge { int a,b,z; };
constexpr int N=140;
int n;
bool prefix[N][83],suffix[N][83];
vector<Edge> edges[N];
Bits low[2],high[41];

bool possible(int d,int t,int l,int base){
    int a=t+min(0,d),b=t+max(0,d)+l;
    Bits x[83],y[83];
    Bits valid=(Bits(1)<<min(80,n-l-base))-1;
    for(int j=0;j<83;j++) x[j]=prefix[a-1][j]?valid:0;
    for(int i=a;i<b;i++){
        fill(y,y+83,0);
        Bits any=0;
        for(auto e:edges[i]){
            Bits mask=x[e.a];
            if(!mask)continue;
            int k=i-t;
            if(0<=k && k<l)mask &= high[e.z/2]>>k;
            if(d<=k && k<d+l)mask &= low[e.z%2]>>(k-d);
            y[e.b]|=mask;
            any|=mask;
        }
        if(!any)return false;
        copy(y,y+83,x);
    }
    for(int j=0;j<83;j++)if(suffix[b-1][j] && x[j])return true;
    return false;
}

int main(){
    int b[N],p[N];
    cin>>n;
    for(int i=0;i<n;i++)cin>>b[i];
    for(int i=0;i<n;i++)cin>>p[i];
    set<pair<int,int>> pairs;
    for(int i=25;i<n;i++)pairs.insert({b[i-1],b[i]});
    for(int i=25;i<n;i++)for(auto [a,z]:pairs)
        edges[i].push_back({a,z,(z-(z>a)+82*30-17*i)%82});
    prefix[24][b[24]]=true;
    suffix[n-1][b[n-1]]=true;
    for(int i=25;i<n;i++)for(auto e:edges[i])prefix[i][e.b]|=prefix[i-1][e.a];
    for(int i=n-1;i>=25;i--)for(auto e:edges[i])suffix[i-1][e.a]|=suffix[i][e.b];
    int best[16][16]={};
    for(int base=1;base<n;base+=80){
        // Need extra letters beyond the start bits. Search up to 48 per pass.
        fill(low,low+2,0);
        fill(high,high+41,0);
        for(int j=base;j<min(n,base+128);j++){
            low[p[j]%2]|=Bits(1)<<(j-base);
            high[p[j]/2]|=Bits(1)<<(j-base);
        }
        for(int d=-15;d<=15;d++)for(int t=25+max(0,-d);t<n-max(0,d);t++){
            int first=max(0,-d),last=min({15,15-d,t-25});
            int lo=0,hi=min({48,n-base,n-15-t+last});
            while(lo<hi){
                int mid=(lo+hi+1)/2;
                if(possible(d,t,mid,base))lo=mid;
                else hi=mid-1;
            }
            for(int v=first;v<=last;v++)best[v+d][v]=max(best[v+d][v],min(lo,n-15-t+v));
        }
    }
    for(auto &row:best)for(int z:row)cout<<z<<" ";
}
