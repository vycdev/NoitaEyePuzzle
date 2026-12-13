#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;
using U=uint64_t;
using Wide=unsigned __int128;
struct Record{
    U a,b,c,w;
};
Record selected;
vector<vector<Record>> rows;
Wide counts[193][193];
void walk(int i,U a,U b,U c,Wide weight){
    if(i+1==int(rows.size())){
        for(auto& v:rows[i]){
            U x=a&v.a,y=b&v.b,z=c&v.c;
            int p=__builtin_popcountll(x)+__builtin_popcountll(y)+__builtin_popcountll(z);
            int t=__builtin_popcountll(x&selected.a)+__builtin_popcountll(y&selected.b)+__builtin_popcountll(z&selected.c);
            counts[p][t]+=weight*v.w;
        }
    }else{
        for(auto& v:rows[i])walk(i+1,a&v.a,b&v.b,c&v.c,weight*v.w);
    }
}
string decimal(Wide n){
    string s;
    do{s.push_back('0'+n%10);n/=10;}while(n);
    reverse(s.begin(),s.end());
    return s;
}
int main(){
    int n,m;
    cin>>selected.a>>selected.b>>selected.c>>n;
    rows.resize(n);
    for(auto& row:rows){
        cin>>m;
        row.resize(m);
        for(auto& v:row)cin>>v.a>>v.b>>v.c>>v.w;
    }
    if(!cin)return 1;
    walk(0,~U(0),~U(0),~U(0),1);
    for(int p=0;p<=192;p++)for(int t=0;t<=p;t++)if(counts[p][t])
        cout<<p<<' '<<t<<' '<<decimal(counts[p][t])<<'\n';
}
