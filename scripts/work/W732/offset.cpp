// Exclude arbitrary launch offsets by neighborhood size on the common tape.
#include "expansion.hpp"

U power(int a,int k){
    U r=1;
    while(k-->0) r*=a;
    return r;
}
template<bool Verify>
struct Launch {
    int n,m,h,a,from;
    bool distinct;
    Rows panels;
    List d;
    vector<vector<vector<Graph>>> pairwise;
    U checked[10]{},rejected[10]{},by_cert[50]{},unknown=0;
    void read(int ranks,int letters,int len,int span,int start,bool perm){
        n=ranks; a=letters; m=len; h=span; from=start; distinct=perm;
        assert(0<h && h<=9 && m<=9 && from<=m && n<=82);
        if(distinct) assert(h==m-1);
        panels=read_rows(m);
        d.resize(m);
        for(auto &v:panels) assert(v.size()+2*h<256);
        if constexpr(!Verify){
            pairwise.resize(m);
            for(int i=0;i<m;i++){
                pairwise[i].resize(i);
                for(int j=0;j<i;j++){
                    pairwise[i][j].resize(2*h+1);
                    for(int t=0;t<int(panels[i].size());t++){
                        int x=panels[i][t];
                        for(int u=max(0,t-h);u<=min(t+h,int(panels[j].size())-1);u++){
                            int y=panels[j][u];
                            auto &g=pairwise[i][j][h+u-t];
                            g.closed[x]|=bit(y);
                            g.closed[y]|=bit(x);
                        }
                    }
                }
            }
        }
    }
    Graph graph(int len){
        Graph g{};
        if constexpr(Verify){
            Bits clocks[256]{};
            for(int i=0;i<len;i++){
                int k=d[i]+h;
                for(int x:panels[i]) clocks[k++]|=bit(x);
            }
            for(Bits cell:clocks){
                g.live|=cell;
                for(Bits v=cell;v;v&=v-1) g.closed[first(v)]|=cell;
            }
        }else{
            for(int i=0;i<len;i++){
                for(int x:panels[i]) g.live|=bit(x);
                for(int j=0;j<i;j++){
                    auto &p=pairwise[i][j][h+d[i]-d[j]];
                    for(int r=0;r<n;r++) g.closed[r]|=p.closed[r];
                }
            }
            for(int r=0;r<n;r++) g.closed[r]|=bit(r);
        }
        return g;
    }
    U completions(int len,int lo,int hi){
        int r=m-len;
        if(distinct){
            U v=1;
            for(int i=2;i<=r;i++) v*=i;
            return v;
        }
        if constexpr(Verify){
            // Absolute offsets 0..h, minimum zero by the end.
            return power(h+1,r)-(lo==0 ? 0 : power(h,r));
        }
        // d0 fixed, completions split by final minimum. If below lo,
        // at least one of the new offsets must equal that minimum.
        U whole=power(h+1,r);
        return whole+(h-hi+lo)*(whole-power(h,r));
    }
    void visit(int len,int lo,int hi,int used){
        if(len>=from){
            U mass=completions(len,lo,hi);
            if(!mass) return;
            if(((++checked[len])&65535)==0 && double(clock())/CLOCKS_PER_SEC>=1495) exit(7);
            int kind=0;
            if(exclude<Verify>(graph(len),a,kind)){
                rejected[len]+=mass;
                by_cert[kind]+=mass;
                return;
            }
            if(len==m){unknown+=mass;return;}
        }
        int start=(Verify||distinct) ? 0 : hi-h;
        int stop=(Verify||distinct) ? h : lo+h;
        for(int t=start;t<=stop;t++){
            if(distinct && (used>>t&1)) continue;
            d[len]=t;
            visit(len+1,min(lo,t),max(hi,t),distinct?(used|(1<<t)):0);
        }
    }
    void positive(){
        for(int &x:d){cin>>x; assert(0<=x && x<=h);}
        for(int len=from;len<=m;++len){
            int kind=0;
            assert(!exclude<Verify>(graph(len),a,kind));
        }
        cout<<"ok"<<endl;
    }
    void solve(){
        if(Verify || distinct) visit(0,h,0,0);
        else visit(1,0,0,0);
        U expected=distinct ? completions(0,0,0) : power(h+1,m)-power(h,m);
        assert(accumulate(rejected,rejected+10,unknown)==expected);
        cout<<expected<<' '<<unknown;
        for(U x:checked) cout<<' '<<x;
        for(U x:rejected) cout<<' '<<x;
        for(U x:by_cert) cout<<' '<<x;
        cout<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    int n,a,m,h,f,dist;
    while(cin>>n>>a>>m>>h>>f>>dist){
        if(string(argv[1])=="primary"){
            Launch<false> job; job.read(n,a,m,h,f,dist==1); if(dist==2) job.positive(); else job.solve();
        }else{
            Launch<true> job; job.read(n,a,m,h,f,dist==1); if(dist==2) job.positive(); else job.solve();
        }
    }
}
