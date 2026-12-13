// Sequential traversal of every feasible parse at each start, branching at seam.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Search {
    string src;
    vector<bool> ends;
    int seam=0;
    int letter[1600]={}, sign[83]={};
    vector<int> row;
    int p,j;
    void go(int i,int k,int gap,int last,int flag,long long mask){
        if(i==src.size()){
            cout<<p<<' '<<j<<' '<<gap<<' '<<mask<<'\n';
            return;
        }
        if(i==seam && gap<0){
            for(int g=0;k+g+(src.size()-i+1)/2<=row.size();g++)
                go(i,k+g,g,last,flag,mask);
            return;
        }
        if(k>=row.size())return;
        int tok=src[i]-'A'+1, val=row[k]+1;
        for(int w=1;w<=1+(!ends[i]);w++){
            if(w==2) tok=27*tok+src[i+1]-'A'+1;
            int parity=tok==last ? 1-flag : 0;
            int key=2*tok+parity;
            if(letter[key] && letter[key]!=val)continue;
            if(sign[val-1] && sign[val-1]!=key)continue;
            bool fresh=!letter[key];
            letter[key]=val;sign[val-1]=key;
            go(i+w,k+1,gap,tok,parity,mask|((long long)(w-1)<<i));
            if(fresh) letter[key]=sign[val-1]=0;
        }
    }
    void run(){
        string w;
        for(int i=0;i<6;i++){
            cin>>w;
            src+=w;
            ends.resize(src.size(),false);
            ends.back()=true;
            if(i==2)seam=src.size();
        }
        int count;cin>>count;
        for(p=0;p<count;p++){
            int n;cin>>n;row.resize(n);
            for(auto& v:row)cin>>v;
            for(j=0;j<n;j++)go(0,j,-1,0,0,0);
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Search s;s.run();return 0;
}
