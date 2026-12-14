// Enumerate the wire segments forced by 23 consecutive alphabetic pairs.
// First two edges set the incoming carry for an interior segment.
#include <cassert>
#include <ctime>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
constexpr int N=83;
int pos[N][N];
struct Search{
    int n,id,cut,a,b,k,L,R,need;
    int count[N][N]{},path[140],z[140];
    bool back;
    vector<int> adj[N];
    long long visits=0;
    bool ok(int t){
        int u=t==1?0:z[t-2],v=t==1?0:z[t-1],r=z[t],s=z[t+1];
        if(back) return ((1+a*b)*r-a*s-u+820)%82<29 && (s-b*r-v+820)%82<29;
        int w=(s+656-b*r)%82;
        return (w-v+82)%82<29 && (r-a*w-u+820)%82<29;
    }
    void visit(int p){
        if((++visits&1048575)==0 && clock()>900.0*CLOCKS_PER_SEC) exit(2);
        if(p==(back?L:R)){
            if(L==24 && path[24]!=cut) return;
            cout<<id<<" "<<a<<" "<<b<<" "<<k;
            for(int j=L;j<=R;j++) cout<<" "<<path[j];
            cout<<"\n";
            return;
        }
        int val=path[p];
        for(int next:adj[val]){
            int& avail=count[val][next];
            if(avail==0) continue;
            if(back){
                path[p-1]=next;
                z[p]=(pos[next][val]+82*30-17*p)%82;
                if(p%2 && ((p+2<=R && !ok(p+2)) || (p==25 && k<=25 && !ok(p)))) continue;
            }else{
                path[p+1]=next;
                z[p+1]=(next-(next>val)+82*30-17*(p+1))%82;
                if(p%2 && p>=k && !ok(p)) continue;
            }
            --avail;
            visit(p+(back?-1:1));
            ++avail;
        }
    }
    void run(const vector<int>& row){
        n=row.size(); cut=row[24];
        for(int i=25;i<n;i++){
            int u=row[i-1],v=row[i];
            if(back) swap(u,v);
            if(!count[u][v]++) adj[u].push_back(v);
        }
        for(int i=1;i<=24;i++) z[i]=(pos[row[i-1]][row[i]]+82*30-17*i)%82;
        for(a=1;a<=8;a++)for(b=1;b<=8;b++)
        for(k=1;k+45<n;k+=2){
            bool valid=true;
            for(int j=k;j<=23;j+=2) if(!ok(j)) valid=false;
            if(!valid) continue;
            L=max(24,k-3); R=k+45;
            if(!back && L==24){
                path[L]=cut; visit(L);
            }else for(int v=0;v<N;v++) if(!adj[v].empty()){
                int start=back?R:L;
                path[start]=v; visit(start);
            }
        }
    }
};
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    for(int p=0;p<N;p++){
        int i=0;
        for(int z=0;z<N;z++) if(z!=p) pos[p][z]=i++;
    }
    long long nodes=0;
    int id,n;
    while(cin>>id>>n){
        vector<int> row(n);
        for(auto& x:row) cin>>x;
        Search s;
        s.back=argc>1; s.id=id;
        s.run(row);
        nodes+=s.visits;
        if(clock()>900.0*CLOCKS_PER_SEC) return 2;
    }
    cout<<"stats "<<nodes<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
