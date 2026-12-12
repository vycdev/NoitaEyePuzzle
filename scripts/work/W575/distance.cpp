// Independent distance histogram via sorting equal-sign subgroups.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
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
        for(int z=0;z<nt;z++) {
            int n;
            cin>>n;
            vector<vector<int>> pos(83);
            for(int i=0;i<n;++i) {
                int x;
                cin>>x;
                pos[x].push_back(i);
            }
            pos.erase(remove_if(pos.begin(),pos.end(),[](auto &v){return v.size()<2;}),pos.end());
            vector<int> h(n+1),buf(n);
            for(auto &s:texts) {
                vector<int> pairs;
                for(int i=1;i<int(s.size());++i) {
                    int a=s[i-1],b=s[i];
                    if(mode[0]=='U' && b<a) swap(a,b);
                    pairs.push_back(a*128+b);
                }
                for(int k=0;k+n<int(s.size());++k) {
                    int cost=0;
                    for(auto &v:pos) {
                        int m=v.size();
                        if(m==2) {
                            cost+=(pairs[k+v[0]]!=pairs[k+v[1]]);
                            continue;
                        }
                        for(int j=0;j<m;++j) buf[j]=pairs[k+v[j]];
                        sort(buf.begin(),buf.begin()+m);
                        int best=1,len=1;
                        for(int j=1;j<m;++j) {
                            len=(buf[j]==buf[j-1]?len+1:1);
                            best=max(best,len);
                        }
                        cost+=m-best;
                    }
                    ++h[cost];
                }
            }
            for(int x:h) cout<<x<<" ";
            cout<<"\n";
        }
    }
}
