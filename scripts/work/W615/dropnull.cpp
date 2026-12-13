#include <numeric>
#define TWO_DROP
#include "threshold.cpp"
#include <tuple>
struct Item {
    Pattern p;
    int h,i,j,priority;
};
static Item menu[3*903];
static Row both[72];
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int full;
    while(cin>>full){
        for(int i=0;i<9;++i)rows[i].load();
        vector<tuple<int,int,int>> pairs;
        for(int u=0;u<9;++u)for(int v=0;v<9;++v)if(u!=v)
            pairs.emplace_back(-rows[u].n-rows[v].n,u,v);
        sort(pairs.begin(),pairs.end());
        int n=0;
        for(int h=0;h<3;++h){
            string s;cin>>s;
            for(int i=0;i<43;++i)for(int j=i+1;j<43;++j){
                string t=s;t.erase(j,1);t.erase(i,1);
                auto& e=menu[n++];e.p.load(t);
                e.h=h;e.i=i;e.j=j;
                e.priority=e.p.k*1000-(s[i]==s[j]?2:0);
                for(int g=1;g<=e.p.k;++g)e.priority-=e.p.sz[g]*e.p.sz[g];
            }
        }
        vector<int> idx(n);iota(idx.begin(),idx.end(),0);
        sort(idx.begin(),idx.end(),[](int a,int b){
            return menu[a].priority>menu[b].priority;
        });
        Engine e;int hits=0,steps=0;
        for(int k=0;k<72;++k){
            auto [len,u,v]=pairs[k];
            auto& r=both[k];
            r.n=-len;
            copy_n(rows[u].w,rows[u].n,r.w);
            copy_n(rows[v].w,rows[v].n,r.w+rows[u].n);
            for(int z=0;z<83;++z)r.next[r.n][z]=r.n,r.count[r.n][z]=0;
            for(int i=r.n-1;i>=0;--i){
                copy_n(r.next[i+1],83,r.next[i]);copy_n(r.count[i+1],83,r.count[i]);
                ++r.count[i][r.w[i]];r.next[i][r.w[i]]=i;
                Bits mask=0;for(int j=i;j<r.n;++j)r.present[i][j]=(mask|=Bits(1)<<r.w[j]);
            }
        }
        // Interleave the most promising omissions over long panels before
        // exhausting all other settings. No order affects existence.
        for(int block=0;block<72 && (!hits||full);block+=8)
            for(int l:idx){
                auto& it=menu[l];
                for(int k=block;k<block+8;++k){
                    ++steps;
                    if(!e.run(it.p,both[k],both[k]))continue;
                    auto [len,u,v]=pairs[k];
                    cout<<u<<" "<<v<<" "<<it.h<<" "<<it.i<<" "<<it.j;
                    for(int i=0;i<41;++i)cout<<" "<<e.slot[i];
                    cout<<'\n';++hits;
                    if(!full)break;
                }
                if(hits&&!full)break;
            }
        cout<<"end "<<steps<<endl;
    }
}
