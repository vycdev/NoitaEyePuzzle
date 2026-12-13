#define SYNC_RUN
#include "sim.cpp"
struct Group{Vec times,panels,order;};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    setup();
    int width,n;
    cin>>width>>n;
    vector<vector<Group>> parts(n);
    for(auto& part:parts){
        int l;cin>>l;part.resize(l);
        for(auto& g:part){
            for(auto vec:{&g.times,&g.panels}){
                int k;cin>>k;
                vec->resize(k);for(int& x:*vec)cin>>x;
            }
        }
    }
    static int base[9][83][83]={},seen[9][83][83]={};
    for(int j=0;j<9;j++)for(int x:starts[j])++base[j][src[j][x]][src[j][x+1]];
    int show;
    while(cin>>show){
        array<uint32_t,8> seed;
        for(auto& x:seed)cin>>x;
        seed_seq seq(seed.begin(),seed.end());
        R r(seq);
        Packet p=src;
        int worst=0;
        for(auto& part:parts){
            for(int t=1;;++t){
                if(t>100000)throw runtime_error("component cap");
                for(auto& g:part){
                    g.order=g.times;
                    shuffle(g.order.begin(),g.order.end(),r);
                    for(int j:g.panels)for(size_t k=0;k<g.times.size();k++)
                        for(int x=0;x<width;x++)p[j][g.times[k]+x]=src[j][g.order[k]+x];
                }
                bool good=true;
                for(auto& v:p)if(adjacent_find(v.begin(),v.end())!=v.end()){good=false;break;}
                if(good){worst=max(t,worst);break;}
            }
        }
        int changed=0;
        for(int j=0;j<9;j++)for(int x:starts[j])
            changed+=src[j][x]!=p[j][x]||src[j][x+1]!=p[j][x+1];
        int lost=0;
        for(int j=0;j<9;j++)for(int x:starts[j]){
            int a=p[j][x],b=p[j][x+1];
            lost+=(++seen[j][a][b]>base[j][a][b]);
        }
        for(int j=0;j<9;j++)for(int x:starts[j])seen[j][p[j][x]][p[j][x+1]]=0;
        auto s=countTriangles(p,true);
        cout<<s.t<<' '<<s.pooled<<' '<<changed<<' '<<worst;
        cout<<' '<<lost;
        if(show)for(auto& v:p)for(int x:v)cout<<' '<<x;
        cout<<'\n';
    }
}
