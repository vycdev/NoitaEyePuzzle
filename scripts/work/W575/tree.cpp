// Solver-free signed closure. Vertex 2i+1 is the involution mate of vertex 2i.
// Every merge preserves the involution, including the case of fixed points.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <set>
using namespace std;
using State=array<int,300>;
int n;
char rule;
vector<int> t;
vector<pair<int,int>> links;
bool forbidden[150][150];
long long leaves;
set<pair<int,int>> examples;

void unite(State& a,int i,int j) {
    int x=a[i],y=a[j];
    if(x!=y) for(int k=0;k<2*n+2;++k) if(a[k]==y) a[k]=x;
}
void join(State& a,int i,int j) {
    unite(a,i,j);
    unite(a,i^1,j^1);
}
bool odd(int x,int y) {
    for(int k=0;k<n;++k) if(t[k]==x && (k==0 || t[k-1]!=y)) return false;
    return true;
}
bool visit(const State& a,int depth) {
    // Bucket edges by the lesser representative of the two equivalent forms.
    int head[300]={},next[150];
    for(int i=0;i<n;++i) {
        int x=a[2*i],y=a[2*i+2],z=a[2*i+3],w=a[2*i+1];
        int key=rule=='O'?x:min(x,z);
        for(int p=head[key];p;p=next[p-1]) {
            int j=p-1;
            if(forbidden[j][i] && ((x==a[2*j] && y==a[2*j+2]) ||
                    (rule!='O' && z==a[2*j] && w==a[2*j+2]))) {
                ++leaves;
                examples.emplace(j,i);
                return true;
            }
        }
        next[i]=head[key];
        head[key]=i+1;
    }
    if(depth==int(links.size())) return false;
    auto [i,j]=links[depth];
    for(int f=0;f<=(rule!='O');++f) {
        State child=a;
        join(child,2*i,2*(j+f)+f);
        join(child,2*i+2,2*(j+1-f)+f);
        if(!visit(child,depth+1)) return false;
    }
    return true;
}
int main() {
    int m;
    while(cin>>rule>>n>>m) {
        assert(n<149);
        t.resize(n);
        for(int &v:t) cin>>v;
        links.resize(m);
        for(auto &[i,j]:links) {
            cin>>i>>j;
            assert(i>=0 && i<j && j<n && t[i]==t[j]);
        }
        for(int i=0;i<n;++i) for(int j=i+1;j<n;++j)
            forbidden[i][j]=(t[i]!=t[j] && !odd(t[i],t[j]) && !odd(t[j],t[i]));
        State a{};
        for(int i=0;i<2*n+2;++i) a[i]=rule=='S'?i:i/2;
        leaves=0;
        examples.clear();
        bool result=visit(a,0);
        cout<<result<<" "<<leaves;
        for(auto [i,j]:examples) cout<<" "<<i<<" "<<j;
        cout<<endl;
    }
}
