// Dense sum-product elimination, independent modular arithmetic.
#include <iostream>
#include <vector>
#include <set>
#include <cassert>
#include <algorithm>
using namespace std;
const int P=1000000007;
struct Factor{
    vector<int> scope;
    vector<int> val;
    bool contains(int x) const {
        return find(scope.begin(),scope.end(),x)!=scope.end();
    }
};
int power(int b,int n){
    int v=1;
    while(n--)v*=b;
    return v;
}
int main(){
    int n,m,s,l;
    while(cin>>n>>m>>s>>l){
        vector<Factor> fs;
        set<int> freevars;
        for(int i=0;i<n;i++){
            int c;cin>>c;
            freevars.insert(i);
            if(i<l)continue;
            Factor f{{i-l,i-s,i},{}};
            for(int z=0;z<m;z++)for(int y=0;y<m;y++)for(int x=0;x<m;x++)
                f.val.push_back((x-y-z+166)%83==c);
            fs.push_back(std::move(f));
        }
        long long answer=1;
        while(!freevars.empty()){
            int chosen=-1,best=10000;
            set<int> scope;
            for(int x:freevars){
                set<int> q;
                for(auto &f:fs)if(f.contains(x))q.insert(f.scope.begin(),f.scope.end());
                if(int(q.size())<=best){chosen=x;best=q.size();scope=q;}
            }
            freevars.erase(chosen);
            vector<Factor> active,rest;
            for(auto &f:fs)(f.contains(chosen)?active:rest).push_back(std::move(f));
            fs.swap(rest);
            scope.erase(chosen);
            assert(scope.size()<=3);
            Factor out{vector<int>(scope.begin(),scope.end()),{}};
            vector<int> val(n);
            for(int mask=0;mask<power(m,scope.size());mask++){
                int tmp=mask;
                for(auto it=scope.rbegin();it!=scope.rend();it++){
                    val[*it]=tmp%m; tmp/=m;
                }
                long long sum=0;
                for(int j=0;j<m;j++){
                    val[chosen]=j;
                    long long ways=1;
                    for(auto &f:active){
                        int idx=0;
                        for(int pos:f.scope)idx=m*idx+val[pos];
                        ways=ways*f.val[idx]%P;
                        if(!ways)break;
                    }
                    sum+=ways;
                }
                out.val.push_back(sum%P);
            }
            if(scope.empty())answer=answer*out.val[0]%P;
            else fs.push_back(std::move(out));
        }
        cout<<answer<<'\n';
    }
}
