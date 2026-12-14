// Anonymous necessary condition only, no mapping between alphabets is built.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

using Line=vector<int>;
using Count=int64_t;
using Hash=uint64_t;
constexpr int K=48,N=83;
constexpr Hash B=131;
using Pattern=array<int,K>;
using Table=array<array<int,N>,10>;

struct Index {
    unordered_map<Hash,vector<Pattern>> bucket;
    array<vector<Pattern>,K*K+1> candidates;
    Hash highest=1;
    Index(const vector<Line>& eyes){
        for(int i=1;i<K;i++) highest*=B;
        for(auto &row:eyes) for(int u=0;u+K<=int(row.size());u++){
            Pattern prev{},literal{};
            Hash hash=0;
            int first=K*K;
            for(int i=0;i<K;i++){
                literal[i]=row[u+i];
                for(int j=i-1;j>=0;j--)
                    if(row[u+j]==row[u+i]){
                        prev[i]=i-j;
                        break;
                    }
                hash=hash*B+prev[i];
                if(first==K*K) for(int j=i+1;j<K;j++)
                    if(row[u+j]==row[u+i]){
                        first=i*K+j;
                        break;
                    }
            }
            bucket[hash].push_back(prev);
            candidates[first].push_back(literal);
        }
    }

    Count previous(const Line &s) const {
        int n=s.size();
        Line last(N,-1),next(n,n),d(n);
        Hash h=0;
        Count hits=0;
        for(int i=0;i<n;i++){
            int old=last[s[i]];
            int u=i-K+1;
            if(u>0){
                h-=highest*d[u-1];
                int j=next[u-1];
                if(j<i){
                    Hash p=1;
                    for(int t=0;t<i-j-1;t++) p*=B;
                    h-=p*d[j];
                    d[j]=0;
                }
            }
            if(old>=0){
                next[old]=i;
                if(old>=u) d[i]=i-old;
            }
            last[s[i]]=i;
            h=h*B+d[i];
            if(u<0) continue;
            auto at=bucket.find(h);
            if(at!=bucket.end()){
                for(auto &expected:at->second){
                    int j=0;
                    while(j<K && expected[j]==d[u+j]) j++;
                    hits+=j==K;
                }
            }
        }
        return hits;
    }

    Count equalities(const Line &s) const {
        int n=s.size();
        Line future(n),next(N,n);
        for(int i=n-1;i>=0;i--){
            future[i]=next[s[i]];
            next[s[i]]=i;
        }
        Count hits=0;
        for(int u=0;u+K<=n;u++){
            int first=K*K;
            for(int i=u;i<u+K;i++) if(future[i]<u+K){
                first=(i-u)*K+(future[i]-u);
                break;
            }
            for(const auto &row:candidates[first]){
                bool ok=true;
                for(int i=0;ok && i<K;i++){
                    int j=i+1;
                    while(j<K && row[i]!=row[j]) j++;
                    if((j==K && future[u+i]<u+K) || (j<K && future[u+i]!=u+j)) ok=false;
                }
                if(ok){
                    for(int i=0;i<K;i++) for(int j=0;j<i;j++)
                        assert((row[i]==row[j])==(s[u+i]==s[u+j]));
                    hits++;
                }
            }
        }
        return hits;
    }
};

int get(){
    int v; cin>>v;
    assert(cin);
    return v;
}

Line data_line(){
    Line s(get());
    for(int &x:s){
        x=get();
        assert(x>=0 && x<N);
    }
    return s;
}

int main(){
    ios_base::sync_with_stdio(false);
    int tests=get();
    for(int t=0;t<tests;t++){
        Index index({data_line()});
        Line s=data_line();
        Count expected=get();
        assert(index.previous(s)==expected && index.equalities(s)==expected);
    }
    vector<Line> eyes(9);
    for(auto &v:eyes) v=data_line();
    Index index(eyes);
    vector<Line> poems(100);
    for(auto &v:poems) v=data_line();
    for(int key=0;key<24;key++){
        Table map,sw;
        for(auto &row:map) for(auto &v:row) v=get();
        int drift=get(),cumulative=get();
        Line adds(10);
        for(int &a:adds) a=get();
        for(auto &row:sw) for(int &v:row) v=get();
        for(int lang=0;lang<2;lang++){
            Count count=0,hits=0;
            for(int start=0;start<10;start++){
                for(int p=lang*50;p<lang*50+50;p++){
                    auto &text=poems[p];
                    int n=text.size();
                    Line a(n),b(n);
                    int total=0;
                    int constant=cumulative && start?map[start-1][0]:0;
                    for(int i=0;i<n;i++){
                        int j=(start+i)%10;
                        a[i]=(map[j][text[i]]+drift*((start+i)/10))%N;
                        total=(cumulative?total:0)+adds[j];
                        b[i]=(sw[j][text[i]]+total)%N;
                        assert(a[i]==(b[i]+constant)%N);
                    }
                    Count x=index.previous(a);
                    assert(x==index.equalities(b));
                    hits+=x;
                    count+=n-K+1;
                }
            }
            cout<<key<<" "<<lang<<" "<<count<<" "<<hits<<endl;
        }
    }
}
