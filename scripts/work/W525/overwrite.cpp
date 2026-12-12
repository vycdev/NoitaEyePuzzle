// Count uniform R placements matching ordered W special-site contexts.
// One input block per mask, total, and alphabet. Standard streams only.
#include <iostream>
#include <cassert>
#include <string>
#include <vector>
#include <array>
#include <map>
#include <algorithm>
using namespace std;
using Count=unsigned long long;
struct Node {
    int parent,l,r,len;
    char left,right;
    Count sum;
    array<Count,140> through;
};
int main(){
    int n,m,k;
    while(cin>>n>>m>>k){
        assert(n<=136);
        vector<Node> nodes(1);
        nodes[0].through.fill(1);
        map<array<int,6>,int> edges;
        vector<int> idx;
        for(int i=0;i<k;i++){
            int b,par=0;cin>>b;
            while(b--){
                int l,r,s;char a,c;
                cin>>l>>r>>s>>a>>c;
                array<int,6> key={par,l,r,s,a,c};
                auto q=edges.emplace(key,nodes.size());
                if(q.second)nodes.push_back({par,l,r,s,a,c,0,{}});
                par=q.first->second;
            }
            idx.push_back(par);
        }
        for(int i=0;i<m;i++){
            string row;cin>>row;
            assert(row.size()==size_t(n));
            nodes[0].sum++;
            for(size_t t=1;t<nodes.size();t++){
                Node& x=nodes[t];
                auto& prev=nodes[x.parent].through;
                Count acc=0;
                // Index j counts configurations with last exclusive end <= j-1.
                for(int start=x.l;start+x.len<=x.r;start++){
                    int end=start+x.len;
                    if((start==x.l?'_':row[start-1])==x.left &&
                       (end==x.r?'_':row[end])==x.right)acc+=prev[start];
                    x.through[end+1]=acc;
                }
                fill(x.through.begin()+x.r+2,x.through.begin()+n+2,acc);
                x.sum+=acc;
            }
        }
        for(auto id:idx)cout<<nodes[id].sum<<" ";
        cout<<"\n"<<flush;
    }
}
