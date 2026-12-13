// Unit Hamming costs on a feedback forest. No backtracking to plaintext.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=vector<int>;
using Matrix=vector<Row>;

int main(){
    int mod,n,k;
    char f;
    string d;
    while(cin>>mod>>n>>f>>d>>k){
        Row pal(k),wire(n),seed(7),parent(n),q(7);
        for(int& i:pal)cin>>i;
        for(int& i:seed)cin>>i;
        for(int& i:wire)cin>>i;
        Matrix sum(n+7,Row(mod)),msg(n,Row(mod,n+1));
        for(int i=0;i<7;i++)q[i]=i;
        vector<Row> children(n+7);
        for(int i=0;i<n;i++){
            int u=q[d[i%4]-'1'];
            parent[i]=u;
            assert(u==i+d[i%4]-'1');
            children[u].push_back(i+7);
            q.erase(q.begin());q.push_back(i+7);
        }
        // Edge label is allowed source, endpoint states are feedback values.
        for(int i=n-1;i>=0;i--){
            for(int u=0;u<mod;u++){
                int& z=msg[i][u];
                for(int x:pal){
                    int y=(x+u)%mod;
                    z=min(z,sum[i+7][f=='x'?x:y]+(wire[i]!=y));
                }
                sum[parent[i]][u]+=z;
            }
        }
        // Independently bound and check attainability for each parent value
        // via subtree recursion using allowed feedback endpoints.
        Row ok(mod);
        for(int x:pal)ok[x]=1;
        Matrix memo(n+7,Row(mod,-1));
        auto verify=[&](auto&& self,int node,int u)->int{
            int& z=memo[node][u];
            if(z>=0)return z;
            z=0;
            for(int v:children[node]){
                int lower=msg[v-7][u];
                bool tight=false;
                for(int h=0;h<mod;h++){
                    int x=f=='y'?(mod+h-u)%mod:h;
                    if(!ok[x])continue;
                    bool miss=(f=='y'?h:(h+u)%mod)!=wire[v-7];
                    int candidate=miss+self(self,v,h);
                    assert(candidate>=lower);
                    tight|=candidate==lower;
                }
                assert(tight);
                z+=lower;
            }
            return z;
        };
        for(int i=7;i<n+7;i++)for(int u=0;u<mod;u++)assert(verify(verify,i,u)==sum[i][u]);
        int literal=0,freecost=0;
        for(int i=0;i<7;i++){
            for(int u=0;u<mod;u++)assert(verify(verify,i,u)==sum[i][u]);
            literal+=sum[i][seed[i]];
            freecost+=*min_element(sum[i].begin(),sum[i].end());
        }
        cout<<literal<<" "<<freecost<<"\n";
    }
}
