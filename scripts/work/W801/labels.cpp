// Anonymous label feasibility. Read rank rows and priority positions from stdin.
// The first route intersects rank masks, the second tests clock signatures.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using U = __uint128_t;
using Row = vector<int>;
using Matrix = vector<Row>;
using Cube = vector<vector<vector<U>>>;
constexpr U one=1;
int low(U m) {return uint64_t(m)? __builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));}
struct Bits {
    uint64_t a[3] = {};
    void add(int i){a[i>>6] |= 1ULL<<(i&63);}
    bool contains(const Bits &x)const{
        return !((x.a[0]&~a[0]) | (x.a[1]&~a[1]) | (x.a[2]&~a[2]));
    }
};
struct Event {int p,t,y;};
bool stronger = false;
struct Task {
    int n,m,h;
    Matrix pos,rows;
    vector<vector<Event>> occ;
    vector<Matrix> prev;
    Cube f;
    Task(int size,int panels,int clocks):n(size),m(panels),h(clocks),pos(h,Row(n)),rows(m),
        occ(n),prev(m),f(n,vector<vector<U>>(n,vector<U>(n))) {
        assert(n<=82 && h<=192);
        for(auto& q:pos)for(int &x:q)cin>>x;
        for(int p=0;p<m;p++){
            int len;cin>>len;
            assert(len<=h);
            rows[p].resize(len);
            Row last(n,-1);
            for(int t=0;t<len;t++){
                int y;cin>>y;
                assert(y>=0 && y<n);
                rows[p][t]=y;
                prev[p].push_back(last);
                occ[y].push_back({p,t,y});
                last[y]=t;
            }
        }
        assert(cin);
    }
    // A bit b in after[t][a] means that label b comes strictly after a.
    void forward(){
        vector<vector<U>> after(h,vector<U>(n));
        for(int t=0;t<h;t++)for(int a=0;a<n;a++)for(int b=0;b<n;b++)
            if(pos[t][a]<pos[t][b])after[t][a]|=one<<b;
        for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
            vector<int> left,right;
            for(auto e:occ[x])if(prev[e.p][e.t][x]>=prev[e.p][e.t][y])left.push_back(e.t);
            for(auto e:occ[y])if(prev[e.p][e.t][y]>=prev[e.p][e.t][x])right.push_back(e.t);
            for(int a=0;a<n;a++){
                U ids=((one<<n)-1) ^ (one<<a);
                for(int t:left)ids &= after[t][a];
                for(int t:right)ids &= ~after[t][a];
                f[x][y][a]=ids;
            }
        }
    }
    void independent(){
        // Build required clocks without recency arrays, then test full
        // signatures sampled separately for all ordered label pairs.
        vector<vector<Bits>> before(n,vector<Bits>(n));
        for(int a=0;a<n;a++)for(int b=0;b<n;b++)
            for(int t=0;t<h;t++)if(pos[t][a]<pos[t][b])before[a][b].add(t);
        for(int y=1;y<n;y++)for(int x=0;x<y;x++){
            Bits xy,yx;
            for(const Row& z:rows){
                int last=-1;
                for(int t=0;t<int(z.size());t++){
                    int v=z[t];
                    if(v!=x && v!=y)continue;
                    if(last<0 || last==v)(v==x?xy:yx).add(t);
                    last=v;
                }
            }
            for(int a=0;a<n;a++){
                U ids=0;
                for(int b=0;b<n;b++)
                    if(a!=b && before[a][b].contains(xy) && before[b][a].contains(yx))ids|=one<<b;
                assert(ids==f[x][y][a]);
            }
        }
    }
    bool replay(int x,int y,int z,int a,int b,int c){
        for(const auto& row:rows){
            int last=-1;
            for(int t=0;t<int(row.size());t++){
                int u=row[t];
                if(u!=x && u!=y && u!=z)continue;
                int v=u==x?a:u==y?b:c;
                auto& p=pos[t];
                if((last!=x && p[a]<p[v]) || (last!=y && p[b]<p[v]) || (last!=z && p[c]<p[v]))
                    return false;
                last=u;
            }
        }
        return true;
    }
    bool direct(int x,int y,int z,int a,int b,int c){
        const int group[3]={x,y,z}, ids[3]={a,b,c};
        for(int i=0;i<3;i++)for(auto e:occ[group[i]]){
            int j=(i+1)%3,k=(i+2)%3;
            auto& q=pos[e.t];auto& r=prev[e.p][e.t];
            int hi=(q[ids[j]]<q[ids[i]])+(q[ids[k]]<q[ids[i]]);
            if(hi>1)return false;
            if(hi==1){
                int first=q[ids[j]]<q[ids[k]]?j:k;
                if(r[group[first]]<=max(r[group[i]],r[group[3-i-first]]))return false;
            }
        }
        return true;
    }
    int strict(int x,int y) {
        // At repeated visits a true two-member skip has only one choice.
        // On the ordinary path there is no such exception.
        bool alternating=true;
        vector<int> firstX,firstY;
        for(const auto& row:rows){
            int last=-1;
            for(int t=0;t<int(row.size());t++){
                int v=row[t];
                if(v!=x && v!=y)continue;
                if(v==last)alternating=false;
                if(last<0)(v==x?firstX:firstY).push_back(t);
                last=v;
            }
        }
        int projected=0,direct_check=0;
        for(int a=0;a<n;a++)for(U labels=f[x][y][a];labels;labels&=labels-1){
            int b=low(labels);
            bool o=true,s=alternating;
            for(auto e:occ[x])o &= pos[e.t][a]<pos[e.t][b];
            for(auto e:occ[y])o &= pos[e.t][b]<pos[e.t][a];
            for(int t:firstX)s &= pos[t][a]<pos[t][b];
            for(int t:firstY)s &= pos[t][b]<pos[t][a];
            projected |= o+2*s;
            bool ordinary=true,skip=true;
            for(const auto& row:rows){
                int previous=-1;
                for(int t=0;t<int(row.size());t++)if(row[t]==x || row[t]==y){
                    int win=pos[t][a]<pos[t][b]?x:y;
                    ordinary &= row[t]==win;
                    if(previous==win)win=x+y-win;
                    skip &= row[t]==win;
                    previous=row[t];
                }
                if(!ordinary && !skip)break;
            }
            direct_check |= ordinary+2*skip;
            if(projected==3 && direct_check==3)break;
        }
        assert(projected==direct_check);
        return projected;
    }
    void run(){
        clock_t t0=clock();
        forward();
        clock_t t1=clock();
        independent();
        clock_t t2=clock();
        vector<int> pairs,triples;
        vector<U> edges(n);
        long long paircount=0,joined=0;
        for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
            bool ok=false;
            for(U v:f[x][y])if(v){ok=true;paircount+=__builtin_popcountll(v)+__builtin_popcountll(v>>64);}
            if(ok){
                pairs.push_back(x*n+y);
                edges[x]|=one<<y;
            }
        }
        // Join x-y then z. Independent traversal fixes x-z then y.
        for(int xy:pairs){
            int x=xy/n,y=xy%n;
            for(U zs=edges[x]&edges[y];zs;zs&=zs-1){
                int z=low(zs);
                bool hit=false;
                for(int a=0;a<n && !hit;a++)
                    for(U B=f[x][y][a];B && !hit;B&=B-1){
                        int b=low(B);
                        for(U C=f[x][z][a]&f[y][z][b];C && !hit;C&=C-1){
                            joined++;
                            hit=replay(x,y,z,a,b,low(C));
                        }
                    }
                if(hit)triples.push_back(xy*n+z);
            }
        }
        clock_t t3=clock();
        vector<int> verify;
        for(int z=2;z<n;z++)for(int x=0;x<z-1;x++)if(edges[x]>>z&1)
            for(int y=x+1;y<z;y++){
                if(!(edges[x]>>y&1) || !(edges[y]>>z&1))continue;
                bool hit=false;
                for(int a=n-1;a>=0 && !hit;--a)if(f[x][y][a])
                    for(U C=f[x][z][a];C && !hit;C&=C-1)
                        for(U B=f[x][y][a];B && !hit;B&=B-1)
                            if(f[y][z][low(B)] & (one<<low(C)))
                                hit=direct(x,y,z,a,low(B),low(C));
                if(hit)verify.push_back((x*n+y)*n+z);
            }
        sort(verify.begin(),verify.end());
        assert(verify==triples);
        clock_t t4=clock();
        cout<<double(t1-t0+t3-t2)/CLOCKS_PER_SEC<<" "<<double(t2-t1+t4-t3)/CLOCKS_PER_SEC
            <<" "<<paircount<<" "<<joined<<" "<<pairs.size()<<" "<<triples.size();
        for(int v:pairs)cout<<" "<<v;
        for(int v:triples)cout<<" "<<v;
        if(stronger)for(int e:pairs)cout<<" "<<strict(e/n,e%n);
        cout<<endl;
    }
};
int main(int argc,char**){
    stronger=argc>1;
    int n,m,h;
    while(cin>>n>>m>>h)Task(n,m,h).run();
}
