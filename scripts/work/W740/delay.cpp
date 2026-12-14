#include "delay.hpp"
#include <memory>

using Cost=std::array<std::array<int,9>,9>;
using Minima=std::array<Cost,3>;
Data fixed;

int hamilton(const Cost &a){
    int dp[512][9];
    for(auto &row:dp)std::fill_n(row,9,9999);
    for(int i=0;i<9;++i)dp[1<<i][i]=0;
    for(int s=1;s<512;++s)for(int j=0;j<9;++j)if(s>>j&1)
        for(int k=0;k<9;++k)if(!(s>>k&1)){
            int &v=dp[s|1<<k][k];
            v=std::min(v,dp[s][j]+a[j][k]);
        }
    return *std::min_element(dp[511],dp[511]+9);
}

int permutations(const Cost &a){
    std::array<int,9> p{0,1,2,3,4,5,6,7,8};
    int best=9999;
    do{
        int sum=0;
        for(int j=1;j<9&&sum<best;++j)sum+=a[p[j-1]][p[j]];
        best=std::min(best,sum);
    }while(std::next_permutation(p.begin(),p.end()));
    return best;
}

void emit(const Cost &a){
    std::cout<<"[";
    for(int j=0;j<9;++j){
        std::cout<<(j?",[":"[");
        for(int k=0;k<9;++k)std::cout<<(k?",":"")<<a[j][k];
        std::cout<<"]";
    }
    std::cout<<"]";
}

template<class Wire,class Check> void run(bool alt){
    Timer timer;
    Difference cfg;
    Check solve{cfg,timer,0};
    auto wires=std::make_unique<Wire[]>(9);
    auto path=alt?permutations:hamilton;
    auto fname=alt?"generated/work_W740/gap.bin":"generated/work_W740/pair.bin";
    std::ofstream out(fname,std::ios::binary);
    Minima minPair{};
    for(auto &v:minPair)for(int i=0;i<9;++i)for(int j=0;j<9;++j)v[i][j]=(i==j?0:999);
    std::array<std::map<int,int>,3> spans,delays;
    int jobs=0;
    u64 lags=0;
    for(int variant=0;variant<668;++variant){
        Table q,b;
        fixed.tables(variant,q,b);
        for(int f:{1,3}){
            Minima pair{};
            for(int i=0;i<9;++i)
                wires[i].build(fixed.paths[f][i].data()+3,fixed.lens[i]-3,alt?q:b,82);
            for(int i=0;i<9;++i)for(int j=0;j<9;++j)if(i!=j){
                int need=7;
                for(int d=0;need;++d){
                    assert(d<=wires[i].len);
                    int ok=solve.fits(wires[i],wires[j],d,need);
                    ++lags;
                    for(int k=0;k<3;++k)if(ok>>k&1){
                        pair[k][i][j]=d;
                        minPair[k][i][j]=std::min(minPair[k][i][j],d);
                        delays[k][d]++;
                        out.put(char(d));
                    }
                    need&=~ok;
                }
                // Compare every directed minimum in fixed shape order too.
                for(int k=0;k<3;++k)out.put(char(pair[k][i][j]));
            }
            for(int k=0;k<3;++k){
                int lower=path(pair[k]);
                out.put(char(lower%256));out.put(char(lower/256));
                spans[k][lower]++;
            }
            ++jobs;
            if(jobs%100==0)std::cerr<<jobs<<" table/decks "<<timer.used()<<" CPU s\n";
            timer.check();
        }
    }
    assert(jobs==1336&&out);
    std::cout<<"{\"cells\":"<<jobs<<",\"pair_lags\":"<<lags<<",\"visits\":"<<timer.calls
             <<",\"cpu\":"<<timer.used()<<",\"shapes\":[";
    for(int k=0;k<3;++k){
        std::cout<<(k?",":"")<<"{\"relaxed\":"<<path(minPair[k])<<",\"costs\":";
        emit(minPair[k]);
        std::cout<<",\"fixed\":["<<spans[k].begin()->first<<","<<spans[k].rbegin()->first<<"]";
        for(auto item:{std::make_pair("pair_hist",&delays[k]),std::make_pair("span_hist",&spans[k])}){
            std::cout<<",\""<<item.first<<"\":{";
            bool comma=false;
            for(auto &x:*item.second){
                std::cout<<(comma?",":"")<<"\""<<x.first<<"\":"<<x.second;
                comma=true;
            }
            std::cout<<"}";
        }
        std::cout<<"}";
    }
    std::cout<<"]}\n";
}

