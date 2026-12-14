#include "base.hpp"
// Derive edges by walking in from a word break, then count back to
// the beginning of each equal run for the flag.
V replay(const Run &u,int a,const V &v){
    V t;
    for(int j=0;j<int(u.c.size());j++){
        int k=j;
        if(a%2)while(!u.br[k+1])k++;
        else while(!u.br[k])k--;
        int e=a<2?u.c[k]:v[u.c[k]];
        int x=u.c[j]*32+e;
        int i=j;
        while(i && t[i-1]/2==x)i--;
        t.push_back(2*x+(j-i)%2);
    }
    return t;
}
int explicit_map(const int *t,const V &y){
    static int from[2048],to[83],seen[2048],used[83],tag=0;
    ++tag;
    for(int j=0;j<int(y.size());j++){
        int x=t[j],z=y[j];
        if((seen[x]==tag && from[x]!=z)||(used[z]==tag && to[z]!=x))return j;
        seen[x]=used[z]=tag;from[x]=z;to[z]=x;
    }
    return y.size();
}
void pairs(const int *t,const V &y,int m){
    assert(explicit_map(t,y)==m);
    int end=min(m+1,int(y.size()));
    for(int j=0;j<end;j++){
        bool ok=true;
        for(int i=0;i<j;i++)if((t[i]==t[j])!=(y[i]==y[j]))ok=false;
        assert(ok==(j<m));
        assert((find(t,t+j,t[j])-t==find(y.begin(),y.begin()+j,y[j])-y.begin())==(j<m));
    }
}
struct Stat {
    int windows=0,hits=0,best=-1;
    vector<pair<int,int>> starts;
    void add(int r,int s,int n,int m){
        windows++;hits+=(m==n);
        if(m>best){best=m;starts.clear();}
        if(m==best)starts.emplace_back(r,s);
    }
};
int main(){
    auto start=Clock::now();
    load();
    ofstream out("results/work/W639/screen.tsv"),test("results/work/W639/plants.tsv");
    out<<"lang arm panel aligned windows hits best ties runo:offset...\n";
    test<<"lang arm id runo offset length incoming leftBreak rightBreak change\n";
    for(auto &b:books)for(int a=0;a<4;a++){
        Stat stats[9][2];
        vector<V> alt;
        int controls=0;
        for(int r=0;r<50;r++){
            Run u(b.runs[r]);
            V t=u.tokens(u.edge(a,b.vowel)),d=prevdist(t);
            alt.push_back(replay(u,a,b.vowel));
            auto &z=alt.back();
            for(int x=0;x<int(t.size());x++)
                assert(z[x]==2*((t[x]/2%32)*32+t[x]/64)+t[x]%2);
            for(int k=0;k<24;k++){
                auto &p=b.plants[a][k];
                if(p.r!=r)continue;
                controls++;
                for(int bad=0;bad<2;bad++){
                    V y=p.y;
                    if(bad)y[p.p]=p.x;
                    int m=match(d.data()+p.s,prevdist(y));
                    assert(m==(bad?p.p:p.n));pairs(z.data()+p.s,y,m);
                }
                test<<b.lang<<" "<<arms[a]<<" "<<k<<" "<<r+1<<" "<<p.s<<" "<<p.n<<" "
                    <<t[p.s]%2<<" "<<u.br[p.s]<<" "<<u.br[p.s+p.n]<<" "<<p.p<<"\n";
            }
            for(int i=0;i<9;i++){
                V q=prevdist(panel[i]);int n=q.size();
                for(int s=0;s+n<=int(t.size());s++){
                    int m=match(d.data()+s,q);
                    assert(explicit_map(z.data()+s,panel[i])==m);
                    stats[i][0].add(r,s,n,m);
                    if(u.br[s]&&u.br[s+n])stats[i][1].add(r,s,n,m);
                }
            }
        }
        assert(controls==24);
        for(int i=0;i<9;i++)for(int j=0;j<2;j++){
            auto &h=stats[i][j];
            out<<b.lang<<" "<<arms[a]<<" "<<names[i]<<" "<<j<<" "<<h.windows<<" "<<h.hits
               <<" "<<h.best<<" "<<h.starts.size();
            for(auto [r,s]:h.starts){
                pairs(alt[r].data()+s,panel[i],h.best);
                out<<" "<<r+1<<":"<<s;
            }
            out<<"\n";
        }
    }
    cout<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
}
