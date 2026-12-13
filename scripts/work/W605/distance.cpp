// Unit wire edit distance to an arbitrary-length supplied-key source language.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Grid = vector<vector<int>>;

int outward(const string& key, int sign, char driver, const vector<int>& alphabet,
            const vector<int>& target) {
    int m=key.size(), n=target.size(), bound=n;
    Grid now(n+1,vector<int>(m,n+1));
    now[0][0]=0;
    for(int t=0;t<=n+bound;t++){
        Grid after(n+1,vector<int>(m,n+1));
        for(int p=0;p<=n;p++){
            for(int i=0;i<m;i++){
                int cost=now[p][i];
                if(cost>=bound) continue;
                if(p==n){
                    bound=cost;
                    continue;
                }
                now[p+1][i]=min(now[p+1][i],cost+1);
                for(int x:alphabet){
                    int y=(x+sign*(key[i]-'A'+1)+t+83)%83;
                    int j=(i+1+(driver=='x'?x:y))%m;
                    after[p][j]=min(after[p][j],cost+1);
                    after[p+1][j]=min(after[p+1][j],cost+(target[p]!=y));
                }
            }
        }
        now.swap(after);
    }
    return bound;
}

int inward(const string& key, int sign, char driver, const vector<int>& alphabet,
           const vector<int>& target) {
    int m=key.size(), n=target.size();
    vector<bool> allowed(83,false);
    for(int v:alphabet) allowed[v]=true;
    Grid suffix(m,vector<int>(n+1));
    // At 2n source symbols the sole remaining operation is adding target symbols.
    for(auto& row:suffix) for(int p=0;p<=n;p++) row[p]=n-p;
    for(int t=2*n-1;t>=0;t--){
        Grid cur(m,vector<int>(n+1));
        for(int i=0;i<m;i++){
            // Collect reachable next states via inverse enumeration.
            vector<bool> seen(m,false);
            vector<int> dest(83,-1);
            for(int wire=0;wire<83;wire++){
                int src=(wire+83*(2+t/83)-t-sign*(key.at(i)-64))%83;
                if(!allowed[src]) continue;
                int next=(i+(driver=='y'?wire:src)+1)%m;
                seen[next]=true;
                dest[wire]=next;
            }
            for(int p=n-1;p>=0;p--){
                int value=cur[i][p+1]+1;
                for(int j=0;j<m;j++) if(seen[j])
                    value=min(value,1+min(suffix[j][p],suffix[j][p+1]));
                int match=dest[target[p]];
                if(match>=0) value=min(value,suffix[match][p+1]);
                cur[i][p]=value;
            }
        }
        suffix.swap(cur);
    }
    return suffix[0][0];
}

int main(){
    string key;
    int sign, k,n;
    char driver;
    while(cin>>key>>sign>>driver>>k){
        vector<int> alphabet(k);
        for(auto& c:alphabet) cin>>c;
        cin>>n;
        vector<int> wire(n);
        for(auto& c:wire) cin>>c;
        int d=outward(key,sign,driver,alphabet,wire);
        assert(d==inward(key,sign,driver,alphabet,wire));
        cout<<d<<'\n';
    }
}
