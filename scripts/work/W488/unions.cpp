// Given lists of sets, maximize the three-set lower certificate.
// Only support counts and set IDs leave this program.
#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
using namespace std;
using Bits = unsigned __int128;
using Orbit = array<Bits,83>;
int weight(Bits x) {
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
int main() {
    int n;
    while (cin>>n) {
        vector<Orbit> a(n);
        int best=0;
        for (auto &row:a) {
            string str;
            cin>>str;
            if(str.size()!=83) return 1;
            for(int i=0;i<83;i++)
                for(int j=0;j<83;j++)
                    if(str[j]=='1') row[i]|=Bits(1)<<((i+j)%83);
            best=max(best, weight(row[0]));
        }
        int u=-1,v=-1,w=-1;
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) for(int k=0;k<j;k++) {
            int m=83;
            for(auto x:a[j]) {
                Bits y=a[i][0]|x;
                if(weight(y)>=m) continue;
                for(auto z:a[k]) {
                    m=min(m, weight(y|z));
                    if(m<=best) break;
                }
                if(m<=best) break;
            }
            if(m>best) {
                best=m;
                u=i; v=j; w=k;
            }
        }
        cout<<best<<" "<<u<<" "<<v<<" "<<w<<"\n";
    }
}
