#include <bitset>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
// Bit k means a suffix of the text scanned so far admits k constrained
// letters within the current edit allowance. Bit zero restarts anywhere.
int main(){
    int r,n;cin>>r;
    vector<string> text(r);
    for(auto &s:text)cin>>s;
    using Set=bitset<160>;
    while(cin>>n){
        assert(n<160);
        Set match[32];
        for(int i=1;i<=n;i++){
            unsigned int f;cin>>f;
            for(int c=0;c<32;c++)if(!(f&(1u<<c)))match[c].set(i);
        }
        for(const auto &s:text){
            Set a(1),b(3),c(7);
            int hits=0;
            for(char letter:s){
                auto m=match[letter-65];
                auto p=((a<<1)&m)|Set(1);
                auto q=((b<<1)&m)|Set(1)|a|(a<<1)|(p<<1);
                c=((c<<1)&m)|Set(1)|b|(b<<1)|(q<<1);
                b=q;a=p;
                hits+=c[n];
            }
            cout<<hits<<" ";
        }
        cout<<"\n";
    }
}
