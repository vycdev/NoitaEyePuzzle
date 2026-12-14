// Minimum erasures for 64 supplied positions, no injectivity. Both methods
// compute every offset exactly. Rows in the 64 x 82 input are nonempty.
#include <cstdint>
#include <algorithm>
#include <vector>
using U=unsigned char;

extern "C" void masks(const U *book,int n,int A,const U *tab,U *answer) {
    uint64_t support[82]={};
    for (int i=0;i<64;i++)
        for (int j=0;j<82;j++)
            support[j]|=uint64_t(tab[i*82+j])<<i;
    // Slide masks of all occurrences forward by one position.
    uint64_t letters[30]={};
    for (int i=0;i<63;i++) letters[book[i]]|=uint64_t(1)<<(i+1);
    for (int i=0;i+64<=n;i++) {
        int keep=0;
        for (int x=0;x<A;x++) {
            uint64_t set=letters[x]>>1;
            if (book[i+63]==x) set|=uint64_t(1)<<63;
            letters[x]=set;
            if (!(set&(set-1))) {keep+=set!=0; continue;}
            int high=0;
            for (int z=0;z<82;z++)
                high=std::max(high,__builtin_popcountll(set&support[z]));
            keep+=high;
        }
        answer[i]=64-keep;
    }
}

extern "C" void tally(const U *book,int n,int A,const U *tab,U *answer) {
    // Predecessor distances in the source. Count per-character support
    // directly by adding incidence rows, starting at each last occurrence.
    std::vector<int> before(n);
    int last[30];
    std::fill_n(last,A,-1);
    for (int i=0;i<n;++i) {
        before[i]=last[book[i]];
        last[book[i]]=i;
    }
    for (int i=n-64;i>=0;--i) {
        unsigned seen=0;
        int loss=0;
        for (int t=i+63;t>=i;--t) {
            unsigned mark=1u<<book[t];
            if (seen&mark) continue;
            seen|=mark;
            if (before[t]<i) continue;
            U counts[82];
            std::copy_n(tab+82*(t-i),82,counts);
            int num=1;
            for (int p=before[t];p>=i;p=before[p]) {
                ++num;
                const U *row=tab+82*(p-i);
                for (int z=0;z<82;++z) counts[z]+=row[z];
            }
            U most=0;
            for (int z=0;z<82;++z) most=std::max(most,counts[z]);
            loss+=num-most;
        }
        answer[i]=loss;
    }
}
