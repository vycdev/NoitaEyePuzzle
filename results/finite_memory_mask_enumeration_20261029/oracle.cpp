// Independent exhaustive paired-letter physical FIFO oracle, serial only.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U = std::uint64_t;
U power(int a, int n) { U z=1; while(n--) z*=a; return z; }
std::array<int,8> digits(U v, int a, int n) {
    std::array<int,8> z{};
    for(int j=n-1;j>=0;--j) { z[j]=v%a; v/=a; }
    return z;
}
int tuplelabel(const std::array<int,8>& z, int a, int k) {
    int v=0; for(int j=0;j<k;++j) v=v*a+z[j]; return v;
}
int main(int argc,char** argv) {
    if(argc!=2) return 2;
    std::ofstream out(argv[1]);
    out << "A,n,k,timing,output_equal_mask,weighted_polynomial\n";
    U cases=0,symbols=0,decode=0;
    for(int a: {2,3}) for(int n=0;n<=(a==2?8:4);++n)
    for(int k=1;k<=6;++k) for(int old=0;old<2;++old) {
        std::vector<std::vector<U>> hist(1<<n,std::vector<U>(n+1));
        for(U ini=0;ini<power(a,k);++ini)
        for(U l=0;l<power(a,n);++l) for(U r=0;r<power(a,n);++r) {
            auto left=digits(l,a,n), right=digits(r,a,n);
            auto sl=digits(ini,a,k), sr=sl;
            std::array<int,8> ol{},orr{};
            int mask=0, edits=0;
            for(int t=0;t<n;++t) {
                auto bl=sl,br=sr;
                for(int j=0;j<k-1;++j) { sl[j]=sl[j+1];sr[j]=sr[j+1]; }
                sl[k-1]=left[t];sr[k-1]=right[t];
                ol[t]=tuplelabel(old?bl:sl,a,k);orr[t]=tuplelabel(old?br:sr,a,k);
                bool eq=ol[t]==orr[t], window=true;
                int end=old?t-1:t;
                for(int j=std::max(0,end-k+1);j<=end;++j) window &= left[j]==right[j];
                if(eq!=window) throw std::runtime_error("window disagreement");
                mask|=int(eq)<<t;
                edits+=left[t]!=right[t]; ++symbols;
            }
            for(int t=0;t<n;++t) {
                int dl=old?(t+1<n?ol[t+1]%a:sl[k-1]):ol[t]%a;
                int dr=old?(t+1<n?orr[t+1]%a:sr[k-1]):orr[t]%a;
                if(dl!=left[t]||dr!=right[t]) throw std::runtime_error("inverse disagreement");
                decode+=2;
            }
            ++hist[mask][edits];++cases;
        }
        U denom=power(a,n+k);
        for(int mask=0;mask<(1<<n);++mask) {
            bool present=false; for(U v:hist[mask]) present|=v!=0;
            if(!present) continue;
            out<<a<<','<<n<<','<<k<<','<<(old?"old":"updated")<<','<<mask<<',';
            for(int e=0;e<=n;++e) {
                if(hist[mask][e]%denom) throw std::runtime_error("conditional normalization");
                if(e) out<<';';out<<hist[mask][e]/denom;
            }
            out<<'\n';
        }
    }
    std::cout<<"{\"status\":\"PASS\",\"physical_paired_cases\":"<<cases
             <<",\"paired_emitted_symbols\":"<<symbols<<",\"decoded_characters\":"<<decode
             <<",\"binary_max_length\":8,\"ternary_max_length\":4,\"all_equal_initial_states\":true}\n";
}
