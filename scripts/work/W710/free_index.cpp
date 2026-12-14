// Independent inverted join. Group by first-visit times of the commonest
// letters. Search a trie of those times and scan small leaves.
// The computed offsets stay in memory and are used only for crib decisions.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <array>
#include <numeric>
using namespace std;
using B=unsigned char;
struct Record {
    array<B,30> t;
    int offset;
};
struct Solver {
    bool compatible[33][33];
    vector<Record> rows;
    array<int,30> priority;
    int *out;
    int count=0,limit;
    struct Node {
        int begin,end;
        int next[33]={};
    };
    vector<Node> nodes;
    int build(int begin,int end,int level){
        int root=nodes.size();
        nodes.push_back({begin,end});
        if(level==30 || end-begin<=12) return root;
        int c=priority[level];
        for(int i=begin;i<end;){
            int stamp=rows[i].t[c];
            int j=i+1;
            while(j<end && rows[j].t[c]==stamp) ++j;
            int child=build(i,j,level+1);
            nodes[root].next[stamp]=child;
            i=j;
        }
        return root;
    }
    vector<int> allowed[33];
    void walk(const Record& r,int k,int level){
        const auto& node=nodes[k];
        if(level==30 || node.end-node.begin<=12){
            for(int j=node.begin;j<node.end;j++){
                auto& s=rows[j];
                int h=level;
                for(;h<30;h++){
                    int c=priority[h];
                    if(!compatible[r.t[c]][s.t[c]]) break;
                }
                if(h==30){
                    if(count>=limit){count=limit+1;return;}
                    out[2*count]=r.offset;
                    out[2*count+1]=s.offset;
                    ++count;
                }
            }
        }else{
            for(int stamp:allowed[r.t[priority[level]]]){
                int child=node.next[stamp];
                if(child) walk(r,child,level+1);
                if(count>limit) return;
            }
        }
    }
    int solve(const B *text,int n,const B* left,const B* right,int prev,int cap,int* result){
        limit=cap; out=result;
        for(int i=0;i<=32;i++) for(int j=0;j<=32;j++){
            bool ok=(i==32 || j==32);
            if(!ok){
                int p=i?left[i-1]:prev,q=j?right[j-1]:prev;
                for(int g=0;g<83;g++){
                    if(g!=p && g!=left[i]) continue;
                    if(g!=q && g!=right[j]) continue;
                    if(g==p && g==q && left[i]!=right[j]) continue;
                    ok=true;
                }
            }
            compatible[i][j]=ok;
            if(ok) allowed[i].push_back(j);
        }
        rows.resize(n-63);
        int freq[30]={};
        for(int j=0;j<n-63;j++){
            auto& r=rows[j]; r.offset=j; r.t.fill(32);
            for(int i=31;i>=0;i--) r.t[text[j+i]]=i;
            for(int c=0;c<30;c++) if(r.t[c]<32) ++freq[c];
        }
        iota(priority.begin(),priority.end(),0);
        sort(priority.begin(),priority.end(),[&](int a,int b){return freq[a]>freq[b];});
        sort(rows.begin(),rows.end(),[&](auto& a,auto& b){
            for(int c:priority) if(a.t[c]!=b.t[c]) return a.t[c]<b.t[c];
            return false;
        });
        build(0,n-63,0);
        for(auto& row:rows){
            walk(row,0,0);
            if(count>limit) break;
        }
        return count;
    }
};
extern "C" int get_pairs(const B* text,int n,const B* left,const B* right,int prev,int cap,int* result){
    Solver s;
    return s.solve(text,n,left,right,prev,cap,result);
}
