// Block relaxation for proving a negative with arbitrary nulls.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
struct Capped{};
struct Bands {
    vector<int> v;
    string s;
    int n,m,width;
    long long nodes=0,local=0,cut=0;
    vector<vector<int>> next;
    vector<int> forced;
    Bands(vector<int> w,string t,int width):v(w),s(t),n(w.size()),m(t.size()),width(width),next(n),forced(n,-1){
        for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)if(v[i]==v[j])next[i].push_back(j);
    }
    void mark(int i,int j,int end){
        for(int h:next[i]){
            if(h>=end)break;
            forced[h]=j;
        }
    }
    int longest(int i,int j,int end){
        ++local;
        for(;i<end && j<m;++i){
            if(forced[i]>=0){
                j+=(s[forced[i]]==s[j]);
            }else if(next[i].empty() || next[i][0]>=end){
                ++j;
            }else{
                mark(i,j,end);
                int reach=longest(i+1,j+1,end);
                mark(i,-1,end);
                if(reach>=j+end-i-1 || reach==m)return reach;
                return max(reach,longest(i+1,j,end));
            }
        }
        return j;
    }
    bool check(int i,int j){
        if(++nodes>100000000)throw Capped();
        if(j>=m)return true;
        if(n-i<m-j)return false;
        int b=j;
        for(int a=i;a<n && b<m;a+=width){
            int end=min(n,a+width);
            b=longest(a,b,end);
            if(b+n-end<m){++cut;return false;}
        }
        for(;i<=n-m+j;i++){
            if(forced[i]>=0 && s[forced[i]]!=s[j])continue;
            if(forced[i]>=0 || next[i].empty())return check(i+1,j+1);
            mark(i,j,n);
            bool ok=check(i+1,j+1);
            mark(i,-1,n);
            if(ok)return true;
        }
        return false;
    }
};
int main(){
    int n,dir;
    string s;
    while(cin>>dir>>s>>n){
        vector<int> v(n);
        for(int& x:v)cin>>x;
        if(dir){reverse(s.begin(),s.end());reverse(v.begin(),v.end());}
        Bands b(v,s,dir==1?13:15);
        int ans=-1;
        try{ans=b.check(0,0);}catch(Capped&){}
        cout<<ans<<" "<<b.nodes<<" "<<b.local<<" "<<b.cut<<endl;
    }
}
