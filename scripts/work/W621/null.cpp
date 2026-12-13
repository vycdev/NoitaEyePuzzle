#define main audit_main
#include "audit_skip.cpp"
#undef main
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int modes;
    while(cin>>modes){
        long long calls=0;
        vector<vector<int>> rows(9);
        for(auto& row:rows){int z;cin>>z;row.resize(z);for(auto& x:row)cin>>x;}
        int hit=-1,tests=0; vector<pair<int,Problem>> later;
        for(int w=0;w<modes;++w){
            Problem a;
            cin>>a.cut>>a.n>>a.t;
            a.g=8;
            a.tok.resize(a.n);a.weight.resize(a.t);
            for(auto& v:a.tok){cin>>v;a.weight[v]++;}
            if(hit>=0)continue;
            for(int p=0;p<9 && hit<0;p++)for(int q=0;q<9 && hit<0;q++)if(p!=q){
                Problem b=a;
                b.row[0]=rows[p];b.row[1]=rows[q];
                State s;s.allow.resize(b.t);s.pos.resize(b.n);
                for(auto& d:s.allow)d.set();
                for(int i=0;i<b.n;i++)for(int j=0;j<b.row[i>=b.cut].size();j++)s.pos[i].set(j);
                tests++;
                // Only the within-word scramble suite defers slower branches.
                // All deferred decisions are resolved unless an earlier yes suffices.
                b.limit=argc>1?400:0;
                try {if(b.solve(s))hit=100*w+10*p+q;}
                catch(int){later.emplace_back(100*w+10*p+q,b);}
                calls+=b.nodes;
            }
        }
        for(auto& [id,b]:later)if(hit<0){
            b.limit=0;b.nodes=0;
            State s;s.allow.resize(b.t);s.pos.resize(b.n);
            for(auto& d:s.allow)d.set();
            for(int i=0;i<b.n;i++)for(int j=0;j<b.row[i>=b.cut].size();j++)s.pos[i].set(j);
            if(b.solve(s))hit=id;
            calls+=b.nodes;
        }
        cout<<hit<<' '<<calls<<' '<<tests<<endl;
    }
}
