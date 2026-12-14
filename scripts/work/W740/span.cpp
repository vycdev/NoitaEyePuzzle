#include "span.hpp"
namespace span {
void controls(){
    int tested=0;
    // All 2^12 choices of cheap or costly edges for four ordinary
    // vertices, then 3 vertices each with two classes and 2^12
    // directed tail-dependent departures (vary destination class too).
    for(int n:{3,4})for(int mask=0;mask<4096;++mask){
        Orders w;
        Counts sizes;
        int m=n==3?2:1;
        sizes.fill(m);
        int k=0;
        for(int i=0;i<n;++i)for(int j=0;j<n;++j)if(i!=j){
            w[i][j].assign(m,std::vector<int>(m));
            for(int x=0;x<m;++x,++k)for(int y=0;y<m;++y)
                w[i][j][x][y]=1+(((mask>>k)&1)^y);
        }
        int best=INF;
        std::array<int,4> p{0,1,2,3};
        do{
            for(int a=0;a<(m==1?1:8);++a){
                int sum=0;
                for(int j=1;j<n;++j)
                    sum+=w[p[j-1]][p[j]][(a>>(j-1))&1][(a>>j)&1];
                best=std::min(best,sum);
            }
        }while(std::next_permutation(p.begin(),p.begin()+n));
        assert(subset(w,sizes,n)==best&&orders(w,sizes,n,INF)==best);
        tested++;
    }
    std::cout<<"{\"controls\":"<<tested<<",\"cpu\":"<<timer.used()<<"}\n";
}

void run(bool alt){
    std::ifstream in(alt?"generated/work_W740/gap.bin":"generated/work_W740/pair.bin",std::ios::binary);
    std::vector<Costs> cost[3];
    std::vector<std::pair<int,int>> jobs[3];
    std::array<int,3> cycle{INF,INF,INF};
    for(int id=0;id<1336;++id){
        Byte record[438];
        in.read((char*)record,438);
        assert(in);
        for(int s=0;s<3;++s){
            Costs w{};
            int k=3+s;
            for(int i=0;i<9;++i)for(int j=0;j<9;++j)if(i!=j){
                w[i][j]=record[k];k+=6;
            }
            int v=record[432+2*s]+256*record[433+2*s];
            cost[s].push_back(w);
            jobs[s].push_back({v,id});
            cycle[s]=std::min(cycle[s],circular(w,alt));
        }
    }
    std::cout<<"{\"bounds\":[";
    for(int s=0;s<3;++s){
        int lo=INF,hi=INF,count=0;
        std::sort(jobs[s].begin(),jobs[s].end());
        for(auto [bound,id]:jobs[s]){
            if(bound>=hi)break;
            auto [l,h]=refine(id,s,cost[s][id],alt,
                [=](const Orders &w,const Counts &sizes,const Bank &,int){
                    return alt?orders(w,sizes,9,hi):subset(w,sizes,9);
                });
            assert(l>=bound&&l<=h);
            lo=std::min(lo,l);hi=std::min(hi,h);
            ++count;
            if(count%20==1)std::cerr<<s<<" "<<count<<" "<<lo<<" "<<hi<<" "<<timer.used()<<" CPU s\n";
            timer.check();
        }
        if(s)std::cout<<",";
        std::cout<<"{\"cycle_lower\":"<<cycle[s]<<",\"linear_lower\":"<<lo
                 <<",\"linear_upper\":"<<hi<<",\"refined\":"<<count<<"}";
    }
    std::cout<<"],\"edges_tested\":"<<timer.calls<<",\"cpu\":"<<timer.used()<<"}\n";
}
}
int main(int argc,char **argv){
    assert(argc==2);
    std::string mode(argv[1]);
    if(mode=="tiny")span::controls();
    else span::run(mode=="orders");
}
