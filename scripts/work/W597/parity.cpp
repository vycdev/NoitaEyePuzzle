#define SYNC_RUN
#include "sim.cpp"
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    setup();
    Packet a[2];
    for(int j=0;j<9;++j)for(int t:starts[j])a[t%2][j].push_back(t);
    int show;
    while(cin>>show){
        array<uint32_t,8> seed;
        for(auto& x:seed)cin>>x;
        seed_seq seq(seed.begin(),seed.end());
        R r(seq);
        Packet p;
        sample(p,0,r);
        for(int i=0;i<2;++i){
            swap(starts,a[i]);
            auto s=countTriangles(p,false);
            cout<<s.t<<' '<<s.u<<' ';
            swap(starts,a[i]);
        }
        if(show)for(auto& v:p)for(int x:v)cout<<x<<' ';
        cout<<'\n';
    }
}
