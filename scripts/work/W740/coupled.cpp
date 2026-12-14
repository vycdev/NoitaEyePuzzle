#include "coupled.hpp"
#include <memory>
#include <set>
using namespace coupled;

Data packet;
void small(){
    Timer timer;
    int total=0,passed=0;
    Table q{},inv{};
    int n=3;
    Code code={0,2};
    for(int r=0;r<n;++r)std::iota(q[r].begin(),q[r].end(),0);
    for(int it=0;it<216;++it){
        for(int r=0;r<n;++r)for(int j=0;j<n;++j)inv[r][q[r][j]]=j;
        Reach test(n,inv,code);
        Replay check(n,q,code);
        for(int law=0;law<9;++law){
            std::set<int> prefix,complete;
            // Directly enumerate every pair of two-letter inputs,
            // both key digits, and the initial row.
            for(int r=0;r<n;++r)for(int k=0;k<n;++k)for(int l=0;l<n;++l)
                for(int w=0;w<16;++w){
                    int first=0,last=0;
                    for(int i:{0,2}){
                        int j=(w>>i)&1;
                        int z=(code[j]+k)%n,y=q[r][z];
                        int a[]={y+k,z+k,y-k,z-k,y+l,z+l,y-l,z-l,j};
                        int out=q[(a[law]+n)%n][(code[(w>>(i+1))&1]+l)%n];
                        first=n*first+y;last=n*last+out;
                    }
                    prefix.insert(first);
                    complete.insert(first*9+last);
                }
            for(int i=0;i<81;++i){
                Input in;
                in.panels=2;in.begin=1;in.end=3;in.stop.fill(3);
                in.y[0][1]=i/27;in.y[1][1]=i/9%3;
                in.y[0][2]=i/3%3;in.y[1][2]=i%3;
                int expected=!prefix.count(i/9)?1:complete.count(i)?0:2;
                assert(test.run(in,{law},timer).empty==expected);
                assert(check.run(in,{law},timer).empty==expected);
                total++;passed+=!expected;
            }
        }
        for(int r=0;r<n;++r)
            if(std::next_permutation(q[r].begin(),q[r].begin()+n))break;
    }
    std::cout<<"{\"tiny\":"<<total<<",\"possible\":"<<passed<<",\"cpu\":"<<timer.used()<<"}\n";
}

void plants(){
    auto codes=shapes();
    Timer timer;
    std::ifstream in("generated/work_W740/feedback.txt");
    int v,s,h,n=0;
    while(in>>v>>s>>h){
        Table q,b;packet.tables(v,q,b);
        Input x;
        x.end=0;
        for(int i=0;i<9;++i){
            in>>x.stop[i];x.end=std::max(x.end,x.stop[i]);
            for(int t=x.begin;t<x.stop[i];++t){
                int y;in>>y;assert(in&&y<82);x.y[i][t]=y;
            }
        }
        auto code=codes[s%3];
        if(s==3)code.resize(27);
        assert(Reach(82,b,code).run(x,{h},timer).empty==0);
        assert(Replay(82,q,code).run(x,{h},timer).empty==0);
        ++n;
    }
    assert(n==144);
    std::cout<<"{\"planted\":"<<n<<",\"cpu\":"<<timer.used()<<"}\n";
}

template<class T> void run(bool replay){
    Timer timer;
    int finished=0,ok=0,capped=0;
    u64 calls=0;
    auto codes=shapes();
    std::map<int,int> hist[3][9];
    int maxsize[3][9]{};
    std::ofstream out(replay?"generated/work_W740/walk.bin":"generated/work_W740/reach.bin",
                      std::ios::binary);
    try {
        for(int v=0;v<668;++v){
            Table q,b;packet.tables(v,q,b);
            for(int s=0;s<3;++s){
                auto program=std::make_unique<T>(82,replay?q:b,codes[s]);
                for(int f:{1,3}){
                    Input x;
                    std::copy_n(packet.lens,9,x.stop.begin());
                    x.y=packet.paths[f];
                    for(int h=0;h<(s?9:8);++h){
                        Record result=program->run(x,{h},timer);
                        maxsize[s][h]=std::max(maxsize[s][h],result.peak);
                        ++hist[s][h][result.empty];
                        out.put(char(result.empty));
                        if(result.empty>0){
                            for(int j=0;j<8;++j)out.put(char(result.visits>>(j*8)));
                            for(int j=0;j<4;++j)out.put(char(result.peak>>(j*8)));
                        }
                        calls+=result.visits;
                        ok+=!result.empty;capped+=result.empty<0;finished++;
                        timer.check();
                    }
                }
            }
            if(v%50==0)std::cerr<<v+1<<" banks, "<<finished<<" settings, "<<ok<<" possible, "
                               <<capped<<" capped, "<<timer.used()<<" CPU s\n";
        }
    }catch(Timeout e){}
    assert(out);
    std::cout<<"{\"finished\":"<<finished<<",\"capped\":"<<capped<<",\"possible\":"<<ok
             <<",\"states\":"<<calls<<",\"cpu\":"<<timer.used()<<",\"strata\":[";
    bool sep=false;
    for(int s=0;s<3;++s)for(int h=0;h<(s?9:8);++h){
        std::cout<<(sep?",":"")<<"{\"shape\":"<<s<<",\"law\":"<<h<<",\"peak\":"<<maxsize[s][h]
                 <<",\"first_empty\":{";
        bool comma=false;
        for(auto p:hist[s][h]){
            std::cout<<(comma?",":"")<<"\""<<p.first<<"\":"<<p.second;
            comma=true;
        }
        std::cout<<"}}";
        sep=true;
    }
    std::cout<<"]}\n";
}

int main(int argc,char **argv){
    assert(argc==2);
    std::string mode(argv[1]);
    if(mode=="tiny")small();
    else if(mode=="plants")plants();
    else if(mode=="reach")run<Reach>(false);
    else if(mode=="walk")run<Replay>(true);
    else return 1;
}
