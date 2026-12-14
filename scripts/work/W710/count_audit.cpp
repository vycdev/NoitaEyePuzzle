// Independent anagram decision via threshold classes and Hall inequalities.
// Compare profiles of counts only. There are no assigned tape positions.
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
#include <numeric>
#include <cassert>
using namespace std;
using B=uint8_t;
using Mask=__uint128_t;
using Row=array<B,30>;
using Shape=array<B,8>;
struct Bound {Shape threshold;int size;};
struct Capacity {
    Mask options[8][8]={};
    int a=0,b=0;
    vector<Bound> bounds;
    Capacity(const B* x,const B* y){
        for(int i=0;i<83*82;i++){
            a=max(a,(int)x[i]); b=max(b,(int)y[i]);
            assert(a<8 && b<8);
            for(int p=0;p<=x[i];p++) for(int q=0;q<=y[i];q++)
                options[p][q]|=Mask(1)<<(i/82);
        }
        stair(0,b+1,Shape{},0);
        sort(bounds.begin(),bounds.end(),[](auto& l,auto& r){return l.size<r.size;});
    }
    void stair(int i,int high,Shape s,Mask u){
        int n=__builtin_popcountll((uint64_t)u)+__builtin_popcountll(u>>64);
        if(n>=30) return;
        if(i>a){
            if(n) bounds.push_back({s,n});
            return;
        }
        for(int k=high;k>=0;k--){
            s[i]=k;
            stair(i+1,k,s,u|(k<=b?options[i][k]:0));
        }
    }
    int obstruction(const Row& l,const Row& r)const{
        int freq[8][9]={};
        for(int i=0;i<30;i++) ++freq[l[i]][r[i]];
        for(int i=0;i<=a;i++) for(int j=b-1;j>=0;j--) freq[i][j]+=freq[i][j+1];
        for(auto& check:bounds){
            int n=0;
            for(int i=0;i<=a;i++) n+=freq[i][check.threshold[i]];
            if(n>check.size) return check.size;
        }
        return 0;
    }
};
struct Local {
    vector<Row> list;
    Local(const B* src,int n,int sep,const B* visits,int64_t* stats,bool spaces){
        int peaks[83];
        for(int i=0;i<83;i++) peaks[i]=*max_element(visits+82*i,visits+82*(i+1));
        sort(peaks,peaks+83,greater<int>());
        for(int s=0;s<=(spaces?peaks[0]:0);s++){
            int length=64-s;
            Row hist{};
            if(spaces) hist[sep]=s;
            for(int i=0;i<length-1;i++) ++hist[src[i]];
            for(int i=0;i+length<=n;i++){
                ++hist[src[i+length-1]];
                if(*max_element(hist.begin(),hist.end())<=peaks[0]){
                    ++stats[s];
                    auto ordered=hist;
                    sort(ordered.begin(),ordered.end(),greater<int>());
                    int h=0;
                    while(h<30 && ordered[h]<=peaks[h]) ++h;
                    if(h==30){++stats[8+s];list.push_back(hist);}
                }
                --hist[src[i]];
            }
        }
    }
};
struct Trie {
    const Capacity& cap;
    int64_t* counts;
    struct Node {int next[8]={};int first=-1;};
    vector<Node> nodes;
    vector<int> links;
    const vector<Row>& targets;
    int order[30];
    Trie(const Capacity& c,const vector<Row>& l,const vector<Row>& r,int64_t* tallies):
        cap(c),counts(tallies),links(r.size()),targets(r){
        iota(order,order+30,0);
        int frequency[30]={};
        for(auto& row:l) for(int i=0;i<30;i++) frequency[i]+=row[i];
        sort(order,order+30,[&](int a,int b){return frequency[a]>frequency[b];});
        int highest[8]={};
        for(int y=0;y<=c.b;y++)
            for(int x=0;x<=c.a;x++) if(c.options[x][y]) highest[y]=x;
        nodes.emplace_back();
        for(size_t j=0;j<r.size();j++){
            int idx=0;
            for(int letter:order){
                int y=highest[r[j][letter]];
                if(!nodes[idx].next[y]){
                    nodes[idx].next[y]=nodes.size();
                    nodes.emplace_back();
                }
                idx=nodes[idx].next[y];
            }
            links[j]=nodes[idx].first;
            nodes[idx].first=j;
        }
    }
    void test(int i,int idx,const Row& left){
        if(i==30){
            for(int j=nodes[idx].first;j>=0;j=links[j]){
                ++counts[0];
                if(counts[0]>2000000) return;
                int obstruction=cap.obstruction(left,targets[j]);
                ++counts[1+obstruction];
            }
        }else for(int y=left[order[i]];y<=cap.a;y++){
            int k=nodes[idx].next[y];
            if(k) test(i+1,k,left);
        }
    }
};
extern "C" void count_replay(const B* src,int n,int sep,const B* vx,const B* vy,int spaces,int64_t* out){
    Capacity c(vx,vy);
    Local left(src,n,sep,vx,out,spaces),right(src,n,sep,vy,out+16,spaces);
    if(left.list.empty() || right.list.empty()) return;
    Trie trie(c,left.list,right.list,out+32);
    for(auto& q:left.list) trie.test(0,0,q);
}
