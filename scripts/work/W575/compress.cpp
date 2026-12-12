// Direct test of the one-way implication. Timestamp entries are local to a span.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string mode;
    int nr;
    vector<int> stamp(32768),value(32768);
    int epoch=0;
    while(cin>>mode>>nr) {
        vector<string> texts(nr);
        for(auto &s:texts) cin>>s;
        int nt;
        cin>>nt;
        for(int z=0;z<nt;++z) {
            int n;
            cin>>n;
            vector<int> t(n);
            for(auto &v:t) cin>>v;
            int base=0;
            for(auto &s:texts) {
                for(int k=0;k+n<int(s.size());++k) {
                    ++epoch;
                    int prior=-1;
                    int i=0;
                    for(;i<n;++i) {
                        int a=s[k+i],b=s[k+i+1];
                        if(mode[0]=='U' && b<a) swap(a,b);
                        int token=(a*128+b)*2;
                        if(mode[1]=='C' && prior==token) ++token;
                        prior=token;
                        if(stamp[token]==epoch && value[token]!=t[i]) break;
                        value[token]=t[i];
                        stamp[token]=epoch;
                    }
                    if(i==n) cout<<base+k<<" ";
                }
                base+=s.size();
            }
            cout<<"\n";
        }
    }
}
