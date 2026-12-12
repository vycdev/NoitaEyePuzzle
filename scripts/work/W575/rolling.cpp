// Rolling last-position table. If a span starts on a globally flagged
// odd copy, restart the dictionary there to restore local run parity.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> distances(const vector<int>& ids, int size) {
    vector<int> last(size,-1), d;
    for(int i=0;i<int(ids.size());++i) {
        int &p=last[ids[i]];
        d.push_back(p<0?0:i-p);
        p=i;
    }
    return d;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string mode;
    int runs;
    while(cin>>mode>>runs) {
        vector<string> texts(runs);
        for(auto &s:texts) cin>>s;
        int nt;
        cin>>nt;
        vector<vector<int>> patterns(nt), hits(nt);
        for(auto &p:patterns) {
            int n;
            cin>>n;
            vector<int> labels(n);
            for(auto &v:labels) cin>>v;
            p=distances(labels,83);
        }
        int base=0;
        constexpr int size=128*128*2;
        vector<int> local(size,-1);
        for(auto &s:texts) {
            vector<int> ids;
            for(int i=1;i<int(s.size());++i) {
                int a=s[i-1],b=s[i];
                if(mode[0]=='U' && b<a) swap(a,b);
                int pair=2*(128*a+b);
                ids.push_back(pair+(mode[1]=='C' && i>1 && ids.back()==pair));
            }
            auto d=distances(ids,size);
            for(int z=0;z<nt;++z) {
                auto &want=patterns[z];
                int n=want.size();
                for(int k=0;k+n<=int(ids.size());++k) {
                    int i=0;
                    if(ids[k]&1) {
                        int prev=-1;
                        for(;i<n;++i) {
                            int id=ids[k+i]&~1;
                            if(id==prev) ++id;
                            prev=id;
                            int &p=local[id];
                            int gap=p<0?0:i-p;
                            p=i;
                            if(gap!=want[i]) break;
                        }
                        for(int j=0;j<=min(i,n-1);++j) {
                            local[ids[k+j]]=local[ids[k+j]^1]=-1;
                        }
                    } else {
                        for(;i<n;++i) {
                            int gap=d[k+i];
                            if((gap>i?0:gap)!=want[i]) break;
                        }
                    }
                    if(i==n) hits[z].push_back(base+k);
                }
            }
            base+=s.size();
        }
        cout<<"[";
        for(int z=0;z<nt;++z) {
            cout<<(z?",[":"[");
            for(int j=0;j<int(hits[z].size());++j) cout<<(j?",":"")<<hits[z][j];
            cout<<"]";
        }
        cout<<"]\n";
    }
}
