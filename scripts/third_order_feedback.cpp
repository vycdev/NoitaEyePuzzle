#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

// Exhaustive necessary support test; no files or randomness in this kernel.
template<int P> void screen(int cap, const std::vector<std::vector<int>>& bodies) {
    std::array<std::array<int, P>, P> mul{};
    for (int a=0; a<P; ++a) for (int b=0; b<P; ++b) mul[a][b]=a*b%P;
    std::cout << "[";
    bool first_body=true;
    for (const auto& c:bodies) {
        std::vector<std::uint64_t> histogram(c.size()+1,0);
        std::uint64_t accepted=0, rejected=0;
        std::vector<std::array<int,4>> survivors;
        for(int b1=0;b1<P;++b1) for(int b2=0;b2<P;++b2) for(int b3=1;b3<P;++b3) {
            std::uint64_t lo=0,hi=0;
            int count=0;
            bool failed=false;
            for(std::size_t i=3;i<c.size();++i) {
                int q=(c[i]+3*P-mul[b1][c[i-1]]-mul[b2][c[i-2]]-mul[b3][c[i-3]])%P;
                auto& word=q<64?lo:hi;
                const std::uint64_t bit=std::uint64_t(1)<<(q<64?q:q-64);
                if(!(word&bit)) {word|=bit;++count;}
                if(count>cap) {++rejected;++histogram[i-2];failed=true;break;}
            }
            if(!failed) {
                ++accepted;
                if(survivors.size()<1024) survivors.push_back({b1,b2,b3,count});
            }
        }
        if(!first_body) std::cout << ",";
        first_body=false;
        std::cout << "{\"accepted\":"<<accepted<<",\"rejected\":"<<rejected
                  <<",\"survivors_truncated\":"<<(accepted>1024?"true":"false")
                  <<",\"rejection_prefix_histogram\":[";
        for(std::size_t i=0;i<histogram.size();++i) {
            if(i)std::cout<<",";
            std::cout<<histogram[i];
        }
        std::cout<<"],\"survivors\":[";
        for(std::size_t i=0;i<survivors.size();++i) {
            if(i)std::cout<<",";
            auto s=survivors[i];
            std::cout<<"["<<s[0]<<","<<s[1]<<","<<s[2]<<","<<s[3]<<"]";
        }
        std::cout<<"]}";
    }
    std::cout << "]\n";
}

int main() {
    int p, cap, nb;
    if(!(std::cin>>p>>cap>>nb)||cap<1||cap>=p||nb<1||nb>32) return 2;
    std::vector<std::vector<int>> bodies;
    for(int j=0;j<nb;++j) {
        int n;
        if(!(std::cin>>n)||n<4||n>2048)return 2;
        std::vector<int> c(n);
        for(auto& x:c)if(!(std::cin>>x)||x<0||x>=p)return 2;
        bodies.push_back(c);
    }
    switch(p) {
        case 3:screen<3>(cap,bodies);break;
        case 5:screen<5>(cap,bodies);break;
        case 7:screen<7>(cap,bodies);break;
        case 83:screen<83>(cap,bodies);break;
        default:return 2;
    }
}
