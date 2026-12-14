// Received word U differs from W by a legal replacement at (i,v).
// Every alphabetic repair V at distance one from U is at distance
// 0,1,2 from W. Compare direct sphere intersections to inverse search.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
#include <ctime>
using namespace std;
struct Offers {
    long long n=0,checksum=0;
    int peak=-1,j=0,u=0;
    void add(int d,int pos,int rank){
        n++;
        checksum+=(d*137LL+pos)*83+rank;
        if(d>peak){peak=d;j=pos;u=rank;}
    }
    void check(const Offers& o)const{
        assert(n==o.n&&checksum==o.checksum&&peak==o.peak);
    }
};
using Tab=array<array<Offers,83>,136>;
int freq[83];
int a,b,m,n,w[136],X[136],Y[136],rankof[83][83],chart[83][82];
bool legal(int i,int v){
    return v!=w[i] && v!=w[i-1] && (i+1>=n||v!=w[i+1]);
}
int nextx(int i,int prev,int v){
    int j=max(0,i-1-(Y[i-1]+a)%13);
    return Y[i]=(v-(v>prev)+3280-17*i-a-b*Y[j])%82;
}
// Known one- or two-site physical candidate; inverse through its tail.
int finish(int i,int prior,int v,int d){
    for(int t=i;t<n;t++){
        int y=t==i?v:w[t];
        if(y==prior||nextx(t,prior,y)>=m)return -1;
        d+=Y[t]!=X[t];prior=y;
    }
    return d;
}
Tab one,two;
void clean(){
    one={};two={};
    for(int i=1;i<n;i++){
        copy(X,X+i,Y);
        vector<pair<int,int>> changes;
        changes.emplace_back(w[i],0);
        for(int v=0;v<83;v++)if(v!=w[i]&&v!=w[i-1]){
            int d=0,prev=w[i-1];
            for(int j=i;j<n;j++){
                if(j>i){
                    for(int u=0;u<83;u++)if(u!=w[j]&&u!=prev&&(j+1==n||u!=w[j+1])){
                        int errors=finish(j,prev,u,d);
                        if(errors<0||(freq[w[i]]==2&&w[i]==w[j]))continue;
                        // Either intermediate can be illegal even if V is legal.
                        if(legal(i,v))two[i][v].add(errors,j,u);
                        if(legal(j,u))two[j][u].add(errors,i,v);
                    }
                }
                int u=j==i?v:w[j];
                if(u==prev || nextx(j,prev,u)>=m)break;
                d+=Y[j]!=X[j];prev=u;
                if(j==n-1)changes.emplace_back(v,d);
            }
        }
        for(int y=0;y<83;y++)if(legal(i,y)){
            for(auto [u,d]:changes)if(u!=y)one[i][y].add(d,i,u);
        }
    }
}
struct State {
    int t=1,prev=66,d=0;
    array<int,13> bank={};
    int add()const{
        int pos=(t+12)%13;
        return (a+17*t+b*bank[(pos+13-(bank[pos]+a)%13)%13])%82;
    }
    bool take(int v){
        if(v==prev)return false;
        int x=(82+rankof[prev][v]-add())%82;
        if(x>=m)return false;
        d+=x!=X[t];prev=v;bank[t%13]=x;t++;
        return true;
    }
    int rest(){
        while(t<n)if(!take(w[t]))return -1;
        return d;
    }
};
struct Path {State state;int j,u;};
void received(){
    // Cache every possible earlier correction that reaches the changed
    // site, including branches that would double there on the clean suffix.
    vector<Path> before[136];
    State start;
    for(int j=1;j<n;j++){
        int offset=start.add();
        for(int x=0;x<m;x++){
            int u=chart[start.prev][(offset+x)%82];
            if(u==w[j])continue;
            State p=start;
            assert(p.take(u));
            while(p.t<n){
                before[p.t].push_back({p,j,u});
                if(!p.take(w[p.t]))break;
            }
        }
        assert(start.take(w[j])&&start.d==0);
    }
    start=State();
    for(int i=1;i<n;i++){
        for(int v=0;v<83;v++)if(legal(i,v)){
            Offers same,other;
            for(auto &e:before[i]){
                State p=e.state;
                if(freq[w[i]]==2&&w[e.j]==w[i])continue;
                if(p.take(v)&&p.rest()>=0)other.add(p.d,e.j,e.u);
            }
            State q=start;
            for(int j=i;j<n;j++){
                int offset=q.add();
                for(int x=0;x<m;x++){
                    int u=chart[q.prev][(offset+x)%82];
                    if(u==(i==j?v:w[j]))continue;
                    if(i!=j&&w[i]==w[j]&&freq[w[j]]<3)continue;
                    State p=q;
                    assert(p.take(u));
                    if(p.rest()>=0)(i==j?same:other).add(p.d,j,u);
                }
                if(!q.take(j==i?v:w[j]))break;
            }
            same.check(one[i][v]);other.check(two[i][v]);
            int own=q.t==n?q.d:-1;
            cout<<i<<" "<<v<<" "<<own<<" "<<same.n<<" "<<same.peak<<" "<<same.u<<" "
                <<other.n<<" "<<other.peak<<" "<<other.j<<" "<<other.u<<"\n";
        }
        assert(start.take(w[i]));
    }
    cout<<"END\n";
}
int main(int argc,char** argv){
    fill(freq,freq+83,3);
    for(int i=0;i<83;i++)for(int j=0,k=0;j<83;j++)if(i!=j){
        rankof[i][j]=k;chart[i][k++]=j;
    }
    while(cin>>a>>b>>m>>n){
        for(int i=0;i<n;i++)cin>>w[i];
        for(int i=1;i<n;i++)cin>>X[i];
        if(argc>1)for(int &v:freq){cin>>v;assert(v>=2);}
        clean();received();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
