#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct Axis {
    array<int,10> rank{},sorted{};
    Axis(string s) {
        for(int i=0;i<10;i++){
            int v=0;
            for(int j=0;j<10;j++)
                v+=s[j%6]<s[i%6] || (s[j%6]==s[i%6] && j<i);
            rank[i]=v;
            sorted[v]=i;
        }
    }
};
vector<Axis> axes(string s){
    vector<Axis> out;
    sort(s.begin(),s.end());
    do {out.emplace_back(s);}while(next_permutation(s.begin(),s.end()));
    return out;
}
string project(const Axis& r,const Axis& c,int rev,const vector<int>& lengths){
    // Full column order is visible for n>=10. For each visible height the
    // first traversal fixes that row order. Record any other relative flips.
    string s;
    if(lengths.back()==1)return s;
    for(int col:c.sorted)s+=char(col);
    for(int n:lengths){
        int seen[11]={};
        for(int j=0;j<10;j++){
            int h=n/10+(c.sorted[j]<n%10);
            if(h<=1)continue;
            int sign=rev && j%2?-1:1;
            if(seen[h])s+=char(sign==seen[h]);
            else {
                seen[h]=sign;
                for(int k=0;k<10;k++){
                    int u=r.sorted[sign>0?k:9-k];
                    if(u<h)s+=char(u);
                }
            }
        }
    }
    return s;
}
string direct(const Axis& r,const Axis& c,int rev,const vector<int>& lengths){
    string s;
    for(int n:lengths){
        int p[100]={};
        for(int i=0;i<n;i++){
            int col=c.rank[i%10],row=r.rank[i/10];
            p[col*10+(rev && col%2?9-row:row)]=i+1;
        }
        for(int v:p)if(v)s+=char(v);
    }
    return s;
}
int main(){
    auto a=axes("NORMAL"),b=axes("HIDDEN");
    vector<int> tails={1,12,16,17,18,22,35};
    vector<vector<int>> list;
    for(int n:tails)list.push_back({n});
    list.push_back(tails);
    list.push_back({97});
    list.push_back({100});
    for(auto& sizes:list){
        map<string,int> classes;
        int target[4]={};
        string oracle[4];
        for(auto& x:a)for(auto& y:b)for(int j=0;j<4;j++){
            const Axis &r=j<2?x:y,&c=j<2?y:x;
            string sig=project(r,c,j%2,sizes);
            string raw=direct(r,c,j%2,sizes);
            auto it=classes.emplace(sig,0);
            if(it.second) {
                // Invert the signature by reconstructing each column.
                int off=10;
                string restored;
                for(int n:sizes){
                    string seen[11];
                    for(int t=0;t<10;t++){
                        int col=sizes.back()==1?t:sig[t];
                        int h=n/10+(col<n%10);
                        if(h==0)continue;
                        if(h==1){restored+=char(col+1);continue;}
                        string z;
                        if(seen[h].empty()){
                            z=seen[h]=sig.substr(off,h);
                            off+=h;
                        }else{
                            z=seen[h];
                            if(!sig[off++])reverse(z.begin(),z.end());
                        }
                        for(int row:z)restored+=char(10*row+col+1);
                    }
                }
                assert(restored==raw);
            }
            it.first->second++;
            if(oracle[0].empty()){
                Axis u("NORMAL"),v("HIDDEN");
                for(int k=0;k<4;k++)oracle[k]=direct(k<2?u:v,k<2?v:u,k%2,sizes);
            }
            for(int k=0;k<4;k++)target[k]+=raw==oracle[k];
        }
        cout<<classes.size();
        Axis u("NORMAL"),v("HIDDEN");
        for(int k=0;k<4;k++){
            assert(classes.at(project(k<2?u:v,k<2?v:u,k%2,sizes))==target[k]);
            cout<<" "<<target[k];
        }
        cout<<"\n";
    }
}