// Direct tiny control: every pair of 2-digit SD sequences, all reset
// choices, both feedback conventions and all phase offsets. Vary the
// two permutation rows in all 24^2 ways (the other two are identity).
void tiny(){
    Timer timer;
    Difference cfg(4);
    graph::Check a{cfg,timer,0};
    gaps::Check b{cfg,timer,0};
    auto g=std::make_unique<graph::Wire[]>(16);
    auto w=std::make_unique<gaps::Wire[]>(16);
    Table q{},inv{};
    for(int r=0;r<4;++r)std::iota(q[r].begin(),q[r].end(),0);
    int counts[3]{},tables=0,total=0;
    // At each lag enumerate the obtainable *relative* shift masks for
    // both wires by forward letters. Test intersection explicitly.
    do{
        do{
            int tr[16][8][2];
            for(int row=0;row<4;++row)for(int k=0;k<4;++k)inv[row][q[row][k]]=k;
            for(int i=0;i<16;++i){
                Byte word[]={Byte(i/4),Byte(i%4)};
                g[i].build(word,2,inv,4);
                w[i].build(word,2,q,4);
                for(int h=0;h<8;++h){
                    int r=h/2;
                    for(int t=0;t<2;++t){
                        int z=0;
                        while(q[r][z]!=word[t])++z;
                        tr[i][h][t]=z;
                        r=h%2?z:word[t];
                    }
                }
            }
            for(int i=0;i<16;++i)for(int j=0;j<16;++j)for(int d=0;d<=2;++d){
                int brute=0;
                for(int k=0;k<3;++k){
                    auto &C=cfg.form[k].C;
                    for(auto &x:tr[i])for(auto &y:tr[j])if(!(brute>>k&1)){
                        for(int phase=0;phase<4;++phase){
                            bool ok=true;
                            for(int t=0;t+d<2;++t){
                                bool found=false;
                                for(int u:C)for(int v:C)for(int key=0;key<4;++key)
                                    found|=(u+key+phase)%4==x[t+d]&&(v+key)%4==y[t];
                                ok&=found;
                            }
                            if(ok){brute|=1<<k;break;}
                        }
                    }
                    counts[k]+=brute>>k&1;
                }
                assert(a.fits(g[i],g[j],d,7)==brute);
                assert(b.fits(w[i],w[j],d,7)==brute);
                ++total;
            }
            ++tables;
        }while(std::next_permutation(q[1].begin(),q[1].begin()+4));
    }while(std::next_permutation(q[0].begin(),q[0].begin()+4));
    std::cout<<"{\"tables\":"<<tables<<",\"tests_per_shape\":"<<total<<",\"pass\":["
             <<counts[0]<<","<<counts[1]<<","<<counts[2]<<"],\"cpu\":"<<timer.used()<<"}\n";
}

void planted(){
    Timer t;
    std::ifstream in("generated/work_W740/delays.txt");
    Difference cfg;
    graph::Check a{cfg,t,0};gaps::Check b{cfg,t,0};
    auto g=std::make_unique<graph::Wire[]>(2);
    auto w=std::make_unique<gaps::Wire[]>(2);
    int v,k,d,n=0;
    while(in>>v>>k>>d){
        Table q,inv; fixed.tables(v,q,inv);
        for(int p=0;p<2;++p){
            int l,value;
            Panel x;
            in>>l;assert(l<=137);
            for(int i=0;i<l;++i){in>>value;x[i]=value;}
            g[p].build(x.data(),l,inv,82);w[p].build(x.data(),l,q,82);
        }
        int f=a.fits(g[0],g[1],d,7);
        assert(f==b.fits(w[0],w[1],d,7)&&((f>>k)&1));
        n++;
    }
    assert(n==256);
    std::cout<<"{\"plants\":"<<n<<",\"cpu\":"<<t.used()<<"}\n";
}

int main(int argc,char **argv){
    assert(argc==2);
    std::string mode(argv[1]);
    if(mode=="tiny")tiny();
    else if(mode=="plants")planted();
    else if(mode=="graph")run<graph::Wire,graph::Check>(false);
    else if(mode=="gap")run<gaps::Wire,gaps::Check>(true);
    else return 1;
}
