#include <algorithm>
#include <cassert>
#include <vector>
#include <array>
using namespace std;

struct Trial{
    vector<vector<vector<int>>> words;
    int m,back[150],tokens[150],depth=0;
    long long nodes=0;
    Trial(int n,const int *size,const int *letters,int m,const int *y,int sep):m(m){
        assert(m<=150);
        for(int j=0;j<m;j++){
            int p=j-1;
            while(p>=0 && y[p]!=y[j])--p;
            back[j]=p;
        }
        for(int i=0;i<n;i++){
            int l=size[i];
            vector<int> pairs;
            for(int j=0;j<l/2;j++){
                int a=letters[j],b=letters[l-j-1];
                pairs.push_back(32*min(a,b)+max(a,b));
            }
            vector<vector<int>> choices;
            for(int k=0;k<=l%2;k++){
                if(k)pairs.push_back(1024+letters[l/2]);
                choices.push_back(pairs);
                choices.emplace_back(pairs.rbegin(),pairs.rend());
            }
            sort(choices.begin(),choices.end());
            choices.erase(unique(choices.begin(),choices.end()),choices.end());
            words.push_back(choices);
            if(sep && i+1<n)words.push_back({{1056},{}});
            letters+=l;
        }
    }

    bool dfs(int i,int j){
        if(i==(int)words.size())return false;
        ++nodes;
        for(auto &v:words[i]){
            int k=j;
            for(int t:v){
                if(back[k]>=0 && tokens[back[k]]!=t)break;
                tokens[k++]=t;
                depth=max(depth,k);
                if(k==m)return true;
            }
            if(k==j+(int)v.size() && dfs(i+1,k))return true;
        }
        return false;
    }

    bool run(){
        for(int i=0;i<(int)words.size();i++)for(auto &v:words[i]){
            for(int start=0;start<(int)v.size();start++){
                int k=0;
                for(int p=start;p<(int)v.size();p++){
                    if(back[k]>=0 && tokens[back[k]]!=v[p])break;
                    tokens[k++]=v[p];
                    depth=max(depth,k);
                    if(k==m)return true;
                }
                if(k+start==(int)v.size() && dfs(i+1,k))return true;
            }
        }
        return false;
    }
};
extern "C" int variable(int n,int *size,int *letters,int m,int *y,int sep,long long *out){
    Trial z(n,size,letters,m,y,sep);
    bool pass=z.run();
    out[0]=z.nodes;out[1]=z.depth;
    return pass;
}
