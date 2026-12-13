#define SYNC_RUN
#include "sim.cpp"
#include <bitset>
struct Edge{int x,y;};
int joined(const Packet& p){
    // Trace by directed order with explicit representative loops.
    array<bitset<83>,83> in{},out{};
    int panels[83][83]={};
    for(int j=0;j<9;j++)for(int t:starts[j]){
        int a=p[j][t],b=p[j][t+1];
        out[a].set(b);in[b].set(a);
        panels[a][b]|=1<<j;
    }
    int total=0;
    for(int a=0;a<83;a++)for(int b=a+1;b<83;b++)if(out[a][b]){
        if((out[b]&in[a]).none())continue;
        for(int c=a+1;c<83;c++)if(out[b][c]&&in[a][c]){
            bool ok=false;
            for(int i=0;i<9&&!ok;i++)if(panels[a][b]>>i&1)
                for(int j=0;j<9&&!ok;j++)if(i!=j&&(panels[b][c]>>j&1))
                    for(int k=0;k<9;k++)if(i!=k&&j!=k&&(panels[c][a]>>k&1))ok=true;
            total+=ok;
        }
    }
    return total;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    setup();
    int start,n;
    cin>>start>>n;cin.get();
    vector<array<uint32_t,8>> seeds(n);
    if(!cin.read(reinterpret_cast<char*>(seeds.data()),n*32))return 1;
    for(int i=0;i<n;++i){
        seed_seq seed(seeds[i].begin(),seeds[i].end());
        R r(seed);
        Packet p;
        sample(p,0,r);
        auto s=countTriangles(p,false);
        if(s.t!=joined(p))throw runtime_error("disagreement");
        if(s.t==15){
            cout<<start+i;
            for(int d:s.loss)cout<<' '<<d;
            for(auto& row:p)for(int x:row)cout<<' '<<x;
            cout<<'\n';
        }
    }
}
