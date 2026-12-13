#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Line = array<int,3>;
constexpr int widths[]={54,49,55};
using Panel = array<vector<int>,83>;

Line deficit(vector<int> z){
    int n=z.size();
    Line out={};
    if(n<=2) return out; // Any two points fit in 42 consecutive residues.
    sort(z.begin(),z.end());
    int cnt[167]={};
    for(int x:z){
        cnt[x+1]++;
        cnt[x+84]++;
    }
    for(int i=1;i<=166;i++) cnt[i]+=cnt[i-1];
    for(int w=0;w<3;w++){
        int most=0, hi=0;
        for(int i=0;i<n;i++){
            while(hi<i+n && z[hi%n]+(hi>=n?83:0)-z[i]<widths[w]) hi++;
            most=max(most,hi-i);
        }
        int check=0;
        for(int b=0;b<83;b++) check=max(check,cnt[b+widths[w]]-cnt[b]);
        assert(most==check);
        out[w]=n-most;
    }
    return out;
}

int main(){
    int limit;
    while(cin>>limit){
        vector<vector<int>> packet(9);
        for(auto& row:packet){
            int n;
            cin>>n;
            row.resize(n);
            for(auto& v:row) cin>>v;
        }
        for(int a=1;a<=limit;a++){
            Panel panels[9];
            for(int i=0;i<9;i++) for(int t=0;t<(int)packet[i].size();t++)
                panels[i][packet[i][t]].push_back(a*t%83);
            for(int i=0;i<9;i++) for(int j=i;j<9;j++){
                Line best={999,999,999};
                for(int delta=0;delta<(i==j?1:83);delta++){
                    Line total={};
                    for(int g=0;g<83;g++){
                        auto z=panels[i][g];
                        if(i!=j) for(int x:panels[j][g]) z.push_back((x+delta)%83);
                        Line loss=deficit(z);
                        for(int w=0;w<3;w++) total[w]+=loss[w];
                    }
                    for(int w=0;w<3;w++) best[w]=min(best[w],total[w]);
                }
                for(int v:best) cout<<v<<' ';
            }
            cout<<'\n';
        }
    }
}
