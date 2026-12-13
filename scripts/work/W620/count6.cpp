// Verify the language and run scores from independently supplied wire positions.
// The first pass stores a bit for every runo containing each base-32 hexagram.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
unordered_map<uint32_t,uint64_t> seen;
const int n[9]={97,101,116,100,135,122,117,118,112};
int address[60][9][135],offsets[60][9][135];
vector<unsigned> get(){
    const string digits="0123456789abcdef";
    string s;
    cin>>s;
    vector<unsigned> x;
    for(int i=0;i<int(s.size());i+=2)
        x.push_back(digits.find(s[i])*16+digits.find(s[i+1]));
    return x;
}
int main(){
    for(int a=0;a<60;++a)for(int p=0;p<9;++p)
        for(int i=0;i<n[p];++i)cin>>address[a][p][i]>>offsets[a][p][i];
    for(int r=1;r<=50;++r){
        auto text=get();
        uint32_t gram=0;
        for(int i=0;i<int(text.size());++i){
            gram=(gram*32+text[i])&0x3fffffffU;
            if(i>=5)seen[gram]|=uint64_t(1)<<r;
        }
    }
    int r;
    while(cin>>r){
        vector<unsigned> w[9];
        for(auto& x:w)x=get();
        for(int a=0;a<60;++a){
            int best=0,matches=0;
            for(int p=0;p<9;++p){
                int letters=0,run=0;
                uint32_t gram=0;
                assert(int(w[p].size())==n[p]);
                for(int i=0;i<n[p];++i){
                    unsigned c=(w[p][address[a][p][i]]+83-offsets[a][p][i])%83;
                    if(c>=68)c-=68;
                    run=c<30?run+1:0;
                    best=max(best,run);
                    letters=c<29?letters+1:0;
                    gram=(gram*32+c)&0x3fffffffU;
                    if(letters>=6){
                        auto it=seen.find(gram);
                        if(it!=seen.end() && (it->second&~(uint64_t(1)<<r)))++matches;
                    }
                }
            }
            cout<<best<<" "<<matches<<" ";
        }
        cout<<"\n";
    }
}
