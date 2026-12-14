#include "expansion.hpp"
using Words=array<U,3>;
struct Pause {
    int n,a,d;
    Rows panels;
    vector<vector<Words>> positions;
    U evaluated=0,unconditional=0,reserved=0;
    U certs[50]{};
    bool verify;
    void read(int rank,int cap,int length,int size){
        n=rank; a=cap; d=size;
        panels=read_rows(length);
        for(const auto& row:panels){
            assert(row.size()<=192);
            vector<Words> p(n,Words{});
            for(int t=0;t<int(row.size());t++)
                p[row[t]][t/64]|=U(1)<<(t%64);
            positions.push_back(p);
        }
    }
    Graph prune(Bits silent){
        Bits times[192]{};
        for(auto &row:panels){
            int t=0;
            for(int r:row) if(!(bit(r)&silent)) times[t++]|=bit(r);
        }
        Graph g{};
        for(Bits col:times){
            g.live|=col;
            for(Bits v=col;v;v&=v-1) g.closed[first(v)]|=col;
        }
        return g;
    }
    Graph transport(Bits silent){
        Graph g{};
        Bits times[192]{};
        for(int j=0;j<int(panels.size());j++){
            auto &pos=positions[j];
            Words skip{};
            for(Bits v=silent;v;v&=v-1){
                const auto &x=pos[first(v)];
                for(int w=0;w<3;w++) skip[w]|=x[w];
            }
            int earlier=0;
            for(int w=0;w<3;w++){
                int length=panels[j].size();
                int stop=min(64,length-64*w);
                for(int i=0;i<stop;i++){
                    if((skip[w]>>i)&1) continue;
                    int t=64*w+i;
                    int shifted=t-earlier-__builtin_popcountll(skip[w]&((U(1)<<i)-1));
                    int r=panels[j][t];
                    // Insert one observation at a time, patch both directions.
                    g.live|=bit(r);
                    Bits peers=times[shifted];
                    for(;peers;peers&=peers-1) g.closed[first(peers)]|=bit(r);
                    times[shifted]|=bit(r);
                    g.closed[r]|=times[shifted];
                }
                earlier+=__builtin_popcountll(skip[w]);
            }
        }
        return g;
    }
    void visit(int i,int k,Bits silent){
        if(k){
            for(int r=i;r<=n-k;r++) visit(r+1,k-1,silent|bit(verify ? n-1-r : r));
            return;
        }
        if((++evaluated&65535)==0 && double(clock())/CLOCKS_PER_SEC>=1495) exit(7);
        Graph g=verify ? transport(silent) : prune(silent);
        assert(!(g.live&silent));
        int kind=0;
        bool u=verify ? exclude<true>(g,a,kind) : exclude<false>(g,a,kind);
        if(u){ ++unconditional; ++certs[kind]; }
        else if(verify ? exclude<true>(g,a-d,kind) : exclude<false>(g,a-d,kind)) ++reserved;
    }
    void display(){
        cout<<evaluated<<' '<<unconditional<<' '<<reserved;
        for(U c:certs) cout<<' '<<c;
        cout<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    int n,a,m,d;
    while(cin>>n>>a>>m>>d){
        Pause x;
        x.verify=string(argv[1])=="verify";
        x.read(n,a,m,abs(d));
        if(d<0){
            Bits forced=0;
            while(d++<0){int r; cin>>r; forced|=bit(r);}
            x.visit(0,0,forced);
        }else x.visit(0,d,0);
        x.display();
    }
}
