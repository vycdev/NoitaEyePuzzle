#include <cassert>
#include <vector>
#include <algorithm>
#include <numeric>
#include <array>
#include <unordered_set>
#include <cstdint>
using namespace std;
using B=uint8_t;
using M=uint64_t;
using Row=array<B,30>;
struct Law {
    struct Test {
        B weights[64]={};
        int limit;
    };
    vector<Test> inequalities;
    // For any union U, include all letters whose possible events are
    // contained in U. This is the strongest check with that same U.
    void add(const M* masks,int n,int divisor,int mod){
        unordered_set<M> pool={0};
        for(int i=0;i<n;i++){
            vector<M> larger;
            for(M old:pool) larger.push_back(old|masks[i]);
            pool.insert(larger.begin(),larger.end());
        }
        for(M mask:pool){
            if(mask==~M(0)) continue;
            Test t;
            t.limit=__builtin_popcountll(mask);
            for(int j=0;j<n;j++)
                if(!(masks[j]&~mask)) t.weights[j]=(j/divisor)%mod;
            inequalities.push_back(t);
        }
        sort(inequalities.begin(),inequalities.end(),[](auto& x,auto& y){return x.limit<y.limit;});
    }
    bool pass(const Row& indices)const{
        for(auto& q:inequalities){
            int sum=0;
            for(int j:indices) sum+=q.weights[j];
            if(sum>q.limit) return false;
        }
        return true;
    }
};
struct Book {
    vector<Row> list;
    Book(const B* tape,int n,int sep,bool addspaces,int limit,const M* unions,int jump,int64_t* stats){
        M proj[8]={};
        for(int i=0;i<limit;i++) proj[i]=unions[jump*i];
        Law law;
        law.add(proj,limit,1,limit);
        for(int s=0;s<(addspaces?limit:1);s++){
            int length=64-s;
            Row hist{};
            if(addspaces) hist[sep]=s;
            for(int i=0;i<length-1;i++) ++hist[tape[i]];
            for(int j=0;j<=n-length;j++){
                ++hist[tape[j+length-1]];
                if(*max_element(hist.begin(),hist.end())<limit && law.pass(hist)){
                    ++stats[s];
                    list.push_back(hist);
                }
                --hist[tape[j]];
            }
        }
    }
};
struct Group {
    struct Node {int next[8]={},head=-1;};
    vector<Node> nodes;
    vector<int> links;
    const vector<Row>& right;
    Law law;
    int w,h,order[30];
    int64_t* stats;
    int cap;
    Group(const Book& l,const Book& r,int a,int b,const B* support,const M* u,const M* v,int limit,int64_t* results):
        links(r.list.size()),right(r.list),w(a),h(b),stats(results),cap(limit){
        law.add(u,a*b,b,a);
        law.add(v,a*b,1,b);
        int freq[30]={};
        for(auto& x:l.list) for(int j=0;j<30;j++) freq[j]+=x[j];
        iota(order,order+30,0);
        sort(order,order+30,[&](int i,int j){return freq[i]>freq[j];});
        int top[8]={};
        for(int j=0;j<b;j++) for(int i=0;i<a;i++) if(support[i*b+j]) top[j]=i;
        nodes.emplace_back();
        for(size_t k=0;k<right.size();k++){
            int t=0;
            for(int c:order){
                int maxleft=top[right[k][c]];
                if(!nodes[t].next[maxleft]){
                    nodes[t].next[maxleft]=nodes.size();
                    nodes.emplace_back();
                }
                t=nodes[t].next[maxleft];
            }
            links[k]=nodes[t].head;
            nodes[t].head=k;
        }
    }
    void query(const Row& x,int level,int node){
        if(level==30){
            for(int j=nodes[node].head;j>=0;j=links[j]){
                ++stats[0];
                if(stats[0]>cap) continue;
                Row demands;
                for(int c=0;c<30;c++) demands[c]=x[c]*h+right[j][c];
                if(law.pass(demands)) ++stats[1];
            }
        }else for(int y=x[order[level]];y<w;y++)
            if(nodes[node].next[y]) query(x,level+1,nodes[node].next[y]);
    }
};
extern "C" void event_decision(const B* text,int n,int sep,int spaces,int a,int b,
                               const M* u,const M* v,const B* support,int cap,int64_t* stats){
    assert(a<=8 && b<=8 && (spaces==0||spaces==1));
    Book l(text,n,sep,spaces,a,u,b,stats);
    Book r(text,n,sep,spaces,b,v,1,stats+8);
    if(!l.list.empty() && !r.list.empty()){
        Group g(l,r,a,b,support,u,v,cap,stats+16);
        for(auto& x:l.list) g.query(x,0,0);
    }
}
