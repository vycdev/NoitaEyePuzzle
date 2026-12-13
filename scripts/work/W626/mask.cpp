#define MASK_CHECK
#include "combinecheck.cpp"

static bool fit(vector<vector<int>> &a,int j,int bits){
    if(j==int(a.size()))return true;
    for(int s:a[j])if(!(s&bits) && fit(a,j+1,bits|s))return true;
    return false;
}
bool ScanCheck::mask(int end){
    int last[150];
    int freq[150]={};
    for(int i=0;i<end;i++){
        assert(y[i]>=0 && y[i]<150);
        last[y[i]]=i;
        freq[y[i]]++;
    }
    for(int i=0;i<end;){
        int j=i;
        auto &b=*slot[i];
        vector<vector<int>> allowed;
        for(;j<end && slot[j]==&b;j++)if(freq[y[j]]>1){
            auto &ok=known[last[y[j]]];
            vector<int> pairs;
            for(int u=0;u<b.length;u++){
                int x=b.text[u];
                if(ok.test(1024+x))pairs.push_back((1<<u)|(1<<b.length));
                for(int v=0;v<u;v++){
                    int z=b.text[v];
                    if(ok.test(32*min(x,z)+max(x,z)))pairs.push_back((1<<u)|(1<<v));
                }
            }
            allowed.push_back(std::move(pairs));
        }
        sort(allowed.begin(),allowed.end(),[](auto &a,auto &b){return a.size()<b.size();});
        if(!fit(allowed,0,0))return false;
        i=j;
    }
    return true;
}
