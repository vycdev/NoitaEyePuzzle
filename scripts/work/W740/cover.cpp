#include "cover.hpp"
#include <fstream>
#include <string>

bool brute(int n,int limit,const Sets &F) {
    for(unsigned x=0;x<(1u<<n);++x) if(weight(x)==limit) {
        bool ok=true;
        for(Bits p:F) {
            unsigned mask=unsigned(p);
            bool found=false;
            for(int j=0;j<n;++j) {
                found|= !(mask&~x);
                mask=(mask>>1)|((mask&1)<<(n-1));
            }
            if(!found){ok=false;break;}
        }
        if(ok) return true;
    }
    return false;
}

template<class T> void run(bool tests){
    Timer t;
    int tiny=0,yes=0;
    if(tests){
        for(int n=3;n<=6;++n)
            for(int a=1;a<1<<n;++a)for(int b=a;b<1<<n;++b)for(int c=b;c<1<<n;++c)
                for(int l=1;l<=n;++l){
                    Sets f={Bits(a),Bits(b),Bits(c)};
                    bool ok=T(n,l,t).run(f);
                    assert(ok==brute(n,l,f));
                    tiny++; yes+=ok;
                }
    }
    std::ifstream in(tests?"generated/work_W740/covers.txt":"generated/work_W740/copy.txt");
    assert(in);
    int id,m,total=0,passed=0;
    std::vector<u64> counts;
    try {
        while(in>>id>>m) {
            Sets f(m);
            for(auto &p:f){
                int s,j;
                in>>s;
                while(s--){in>>j;assert(0<=j&&j<82);p|=bit(j);}
            }
            assert(in);
            u64 before=t.calls;
            bool ok=T(82,tests?id:30,t).run(f);
            if(tests) assert(ok);
            passed+=ok;
            counts.push_back(t.calls-before);
            total++;
            t.check();
        }
    } catch (Timeout e) {}
    std::cout<<"{\"tiny\":"<<tiny<<",\"tiny_ok\":"<<yes<<",\"cases\":"<<total<<",\"possible\":"<<passed
             <<",\"nodes\":"<<t.calls<<",\"cpu\":"<<t.used()<<",\"calls\":[";
    for(int j=0;j<total;++j) std::cout<<(j?",":"")<<counts[j];
    std::cout<<"]}\n";
}

int main(int argc,char **argv){
    assert(argc==3);
    if(std::string(argv[1])=="join")run<join::Solver>(std::string(argv[2])=="test");
    else run<origins::Solver>(std::string(argv[2])=="test");
}
