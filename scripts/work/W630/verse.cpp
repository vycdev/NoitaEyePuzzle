// Read packets from stdin. No key, alignment, or plaintext output.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;

string signature(const string& s,bool replay){
    string code;
    if(replay){
        for(int i=1;i<(int)s.size();++i)
            for(int j=0;j<i;++j) code.push_back(s[i]==s[j]);
    }else{
        int seen[83]={}, next=0;
        for(unsigned char x:s){
            if(!seen[x]) seen[x]=++next;
            code.push_back(seen[x]);
        }
    }
    return code;
}
string shape(string s,bool replay){
    auto first=signature(s,replay);
    reverse(s.begin(),s.end());
    return min(first,signature(s,replay));
}

struct Matcher{
    int n,w,q,r;
    string wire;
    bool replay;
    map<string,int> ids;
    vector<array<int,2>> paths;
    array<vector<pair<int,bool>>,6> fixed;
    Matcher(string x,int width,bool second):n(x.size()),w(width),q(n/w),r(n%w),wire(x),replay(second){
        // Reverse traversal in the pair-mask implementation.
        if(replay) reverse(x.begin(),x.end());
        for(int p=0;p<n;++p){
            array<int,2> edge={-1,-1};
            for(int e=0;e<2;++e) if(p+q+e<=n){
                auto key=shape(x.substr(p,q+e),replay);
                auto it=ids.emplace(key,ids.size()).first;
                edge[e]=it->second;
            }
            paths.push_back(edge);
        }
        vector<int> h(w);
        for(int j=0;j<w;++j) h[j]=q+(j<r);
        for(int k=0;k<6;++k){
            vector<int> cols(w),d(w);
            iota(cols.begin(),cols.end(),0);
            for(int j=0;j<w;++j) d[j]=h[(j+k/3)%w]-h[(j+w-1)%w];
            if(k%3!=2) stable_sort(cols.begin(),cols.end(),[&](int a,int b){
                return k%3==0?d[a]<d[b]:d[a]>d[b];
            });
            for(int j:cols) fixed[k].push_back({j,d[j]<0});
        }
    }
    bool visit(string& remaining,int p,int longs,int shorts,set<string>& dead){
        if(p==n) return longs==0 && shorts==0;
        if(dead.count(remaining)) return false;
        for(int i=0;i<2;++i){
            int e=replay?1-i:i;
            int id=paths[p][e];
            if(id<0 || (e?longs:shorts)==0 || !remaining[id]) continue;
            remaining[id]--;
            bool ok=visit(remaining,p+q+e,longs-e,shorts-1+e,dead);
            remaining[id]++;
            if(ok) return true;
        }
        dead.insert(remaining);
        return false;
    }
    int check(const string& src,int offset){
        string counts(ids.size(),0);
        vector<string> cols(w);
        for(int j=0;j<w;++j){
            auto& col=cols[j];
            for(int i=j;i<n;i+=w) col.push_back(src[offset+i]);
            auto it=ids.find(shape(col,replay));
            if(it==ids.end()) return 0;
            ++counts[it->second];
        }
        set<string> dead;
        if(!visit(counts,0,r,w-r,dead)) return 0;
        int flags=1;
        for(int k=0;k<6;++k){
            int start=0;
            bool ok=true;
            for(auto [j,rev]:fixed[k]){
                auto c=cols[j];
                if(rev) reverse(c.begin(),c.end());
                if(signature(c,replay)!=signature(wire.substr(start,c.size()),replay)){
                    ok=false;
                    break;
                }
                start+=c.size();
            }
            if(ok) flags|=2<<k;
        }
        return flags;
    }
};

string readseq(){
    string x;
    cin>>x;
    for(char& c:x) c-=33;
    return x;
}

int main(){
    int tests;
    cin>>tests;
    while(tests--){
        int w,k;
        cin>>w>>k;
        auto p=readseq(), c=readseq();
        Matcher a(c,w,false),b(c,w,true);
        int hit=a.check(p,0);
        assert(hit==b.check(p,0));
        if(k<0) assert(!hit);
        else assert(hit&(2<<k));
    }
    vector<string> rows;
    for(int i=0;i<9;++i) rows.push_back(readseq());
    int datasets;
    cin>>datasets;
    while(datasets--){
        string name;
        cin>>name;
        vector<string> book;
        for(int i=0;i<50;++i) book.push_back(readseq());
        for(int w:{5,6,11,15,22,33}){
            for(int j=0;j<9;++j){
                auto& row=rows[j];
                assert(adjacent_find(row.begin(),row.end())==row.end());
                Matcher a(row,w,false),b(row,w,true);
                array<long long,9> counts{};
                for(auto& verse:book){
                    int len=verse.size(),n=row.size(),last=-1;
                    int bad=0;
                    for(int i=0;i<len-n+1;++i){
                        if(i) bad-=(verse[i-1]==verse[i-1+w]);
                        for(int t=i?i+n-w-1:0;t<i+n-w;++t){
                            if(verse[t]==verse[t+w]) ++bad;
                        }
                        ++counts[0];
                        // Independently scan forward for the first conflict.
                        if(last<i){
                            last=i;
                            while(last<len-w && verse[last]!=verse[last+w]) ++last;
                        }
                        assert((bad==0)==(last>=i+n-w));
                        if(bad) continue;
                        ++counts[1];
                        int hit=a.check(verse,i);
                        assert(hit==b.check(verse,i));
                        for(int bit=0;bit<7;++bit) counts[2+bit]+=(hit>>bit)&1;
                    }
                }
                cout<<name<<" "<<w<<" "<<j;
                for(auto v:counts) cout<<" "<<v;
                cout<<endl;
            }
        }
    }
}
