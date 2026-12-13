// Index equal letters. The best window ends at a match, or can be
// extended from that match if the alignment overlap is long enough.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
struct Section {
    int length;
    vector<int> at[83];
};
int main(){
    int nb,np;
    cin>>nb>>np;
    vector<Section> sections(nb);
    for(auto& sec:sections){
        cin>>sec.length;
        for(int j=0;j<sec.length;++j){
            int x;cin>>x;
            sec.at[x].push_back(j);
        }
    }
    for(int q=0;q<np;++q){
        int n;cin>>n;
        vector<int> p(n);
        for(auto& x:p)cin>>x;
        int a=0,b=0;
        for(auto& sec:sections){
            int len=sec.length;
            vector<uint64_t> recent(len+n);
            vector<int> last(len+n);
            for(int i=0;i<n;++i){
                for(int pos:sec.at[p[i]]){
                    int d=pos-i,id=d+n;
                    int width=min(n,len-d)-max(0,-d);
                    auto &v=recent[id];
                    v=1|(v<<min(40,i-last[id]));
                    last[id]=i;
                    if(width>=24)a=max(a,__builtin_popcountll(v&0xffffffULL));
                    if(width>=40)b=max(b,__builtin_popcountll(v&0xffffffffffULL));
                }
            }
        }
        cout<<a<<" "<<b<<'\n';
    }
}
