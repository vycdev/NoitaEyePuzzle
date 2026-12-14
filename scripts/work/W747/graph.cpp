#define GRAPH
#include "tapes.cpp"
#include <numeric>
#include <functional>
using namespace std;
namespace{
struct Literal{int var,value;};
struct Network {
    int m,n;
    const vector<Order>& a;
    vector<vector<int>> edges;
    vector<int> mirror;
    vector<vector<int>> tests;
    long long joined=0;
    int maxNeighbors=0;
    static constexpr int NC=T*4;
    Network(int size,const vector<Order>&orders):m(size),n(orders.size()),a(orders),edges(n),mirror(n),tests(n){
        int freq[NC]={};
        for(int i=0;i<n;i++){
            const Order&z=a[i];
            for(int t=0;t<T;t++){
                Word b=Word(1)<<(t%64);
                if(z.used[t/64]&b){
                    int d=bool(z.low[t/64]&b)+2*bool(z.high[t/64]&b);
                    tests[i].push_back(t*4+d);
                    for(int j=0;j<m;j++)if(j!=d)freq[t*4+j]++;
                }
            }
        }
        // Match every occurrence of an order with the order obtained by
        // negating ordinals. Keep multiplicity, even for empty demands.
        for(int i=0;i<n;){
            int end=i;
            while(end<n&&a[end].pool==a[i].pool)end++;
            for(int j=i;j<end;j++){
                if(mirror[j])continue;
                int k=j;
                for(;k<end;k++)if(!mirror[k]){
                    bool ok=true;
                    for(size_t h=0;h<tests[j].size();h++)
                        if(((tests[j][h]%4)+(tests[k][h]%4))%m){ok=false;break;}
                    if(ok)break;
                }
                assert(k<end);
                mirror[j]=k+1;mirror[k]=j+1;
            }
            i=end;
        }
        for(int &x:mirror)--x;
        for(auto&row:tests)sort(row.begin(),row.end(),[&](int i,int j){return freq[i]>freq[j];});
    }
    void add(int i,int j){
        assert(i<j&&a[i].fits(a[j]));
        if(++joined>180000000)throw runtime_error("memory");
        edges[i].push_back(j);
    }
    void build(){
        // Tile the later endpoints of the upper triangle. Bits mark orders
        // that are silent at a clock or require the same step.
        constexpr int W=64;
        vector<array<Word,W>> index(NC);
        for(int base=0;base<n;base+=64*W){
            int end=min(n,base+64*W),words=(end-base+63)/64;
            for(auto&row:index)row.fill(~Word(0));
            for(int j=base;j<end;j++)for(int x:tests[j]){
                for(int d=0;d<m;d++)if(d!=x%4)index[x/4*4+d][(j-base)/64]&=~(Word(1)<<((j-base)%64));
            }
            for(int i=0;i<end-1;i++){
                if(i>mirror[i])continue;
                const auto &row=tests[i];
                Word buf[W];
                int start=max(0,(i+1-base)/64);
                fill(buf+start,buf+words,~Word(0));
                for(size_t t=0;t<row.size();){
                    if(t+4<=row.size()){
                        auto &b=index[row[t]],&c=index[row[t+1]],&d=index[row[t+2]],&e=index[row[t+3]];
                        for(int w=start;w<words;w++)buf[w]&=b[w]&c[w]&d[w]&e[w];
                        t+=4;
                    }else{
                        auto &b=index[row[t++]];
                        for(int w=start;w<words;w++)buf[w]&=b[w];
                    }
                }
                for(int w=start;w<words;w++)for(Word u=buf[w];u;u&=u-1){
                    int j=base+w*64+__builtin_ctzll(u);
                    if(j<=i||j>=end||(a[i].pool&a[j].pool))continue;
                    add(i,j);
                    if(i!=mirror[i])add(mirror[i],mirror[j]);
                }
            }
            if(double(clock())/CLOCKS_PER_SEC>=1790)throw runtime_error("time");
        }
        for(auto &row:edges){
            sort(row.begin(),row.end());
            assert(adjacent_find(row.begin(),row.end())==row.end());
            maxNeighbors=max(maxNeighbors,int(row.size()));
        }
    }
};
}
#ifndef BOUND
int main(){
    Packet p;
    int m,lines,queries;
    while(cin>>p.n>>m>>lines>>queries){
        assert(!queries);
        clock_t t=clock();
        p.rows.resize(lines);
        for(auto& row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        Enum a(p,m);
        a.enumerate();
        Network g(m,a.cand);
        clock_t prep=clock();
        try{
            g.build();
            cout<<g.n<<" "<<g.joined<<" "<<g.maxNeighbors<<" "<<prep-t<<" "<<clock()-prep<<endl;
        }catch(runtime_error&err){cout<<"CAP "<<err.what()<<" "<<g.joined<<" "<<clock()-t<<endl;}
    }
}
#endif
