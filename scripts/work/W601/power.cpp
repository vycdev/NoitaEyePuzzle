#include <algorithm>
#include <cassert>
#include <string>
#include <vector>
#include <array>
#include <iostream>
using namespace std;
struct Filter {
    string t;
    int a=-1,b=-1;
    explicit Filter(const string& s): t(s){
        for(int i=1;i<int(t.size())&&a==-1;i++)
            for(int j=0;j<i;j++)if(t[i]==t[j]){a=j;b=i;break;}
        assert(a>=0);
    }
    bool test(const int* p)const{
        for(int i=1;i<int(t.size());i++)
            for(int j=0;j<i;j++)if((t[i]==t[j])!=(p[i]==p[j]))return false;
        return true;
    }
};
using Packet=array<vector<int>,9>;
void read(Packet& x){
    for(auto& row:x){
        int n;cin>>n;row.resize(n);for(int& v:row)cin>>v;
    }
}
int score(const Packet& x,const vector<Filter>& menu){
    int total=0;
    for(auto& y:x)for(auto& f:menu){
        int last=int(y.size())-int(f.t.size());
        for(int j=1;j<=last;j++)if(y[j+f.a]==y[j+f.b]&&f.test(&y[j]))total++;
    }
    return total;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vector<vector<Filter>> all(1000);
    for(auto& row:all)for(int j=0;j<32;j++){
        string t;cin>>t;
        row.emplace_back(t);
    }
    Packet x,y;int id;
    while(cin>>id){
        read(x);
        cout<<id<<" "<<score(x,all[0]);
        for(int j=1;j<=999;j++){
            read(y);
            cout<<" "<<score(y,all[0])<<" "<<score(x,all[j]);
        }
        cout<<"\n";
    }
}
