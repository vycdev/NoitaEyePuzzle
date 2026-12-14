#include "data.hpp"

using Columns=std::array<Bits,55>;
std::map<Columns,Weights> families;
Data data;
void prepare(Timer &timer) {
    u64 total=0;
    for(int v=0;v<668;++v){
        Table q,b;
        data.tables(v,q,b);
        for(int f=0;f<4;++f)for(int mode=0;mode<2;++mode)for(int init=0;init<82;++init){
            Paths z;
            data.zpath(f,mode,init,q,b,z);
            Columns key{};
            for(int c=82;c<137;++c)for(int j=0;j<9;++j)if(data.lens[j]>c)
                key[c-82]|=bit(z[j][c]);
            families[key][f*2+mode]++;
            total++;
        }
        timer.check();
    }
    assert(total==438208);
}

template<class T> void process(std::string task){
    Timer timer;
    if(task=="control"){
        std::ifstream f("generated/work_W740/branch.txt");
        int a,m,n=0;
        while(f>>a>>m){
            Sets sets(m);
            for(auto &s:sets){
                int k,j;f>>k;
                while(k--){f>>j;s|=bit(j);}
            }
            assert(T(82,a,timer).run(sets));
            n++;
        }
        assert(n==32);
        std::cout<<"{\"controls\":"<<n<<",\"calls\":"<<timer.calls<<",\"cpu\":"<<timer.used()<<"}\n";
        return;
    }
    prepare(timer);
    double setup=timer.used();
    Weights pass{},excluded{};
    int n=0,ok=0;
    u64 maxcalls=0;
    int multisets[18]{};
    for(auto &pair:families){
        int count=0;
        for(Bits s:pair.first)count+=weight(s)==9;
        multisets[count]++;
    }
    std::cerr<<families.size()<<" suffixes, "<<setup<<" CPU s prep, size-9 frequencies";
    for(int c:multisets)std::cerr<<" "<<c;
    std::cerr<<std::endl;
    if(task=="plan")return;
    try{
        for(auto &pair:families){
            Sets f(pair.first.begin(),pair.first.end());
            u64 before=timer.calls;
            bool possible=T(82,30,timer).run(f);
            maxcalls=std::max(maxcalls,timer.calls-before);
            auto &target=possible?pass:excluded;
            for(int i=0;i<8;++i)target[i]+=pair.second[i];
            n++;ok+=possible;
            if(n%2000==0)std::cerr<<n<<" checked, "<<ok<<" possible, CPU "<<timer.used()<<std::endl;
            timer.check();
        }
    }catch (Timeout e){}
    auto print=[](Weights v){
        std::cout<<"[";
        for(int i=0;i<8;++i)std::cout<<(i?",":"")<<v[i];
        std::cout<<"]";
    };
    std::cout<<"{\"suffixes\":"<<families.size()<<",\"checked\":"<<n<<",\"possible\":"<<ok
             <<",\"feasible_cells\":";
    print(pass);
    std::cout<<",\"excluded_cells\":";
    print(excluded);
    std::cout<<",\"calls\":"<<timer.calls<<",\"max_calls\":"<<maxcalls<<",\"cpu\":"<<timer.used()
             <<",\"setup\":"<<setup<<"}\n";
}

int main(int argc,char **argv){
    assert(argc==3);
    if(std::string(argv[1])=="join") process<join::Solver>(argv[2]);
    else process<origins::Solver>(argv[2]);
}
