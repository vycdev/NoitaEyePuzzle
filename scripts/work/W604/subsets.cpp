#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int main(){
    vector<vector<int>> rows(9);
    int f[83][9]={};
    for(int j=0;j<9;j++){
        int n; cin>>n;
        rows[j].resize(n);
        for(int &x:rows[j]){cin>>x;f[x][j]++;}
    }
    long long bins[2][512]={};
    int menus=0;
    for(int a=0;a<83;a++) for(int b=0;b<83;b++) if(b!=a)
    for(int c=a+1;c<83;c++) if(c!=b)
    for(int d=0;d<83;d++) if(d!=a && d!=b && d!=c){
        menus++;
        int valid=0,both=0,one=0,two=0;
        for(int j=0;j<9;j++){
            if(f[a][j]!=f[b][j]||f[c][j]!=f[d][j]||!(f[a][j]+f[c][j])) continue;
            int s[150],n=0,last=-1; bool nested=false,ok=true;
            for(int x:rows[j]){
                if(x==a||x==c){
                    if(n && s[n-1]!=x) nested=true;
                    s[n++]=x;
                }
                if(x==b||x==d){
                    if(!n || last==s[n-1] || s[n-1]!=(x==b?a:c)){ok=false;break;}
                    n--;
                }
                last=x;
            }
            if(!ok||n) continue;
            valid|=1<<j;
            if(nested) both|=1<<j;
            if(f[a][j]) one|=1<<j;
            if(f[c][j]) two|=1<<j;
        }
        if(!both) continue;
        for(int mask=valid;mask;mask=(mask-1)&valid) if(mask&both){
            bins[0][mask]++;
            if(__builtin_popcount(one&mask)>=3 && __builtin_popcount(two&mask)>=3)
                bins[1][mask]++;
        }
    }
    cerr<<"assignments "<<menus<<endl;
    for(auto &b:bins) for(auto v:b) cout<<v<<" ";
}
