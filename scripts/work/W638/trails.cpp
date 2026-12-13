#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int CAP=2000000;
struct Record {
    array<int,137> hist{};
    int greatest=-1;
    string witness;
    void add(int d,const string& path) {
        ++hist[d];
        if(d>greatest || (d==greatest && path>witness)) greatest=d,witness=path;
    }
};
struct Solver {
    string w,path;
    int original[136],k0[136],edge[83][83]={},nodes=0;
    vector<int> next[83];
    Record table[2][8];
    unsigned char live[137][83]={},ok[30][82]={};
    void prepare() {
        for(int k=0;k<=29;++k)for(int z=0;z<82;++z)for(int a=1;a<=8;++a)
            if(z<k || (k+a<=z && z<29+a))ok[k][z]|=1<<(a-1);
        live[w.size()][w.back()]=255;
        for(int t=int(w.size())-1;t>=25;--t) for(int x=0;x<83;++x)
            for(int y:next[x]) {
                int z=rank(t,x,y);
                for(int a=1;a<=8;++a)if(z<29+a)
                    live[t][x]|=live[t+1][y]&(1<<(a-1));
            }
    }
    int rank(int t,int x,int y) { return (y-(y>x)-17*t+82*30)%82; }
    Solver(const string& body):w(body),path(body) {
        int k=0;
        for(int t=1;t<w.size();++t) {
            int x=w[t-1],y=w[t];
            k0[t]=k;
            original[t]=rank(t,x,y);
            k+=original[t]>=k;
            if(t>=25 && !edge[x][y]++) next[x].push_back(y);
        }
    }
    void save(int mask,bool fixed,int d) {
        assert(path.back()==w.back());
        for(int a=0;a<8;++a) if(mask>>a&1) {
            table[0][a].add(d,path);
            if(fixed) table[1][a].add(d,path);
        }
    }
    void go(int t,int k,int mask,bool fixed,int d) {
        if(++nodes>CAP)return;
        if(t==w.size()) return save(mask,fixed,d);
        int x=path[t-1];
        auto step=[&](int y){
            int z=rank(t,x,y),m=mask&ok[k][z];
            if(t>=24)m&=live[t+1][y];
            if(!m)return;
            bool same=fixed && (original[t]<k0[t]? z<k : z==original[t]);
            path[t]=y;
            if(t>=25)--edge[x][y];
            go(t+1,k+(z>=k),m,same,d+(y!=w[t]));
            if(t>=25)++edge[x][y];
        };
        if(t<25)step(w[t]);
        else for(int y:next[x])if(edge[x][y] && nodes<=CAP)step(y);
    }
    // Independent traversal via the multiset of unused edges and
    // explicit deletion of newly discovered base ranks.
    int pool[82],remaining[83][83]={};
    void audit(int t,int mask,bool same,int d,int k) {
        if(++nodes>CAP)return;
        if(t==w.size()) return save(mask,same,d);
        int x=path[t-1];
        for(int j=t<25?0:int(next[x].size())-1;j>=0;--j) {
            int y=t<25?w[t]:next[x][j];
            if(t>=25 && !remaining[y][x])continue;
            int z=(y-(x<y)+82-(17*t)%82)%82;
            int m=t<24?mask:mask&live[t+1][y];
            int v=0;
            if(z>=k){
                v=pool[z-k];
                for(int a=1;a<=8;++a)
                    if((v+82-a)%82>=29)m&=~(1<<(a-1));
            }
            if(!m)continue;
            bool retain=same && ((original[t]<k0[t] && z<k) ||
                (original[t]>=k0[t] && z>=k && original[t]-k0[t]==z-k));
            if(z>=k) for(int i=z-k;i<81-k;++i)pool[i]=pool[i+1];
            if(t>=25)--remaining[y][x];
            path[t]=y;
            audit(t+1,m,retain,d+(y!=w[t]),k+(z>=k));
            if(t>=25)++remaining[y][x];
            if(z>=k){
                for(int i=81-k;i>z-k;--i)pool[i]=pool[i-1];
                pool[z-k]=v;
            }
            if(nodes>CAP)return;
        }
    }
    void check(){
        for(int j=0;j<82;j++)pool[j]=j;
        for(int j=25;j<w.size();j++)++remaining[w[j]][w[j-1]];
        audit(1,255,true,0,0);
    }
};
int main(){
    int n;
    int panels=0,caps=0;
    while(cin>>n) {
        string w;
        for(int j=0;j<n;++j){int x; cin>>x; w.push_back(x);}
        Solver a(w),b(w);
        a.prepare(); b.prepare();
        a.go(1,0,255,true,0);
        b.check();
        assert(a.nodes==b.nodes);
        cout<<a.nodes<<"\n";
        caps+=a.nodes>CAP;
        if(++panels%180==0)cerr<<panels<<" panels "<<caps<<" caps "<<double(clock())/CLOCKS_PER_SEC<<" cpu"<<endl;
        if(a.nodes>CAP) continue;
        for(int f:{0,1})for(int h=0;h<8;++h) {
            auto &u=a.table[f][h],&v=b.table[f][h];
            assert(u.hist==v.hist && u.witness==v.witness);
            cout<<u.greatest;
            for(int j=0;j<=u.greatest;++j)cout<<" "<<u.hist[j];
            for(int y:u.witness) cout<<" "<<y;
            cout<<"\n";
        }
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
