// Rejection of whole pooled permutations. Keep the unconsumed bag in
// arbitrary order between attempts. Every attempt samples all slots afresh.
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    int n, cases;
    cin >> n >> cases;
    vector<int> bag(n), heads(n);
    for (auto &v:bag) cin >> v;
    for (auto &v:heads) cin >> v;
    // Unbiased reduction of the high 32 random bits to [0,k).
    vector<uint32_t> threshold(n+1);
    for (uint32_t k=1; k<=unsigned(n); k++) threshold[k]=(-k)%k;
    for(int c=0;c<cases;c++) {
        array<uint32_t,8> words;
        for(auto &w:words) cin >> w;
        if(!cin) return 1;
        seed_seq seed(words.begin(),words.end());
        mt19937_64 gen(seed);
        auto a=bag;
        uint64_t tries=0;
        for(;;) {
            tries++;
            int i=0;
            for(;i<n;i++) {
                uint32_t k=n-i;
                uint64_t p;
                do {p=(gen()>>32)*k;} while(uint32_t(p)<threshold[k]);
                int j=i+(p>>32);
                if(a[j]==(heads[i] ? 66 : a[i-1])) break;
                swap(a[i],a[j]);
            }
            if(i==n) break;
        }
        cout << tries;
        for(int v:a) cout << ' ' << v;
        cout << '\n';
    }
}
