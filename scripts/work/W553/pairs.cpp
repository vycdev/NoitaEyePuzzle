// Two exact feasibility indexes for 83-bit sets. File format is native little-endian uint128.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <fstream>
#include <string>
#include <map>
#include <vector>
using namespace std;
using M=__uint128_t;
using I=uint64_t;
using List=vector<M>;
int pc(M x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
I hash_mask(M x){
    I z=I(x)^I(x>>64)*0xa0761d6478bd642full;
    z=(z^(z>>30))*0xbf58476d1ce4e5b9ull;
    z=(z^(z>>27))*0x94d049bb133111ebull;
    return z^(z>>31);
}
#ifdef SAVE_UNIONS
List unions;
#endif
struct Result{
    I count=0,small=0,checksum=0,touched=0;
    void put(M x,M y){
        ++count;
#ifdef SAVE_UNIONS
        unions.push_back(x|y);
#endif
        if(pc(x|y)<=27)++small;
        checksum+=hash_mask(x)+3*hash_mask(y);
    }
};
void blocks(const List &left,const List &right,int k,int a,int b,Result &out){
    int q=2*k-a-b+1;
    assert(q>0&&q<=83);
    vector<M> blocks(q);
    for(int i=0;i<83;++i)blocks[i%q]|=M(1)<<i;
    int bins=1;
    while(bins<int(left.size()*4))bins*=2;
    vector<int> first(bins),link(left.size());
    for(int j=0;j<q;++j){
        M region=blocks[j];
        fill(first.begin(),first.end(),-1);
        for(int i=0;i<int(left.size());++i){
            int bucket=hash_mask(left[i]&region)&(bins-1);
            link[i]=first[bucket];
            first[bucket]=i;
        }
        for(M y:right){
            int bucket=hash_mask(y&region)&(bins-1);
            for(int i=first[bucket];i>=0;i=link[i]){
                ++out.touched;
                M x=left[i],delta=x^y;
                if((delta&region)||pc(x|y)>k)continue;
                int t=0;
                while(t<j&&(blocks[t]&delta))++t;
                if(t==j)out.put(x,y);
            }
        }
    }
}
// Compressed binary trie, each node stores mandatory and possible bits.
// Every bit conflict against these summaries persists at all descendant leaves.
struct Trie{
    struct Node{M common,possible;int lo,hi,left,right;};
    List rows;
    vector<Node> nodes;
    int build(int lo,int hi){
        M all=rows[lo],any=0;
        for(int i=lo;i<hi;++i){all&=rows[i];any|=rows[i];}
        int id=nodes.size();
        nodes.push_back({all,any,lo,hi,-1,-1});
        if(hi-lo>10){
            M bit=0,split=any^all;
            int best=hi-lo;
            while(split){
                M candidate=split&-split;
                int c=0;
                for(int i=lo;i<hi;++i)c+=bool(rows[i]&candidate);
                if(abs(hi-lo-2*c)<best){best=abs(hi-lo-2*c);bit=candidate;}
                split^=candidate;
            }
            assert(bit);
            int mid=partition(rows.begin()+lo,rows.begin()+hi,[=](M x){return bool(x&bit);})-rows.begin();
            int u=build(lo,mid),v=build(mid,hi);
            nodes[id].left=u;nodes[id].right=v;
        }
        return id;
    }
    explicit Trie(const List &v):rows(v){build(0,rows.size());}
    void visit(int id,M y,int k,int a,int b,Result &out)const{
        auto &r=nodes[id];
        if(pc(r.common&~y)>k-b||pc(y&~r.possible)>k-a)return;
        if(r.left<0){
            out.touched+=r.hi-r.lo;
            for(int i=r.lo;i<r.hi;++i)if(pc(rows[i]^y)<=2*k-a-b)out.put(rows[i],y);
        }else{
            visit(r.left,y,k,a,b,out);
            visit(r.right,y,k,a,b,out);
        }
    }
};
map<int,List> load(char* path,int k){
    FILE*f=fopen(path,"rb");assert(f);
    M x;
    map<int,List> groups;
    while(fread(&x,16,1,f)){
        assert(x>>83==0);
        if(pc(x)<=k)groups[pc(x)].push_back(x);
    }
    assert(feof(f));fclose(f);
    for(auto &[a,rows]:groups){
        sort(rows.begin(),rows.end());
        rows.erase(unique(rows.begin(),rows.end()),rows.end());
    }
    return groups;
}
int main(int argc,char**argv){
#ifdef SAVE_UNIONS
    assert(argc==6);
#else
    assert(argc==5);
#endif
    int mode=atoi(argv[1]),k=atoi(argv[2]);
    auto begin=chrono::steady_clock::now();
    auto A=load(argv[3],k),B=load(argv[4],k);
    // Follow-up 7 asks only for existence. A positive witness at 27 proves
    // both decisions. Return -1 in the count slots to signal early stopping.
    if(argc==5 && string(argv[3]).find("/suffix_")!=string::npos && k==30 && mode<2){
        // After the E3/E4 test only k=30 remains open for later pairs.
        int bound=(string(argv[3]).find("suffix_5.bin")!=string::npos ||
                   string(argv[4]).find("suffix_2.bin")!=string::npos)?30:27;
        I comparisons=0;
        auto proof=[&](M x,M y){
            assert(pc(x|y)<=bound);
            string base="results/work/W553/witness_";
            ofstream file(base+string(argv[3]).substr(string(argv[3]).size()-5,1)+"_"+
                          string(argv[4]).substr(string(argv[4]).size()-5,1)+"_"+to_string(mode)+".json");
            file<<"[["<<I(x>>64)<<","<<I(x)<<"],["<<I(y>>64)<<","<<I(y)<<"],"<<pc(x|y)<<"]"<<endl;
            assert(file);
            cout<<"-1 -1 -1 0 "<<comparisons<<" "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
        };
        for(int sum=0;sum<=2*bound && comparisons<100000000;++sum)
            for(auto &[a,x]:A)if(a<=bound&&sum-a<=bound&&B.count(sum-a)){
                auto &y=B.at(sum-a);
                if(mode==0){
                    for(M l:x){
                        if(comparisons>=100000000)break;
                        for(M r:y){
                            ++comparisons;
                            if(pc(l|r)<=bound){proof(l,r);return 0;}
                        }
                    }
                }else{
                    for(auto r=y.rbegin();r!=y.rend();++r){
                        if(comparisons>=100000000)break;
                        for(auto l=x.rbegin();l!=x.rend();++l){
                            ++comparisons;
                            if(pc(*l^*r)<=2*bound-sum){proof(*l,*r);return 0;}
                        }
                    }
                }
            }
    }
    I total=0;
    Result out;
    for(auto &[a,x]:A){
        Trie trie(x);
        for(auto &[b,y]:B){
            total+=I(x.size())*y.size();
            if(mode==0)blocks(x,y,k,a,b,out);
            else if(mode==1)for(M m:y)trie.visit(0,m,k,a,b,out);
            else for(M l:x)for(M r:y)if(pc(l|r)<=k)out.put(l,r);
        }
    }
#ifdef SAVE_UNIONS
    sort(unions.begin(),unions.end());
    unions.erase(unique(unions.begin(),unions.end()),unions.end());
    assert(unions.size()<=10000000);
    FILE*f=fopen(argv[5],"wb");assert(f);
    assert(fwrite(unions.data(),16,unions.size(),f)==unions.size());fclose(f);
#endif
    cout<<total<<" "<<out.count<<" "<<out.small<<" "<<out.checksum<<" "<<out.touched<<" "
        <<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
}
