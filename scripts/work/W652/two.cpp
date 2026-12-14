#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <bitset>
using namespace std;
// Enumerate walks with two edits, excluding rectangles of edit positions
// where one equal-letter comparison would fail. Boundary deletions are
// omitted because starts/ends are free. Enumerate 0 and 1 edits separately.
using Bits=bitset<160>;
Bits lt[161];
struct Rule{int a,b;};
struct Search {
    int n;
    vector<Rule> pairs;
    unordered_map<string,int> hits;
    string result;
    bool backward;
    void save(int cost){
        string key=result;
        if(backward)reverse(key.begin(),key.end());
        auto r=hits.emplace(key,cost);
        if(!r.second)r.first->second=min(r.first->second,cost);
    }
    void add(const char*s,int p,int d,int q,int e,int cost){
        for(int i=0;i<n;i++){
            if((i==p&&d!=1)||(i==q&&e!=1))result[i]='?';
            else result[i]=s[i+(i>=p?d:0)+(i>=q?e:0)];
        }
        save(cost);
    }
    void single(const char*s,int d){
        int l=0,h=n;
        if(d==0)h=n+1;
        Bits allow=lt[h];
        for(auto [i,j]:pairs){
            if(j<n+d&&s[i]==s[j])h=min(h,j+1);
            if(i+d>=0&&s[i+d]==s[j+d])l=max(l,i+(d==1));
            if(s[i]==s[j+d])allow&=lt[i+1]|~lt[j+(d==1)];
            if(h<=l)return;
        }
        for(int p=l;p<h;p++)if(allow[p])add(s,p,d,n,0,p==n?0:1);
    }
    void two(const char*s,int d,int e,int high){
        int f=d+e,g=(d!=1),h=(e!=1);
        int low=g;
        // The middle position i uses s[i+d], the suffix s[i+f].
        // Missing characters cannot be accessed; guard positions contain
        // a sentinel and never occur inside a feasible retained segment.
        Rule r01[512],r11[512],r02[512],r12[512];
        int a=0,b=0,c=0,k=0;
        for(auto [i,j]:pairs){
            if(s[i+f]==s[j+f])low=max(low,i+1-h);
            if(s[i+d]==s[j+d])r11[b++]={i-g,j};
            if(s[i]==s[j+d])r01[a++]={i+1,j};
            if(s[i]==s[j+f])r02[c++]={i+1,j};
            if(s[i+d]==s[j+f])r12[k++]={i-g,j};
        }
        // Neither the first nor the last deletion needs to sit outside the
        // chosen substring. The first can be at n-1, the last at n-1 too.
        int begin=0;
        for(int r=0;r<b;r++)if(r11[r].b<low)begin=max(begin,r11[r].a+1);
        high=min(high,n-1-g);
        for(int p=begin;p<=high;p++){
            int u=max(low,p+g),v=n-1;
            for(int r=0;r<b;r++)if(p<=r11[r].a)v=min(v,r11[r].b);
            if(u>v)continue;
            for(int r=0;r<a;r++)if(p>=r01[r].a&&p<=r01[r].b-g)v=min(v,r01[r].b);
            if(u>v)continue;
            for(int r=0;r<c;r++)if(p>=r02[r].a)u=max(u,r02[r].b+1-h);
            if(u>v)continue;
            Bits allowed=lt[v+1]&~lt[u];
            for(int r=0;r<k;r++)if(p<=r12[r].a)
                allowed&=lt[r12[r].a+g+1]|~lt[r12[r].b+1-h];
            if(allowed.any())for(int q=u;q<=v;q++)if(allowed[q])add(s,p,d,q,e,2);
        }
    }
    void run(vector<int> x,const vector<string>&texts,bool rev){
        n=x.size()-1;
        result.resize(n);backward=rev;
        if(rev)reverse(x.begin(),x.end());
        for(int i=0;i<n;i++)for(int j=0;j<i;j++){
            if(!rev){
                if((x[i]==x[j])!=(x[i+1]==x[j+1]))pairs.push_back({j,i});
            }else if((x[i]==x[j]&&x[i+1]!=x[j+1])||(x[i+1]==x[j+1]&&x[i]!=x[j]))pairs.push_back({j,i});
        }
        assert(pairs.size()<512);
        for(auto text:texts){
            if(rev)reverse(text.begin(),text.end());
            string pad="##"+text+"####";
            for(int k=0;k+n-2<=(int)text.size();k++){
                auto s=pad.data()+k+2;
                int high=n-1;
                for(auto [i,j]:pairs)if(s[i]==s[j]){high=j;break;}
                for(int d=-1;d<=1;d++){
                    if(k+n+d<=(int)text.size())single(s,d);
                    for(int e=-1;e<=1;e++)if(k+n+d+e<=(int)text.size())two(s,d,e,high);
                }
            }
        }
    }
};
int main(){
    for(int i=1;i<=160;i++)(lt[i]=lt[i-1]).set(i-1);
    int n,count;
    while(cin>>n>>count){
        vector<int>x(n+1);for(auto&u:x)cin>>u;
        vector<string> texts(count);for(auto &s:texts)cin>>s;
        Search a,b;
        a.run(x,texts,false);
        cerr<<"forward "<<n<<" "<<a.hits.size()<<endl;
        b.run(x,texts,true);
        assert(a.hits==b.hits);
        cout<<a.hits.size()<<"\n";
        for(auto &entry:a.hits)cout<<entry.second<<" "<<entry.first<<"\n";
    }
}
