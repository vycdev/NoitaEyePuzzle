#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <stdexcept>

// Independent implementation: per-coefficient generation stamps, not a bitset.
template<int P> void scan(int cap, const std::vector<std::vector<int>>& bodies) {
    std::array<std::array<int,P>,P> product{};
    for(int a=0;a<P;++a) for(int b=0;b<P;++b) product[a][b]=(a*b)%P;
    std::array<int,P> stamp{};
    int generation=0;
    std::cout << "[";
    for(std::size_t bi=0;bi<bodies.size();++bi) {
        if(bi) std::cout << ",";
        const auto& c=bodies[bi];
        std::vector<std::uint64_t> hist(c.size()+1,0);
        std::vector<std::array<int,4>> survivors;
        std::uint64_t accepted=0,rejected=0;
        for(int x=0;x<P;++x) for(int y=0;y<P;++y) for(int z=1;z<P;++z) {
            if(++generation==0) { stamp.fill(0); generation=1; }
            int support=0; bool reject=false;
            for(std::size_t i=3;i<c.size();++i) {
                int q=(c[i]-product[x][c[i-1]]-product[y][c[i-2]]-product[z][c[i-3]])%P;
                if(q<0) q+=P;
                if(stamp[q]!=generation) {
                    stamp[q]=generation;
                    if(++support>cap) { ++rejected; ++hist[i-2]; reject=true; break; }
                }
            }
            if(!reject) {
                ++accepted;
                if(survivors.size()<1024) survivors.push_back({x,y,z,support});
            }
        }
        std::cout << "{\"accepted\":"<<accepted<<",\"rejected\":"<<rejected
                  <<",\"survivors_truncated\":"<<(accepted>1024?"true":"false")
                  <<",\"rejection_prefix_histogram\":[";
        for(std::size_t i=0;i<hist.size();++i) {if(i)std::cout<<",";std::cout<<hist[i];}
        std::cout << "],\"survivors\":[";
        for(std::size_t i=0;i<survivors.size();++i) {
            if(i)std::cout<<","; auto s=survivors[i];
            std::cout<<"["<<s[0]<<","<<s[1]<<","<<s[2]<<","<<s[3]<<"]";
        }
        std::cout << "]}";
    }
    std::cout << "]\n";
}
int main() {
    int p,cap,n;
    if(!(std::cin>>p>>cap>>n)||cap<1||cap>=p||n<1||n>32) return 2;
    std::vector<std::vector<int>> bodies;
    for(int j=0;j<n;++j) {
        int m;if(!(std::cin>>m)||m<4||m>2048)return 2;
        std::vector<int> c(m);
        for(int& x:c)if(!(std::cin>>x)||x<0||x>=p)return 2;
        bodies.push_back(std::move(c));
    }
    switch(p) {case 3:scan<3>(cap,bodies);break;case 5:scan<5>(cap,bodies);break;
               case 7:scan<7>(cap,bodies);break;case 83:scan<83>(cap,bodies);break;default:return 2;}
}
