#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using M=uint64_t;
M bit(int i){return M(1)<<i;}
struct Trace{
    int freq[42]={};
    vector<M> gaps;
};
int cap,allowed,rev,code,starts;
Trace traces[9][2];
Trace* parts[9];
vector<int> packet[9];
int freq[42],misses[9];
vector<int> order;
long long survivors,leaves,nodes;
M answer;
Trace make_trace(int p,int state){
    int last[256],ends[192];
    fill(last,last+256,-1);
    vector<int> piles[2];
    Trace tr;
    int t=0;
    for(int g:packet[p]){
        int a=last[g],k=0,b=0,f=0;
        int q=code>>(2*(3-(2*state+(a>=0))))&3;
        if(!rev){
            for(int j:last)if(j>a)(ends[j]?b:f)++;
            if(a>=0)k=ends[a]?b:f;
        }else{
            if(a>=0){
                auto &pile=piles[ends[a]];
                auto it=find(pile.begin(),pile.end(),g);
                k=it-pile.begin();
                pile.erase(it);
            }else{b=piles[1].size();f=piles[0].size();}
            piles[q/2].insert(piles[q/2].begin(),g);
        }
        if(a>=0)tr.freq[min(k,82-k)]++;
        else tr.gaps.push_back(bit(1+min({41,82-b,82-f}))-bit(min(f,b)));
        ends[t]=q/2;last[g]=t++;
        state=q%2;
    }
    return tr;
}
bool covered(M omitted){
    ++leaves;
    for(int p=0;p<9;p++){
        int n=misses[p];
        for(M g:parts[p]->gaps)if((g&omitted)==g && ++n>allowed)return false;
    }
    answer=(bit(42)-1)^omitted;
    return true;
}
bool eligible(int d){
    for(int p=0;p<9;p++)if(misses[p]+parts[p]->freq[d]>allowed)return false;
    return true;
}
bool dfs(int first,int left,int rem,M omitted){
    ++nodes;
    if(!left)return covered(omitted);
    if(!rev){
        // Cheapest unused suffix lower bound.
        int need=0;
        for(int i=first;i<first+left;i++)need+=freq[order[i]];
        if(need>rem)return false;
    }else{
        // Independently bound by frequency buckets still individually admissible.
        int count[37]={},n=left;
        for(int i=first;i<int(order.size());i++)if(eligible(order[i]))count[freq[order[i]]]++;
        for(int k=0;k<=rem && n;k++){
            int x=min(n,count[k]);n-=x;
            rem-=x*k;
        }
        if(n || rem<0)return false;
        rem=allowed*9-accumulate(misses,misses+9,0);
    }
    for(int i=first;i+left<=int(order.size());i++){
        int d=order[i];
        if(!eligible(d))continue;
        for(int p=0;p<9;p++)misses[p]+=parts[p]->freq[d];
        if(dfs(i+1,left-1,rem-freq[d],omitted|bit(d)))return true;
        for(int p=0;p<9;p++)misses[p]-=parts[p]->freq[d];
    }
    return false;
}
bool solve(){
    for(code=0;code<256;code++){
        for(int p=0;p<9;p++)for(int s=0;s<2;s++)traces[p][s]=make_trace(p,s);
        for(starts=0;starts<512;starts++){
            for(int p=0;p<9;p++)parts[p]=&traces[p][starts>>p&1];
            order.clear();
            for(int d=0;d<42;d++)if(eligible(d)){
                freq[d]=0;
                for(auto t:parts)freq[d]+=t->freq[d];
                order.push_back(d);
            }
            if(int(order.size())<42-cap)continue;
            ++survivors;
            if(!rev)sort(order.begin(),order.end(),[](int a,int b){return freq[a]<freq[b];});
            else reverse(order.begin(),order.end());
            if(dfs(0,42-cap,9*allowed,0))return true;
        }
    }
    return false;
}
int main(int argc,char**argv){
    cap=atoi(argv[1]);allowed=atoi(argv[2]);rev=atoi(argv[3]);
    assert(allowed<=4);
    for(auto &row:packet){int n;cin>>n;row.resize(n);for(int &g:row)cin>>g;}
    bool ok=solve();
    cout<<ok<<" "<<survivors<<" "<<nodes<<" "<<leaves<<" "<<code<<" "<<starts<<" "<<answer<<endl;
}
