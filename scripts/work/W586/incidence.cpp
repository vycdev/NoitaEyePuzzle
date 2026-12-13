// Rank-incidence tests for W586. Stdin: four nouns, nine bodies as A+rank.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>
using namespace std;

using Hist = map<pair<int,int>,int>;
int target[5], observed;
struct Result {
    int pure=0, rows=0;
    Hist bins[2];
    array<int,2> best{99,99};
    string where[2];
};
static bool ordinal(char c){return c>='0'&&c<='3';}

void check(Result &res,const string &t,const string &x,int types,int mode,int ord,int layout,int panel,int a){
    ++res.rows;
    // Route 1: incidence by glyph and degree per letter.
    char label[83]={},degree[128]={};
    int extras=0, high=0;
    bool ok=true,pure=true;
    for(int i=0;i<int(t.size());++i){
        int r=(unsigned char)x[i]-65,c=t[i];
        assert(r>=0&&r<83);
        if(!label[r]){
            label[r]=c;
            extras+=degree[c]!=0;
            high=max(high,int(++degree[c]));
        }else if(label[r]!=c){
            ok=false;
            if(ordinal(c)||ordinal(label[r])) pure=false;
        }
    }
    // Route 2: require agreement with the previous occurrence of
    // each rank and exclude every rank seen at an ordinal from reuse.
    int prev[83]={},distinct=0;
    bool good=true,exclusive=true,single=true;
    char article=0;
    unsigned long long marks[2]={},seen[2]={};
    for(int i=0;i<int(t.size());++i){
        int r=(unsigned char)x[i]-65;
        int b=r/64;
        auto bit=1ULL<<(r%64);
        if(prev[r]&&t[prev[r]-1]!=t[i]) good=false;
        if(!prev[r]) ++distinct;
        prev[r]=i+1;
        if((marks[b]&bit)||(ordinal(t[i])&&(seen[b]&bit))) exclusive=false;
        seen[b]|=bit;
        if(ordinal(t[i])) marks[b]|=bit;
        if(t[i]=='#'){
            if(article&&article!=x[i]) single=false;
            article=x[i];
        }
    }
    assert(good==ok&&exclusive==pure);
    res.pure+=pure;
    if(mode==target[0]&&ord==target[1]&&layout==target[2]&&panel==target[3]&&a==target[4])
        observed=ok&&single?extras:99;
    if(!ok)return;
    assert(pure&&extras==distinct-types&&single==(degree['#']<=1));
    map<char,set<char>> images;
    int peak=0;
    for(int i=0;i<int(t.size());++i){
        auto &v=images[t[i]];
        v.insert(x[i]);
        peak=max(peak,int(v.size()));
    }
    assert(peak==high);
    for(int loose=!single;loose<=1;loose++){
        res.bins[loose][{extras,high}]++;
        if(extras<res.best[loose]){
            res.best[loose]=extras;
            res.where[loose]=to_string(mode)+","+to_string(ord)+","+to_string(layout)+","+to_string(panel)+","+to_string(a);
        }
    }
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string noun[4],p[9],prep[4]={"IN","IN","ON","UNDER"};
    while(cin>>noun[0]>>noun[1]>>noun[2]>>noun[3]){
        for(auto &x:p)cin>>x;
        for(int &k:target)cin>>k;
        observed=-1;
        Result res[8];
        for(int m=0;m<4;m++){
            int order[4]={0,1,2,3},id=0;
            do{
                string t;
                int size[4];
                for(int r=0;r<4;r++){
                    int k=order[r];
                    string s=to_string(r)+(m>=2?"ONE":"")+prep[k]+(m%2?"#":"THE")+noun[k];
                    size[r]=s.size();
                    for(char c:s)t+=(!t.empty()&&t.back()==c)?char(c+32):c;
                }
                int types=set<char>(t.begin(),t.end()).size();
                for(int j=0;j<9;j++)
                    for(int a=1;a+int(t.size())<=int(p[j].size());a++)
                        check(res[2*m],t,p[j].substr(a,t.size()),types,m,id,0,j,a);
                for(int j=0;j<6;j++)
                    for(int a=1;a<=13;a++){
                        string x;
                        for(int k=0;k<4;k++)x+=p[j+k].substr(a,size[k]);
                        check(res[2*m+1],t,x,types,m,id,1,j,a);
                    }
                id++;
            }while(next_permutation(order,order+4));
        }
        for(auto &r:res){
            cout<<r.rows<<' '<<r.pure;
            for(int k=0;k<2;k++){
                cout<<' '<<r.best[k]<<' '<<(r.where[k].empty()?"-":r.where[k])<<' '<<r.bins[k].size();
                for(auto &kv:r.bins[k]) cout<<' '<<kv.first.first<<' '<<kv.first.second<<' '<<kv.second;
            }
            cout<<'\n';
        }
        cout<<observed<<endl;
    }
}
