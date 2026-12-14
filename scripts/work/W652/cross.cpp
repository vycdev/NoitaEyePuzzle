#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <random>
using namespace std;
using U=uint64_t;
struct Panel{vector<int>x;vector<string> s[3];};
using P=pair<int,int>;
// For each position on A, mark rows of B barred by its proposed letter.
// Mode 0 explicitly visits conflicting pairs. Mode 1 subtracts exact edges
// from determinant groups after transposition.
P findpair(const Panel&a,const Panel&b,int c,int d,bool transpose,vector<P>* all=nullptr){
    auto &left=a.s[c],&right=b.s[d];
    if(left.empty()||right.empty())return {-1,-1};
    int n=a.x.size()-1,m=b.x.size()-1;
    int len=(right.size()+63)/64;
    vector<vector<U>> table(n*32);
    vector<int> order;
    if(!transpose){
        for(int i=0;i<n;i++)for(int j=0;j<m;j++)
            if((a.x[i]==b.x[j])!=(a.x[i+1]==b.x[j+1])){
                if(table[i*32].empty()){
                    order.push_back(i);
                    for(int k=0;k<32;k++)table[i*32+k].resize(len);
                }
                for(int r=0;r<(int)right.size();r++){
                    int k=right[r][j]-63;
                    if(k)table[i*32+k][r/64]|=U(1)<<(r%64);
                }
            }
    }else{
        vector<vector<int>> u(83),v(83);
        for(int i=0;i<n;i++){
            u[a.x[i]].push_back(i);
            v[a.x[i+1]].push_back(i);
        }
        for(int j=0;j<m;j++){
            vector<int> targets;
            for(int i:u[b.x[j]])if(a.x[i+1]!=b.x[j+1])targets.push_back(i);
            for(int i:v[b.x[j+1]])if(a.x[i]!=b.x[j])targets.push_back(i);
            for(int i:targets)if(table[i*32].empty()){
                order.push_back(i);
                for(int k=0;k<32;k++)table[i*32+k].resize(len);
            }
            if(targets.empty())continue;
            for(int r=0;r<(int)right.size();r++){
                int k=right[r][j]-63;
                if(k)for(int i:targets)table[i*32+k][r/64]|=U(1)<<(r%64);
            }
        }
    }
    // For the larger two-edit pools start with high-coverage masks.
    // Once few words remain, visit nonempty words only.
    bool sparse=(c==2||d==2);
    vector<int> rank(n*32),active(len),indices(order.size());
    if(sparse)for(int i:order)for(int k=0;k<32;k++)
        for(U word:table[i*32+k])rank[i*32+k]+=__builtin_popcountll(word);
    vector<U> live(len);
    for(int l=0;l<(int)left.size();l++){
        fill(live.begin(),live.end(),~U(0));
        if(right.size()%64)live.back()=(U(1)<<(right.size()%64))-1;
        if(sparse){
            int pos=0;
            for(int i:order)indices[pos++]=i*32+left[l][i]-63;
            if(len>8)sort(indices.begin(),indices.end(),[&](int i,int j){return rank[i]>rank[j];});
            int remaining=-1,pass=0;
            for(int m:indices){
                const auto& bad=table[m];
                if(remaining<0){
                    for(int j=0;j<len;j++)live[j]&=~bad[j];
                    if(++pass%6==0){
                        int count=0;
                        for(int j=0;j<len;j++)if(live[j])active[count++]=j;
                        if(count*3<=len)remaining=count;
                    }
                }else{
                    int count=0;
                    for(int k=0;k<remaining;k++){
                        int j=active[k];
                        if((live[j]&=~bad[j]))active[count++]=j;
                    }
                    remaining=count;
                }
                if(remaining==0)break;
            }
            if(remaining==0)continue;
        }else for(int i:order){
            auto& bad=table[i*32+left[l][i]-63];
            U any=0;
            for(int j=0;j<len;j++)any|=(live[j]&=~bad[j]);
            if(!any)break;
        }
        for(int j=0;j<len;j++)for(U bits=live[j];bits;bits&=bits-1){
            int r=j*64+__builtin_ctzll(bits);
            if(!all)return {l,r};
            all->push_back(transpose?P(r,l):P(l,r));
        }
    }
    return {-1,-1};
}
bool legal(const Panel&a,const Panel&b,string s,string t){
    for(int i=0;i<(int)s.size();i++)for(int j=0;j<(int)t.size();j++)
        if(s[i]!='?'&&s[i]==t[j]&&((a.x[i]==b.x[j])!=(a.x[i+1]==b.x[j+1])))return false;
    return true;
}
void controls(){
    int sat=0;
    for(int z=0;z<200;z++){
        Panel a,b;
        for(int i=0;i<8;i++){
            a.x.push_back((i*i+z*i)%5);
            b.x.push_back((i*z+2*i)%5);
        }
        for(int i=0;i<(z%4==0?130:2);i++){
            string s,t;
            for(int j=0;j<7;j++){
                s+=char(65+((z+j*i)%3));
                t+=char(65+((i+j+z*z)%3));
            }
            if(i==129)t="???????";
            a.s[0].push_back(s);b.s[0].push_back(t);
        }
        bool ok=false;
        for(auto s:a.s[0])for(auto t:b.s[0])ok|=legal(a,b,s,t);
        assert((findpair(a,b,0,0,false).first>=0)==ok);
        assert((findpair(b,a,0,0,true).first>=0)==ok);
        sat+=ok;
    }
    assert(sat&&sat<200);
    for(int k=0;k<20;k++){
        Panel x,y;
        x.x={0,1,2,0,3,2,1,4,0};y.x={0,2,4,3,1,0,2,4,1};
        for(int i=0;i<800;i++){
            string w;
            for(int j=0;j<8;j++)w+=char('A'+((i/(1+j)+j*k)%3));
            y.s[2].push_back(w);
            if(i%13==0)x.s[2].push_back(w);
        }
        if(k%2)y.s[2].back()="????????";
        bool ok=false;
        for(auto&u:x.s[2])for(auto&v:y.s[2])ok|=legal(x,y,u,v);
        assert((findpair(x,y,2,2,false).first>=0)==ok);
        assert((findpair(y,x,2,2,true).first>=0)==ok);
    }
    Panel a,b;a.x={0,1,2};b.x={2,3,4};a.s[0]={"AA"};b.s[0]={"AA"};
    assert(findpair(a,b,0,0,false).first==0);
    b.x={0,2,4};assert(findpair(a,b,0,0,true).first<0);
    cerr<<"controls "<<sat<<" of 200 sat, plus two planted checks\n";
}
int main(int argc,char**argv){
    controls();
    assert(argc==10||argc==11||argc==13);
    Panel a[9];
    for(int p=0;p<9;p++){
        ifstream f(argv[p+1]);int n,l[2];f>>n>>l[0]>>l[1];
        a[p].x.resize(n+1);for(auto&u:a[p].x)f>>u;
        for(int i=0;i<2;i++)for(int j=0;j<l[i];j++){
            string s;f>>s;assert((int)s.size()==n);
            for(char k:s)assert(k>=63&&k<95);
            a[p].s[i].push_back(s);
        }
    }
    if(argc==13){
        for(int p=4;p<=6;p++){
            ifstream f(argv[p+6]);int n,l,unused;f>>n>>l>>unused;
            assert(f&&unused==0&&n+1==(int)a[p].x.size());
            for(int u:a[p].x){int v;f>>v;assert(u==v);}
            for(int j=0;j<l;j++){
                string s;f>>s;assert((int)s.size()==n);
                for(char k:s)assert(k>=63&&k<95);
                a[p].s[2].push_back(s);
            }
        }
        int p,q,i,j;
        while(cin>>p>>q>>i>>j){
            auto [u,v]=findpair(a[p],a[q],i,j,false);
            auto [w,z]=findpair(a[q],a[p],j,i,true);
            assert((u>=0)==(w>=0));
            if(u>=0){
                assert(legal(a[p],a[q],a[p].s[i][u],a[q].s[j][v]));
                assert(legal(a[q],a[p],a[q].s[j][w],a[p].s[i][z]));
            }
            cout<<p<<" "<<q<<" "<<i<<" "<<j<<" "<<u<<" "<<v<<endl;
        }
        return 0;
    }
    if(argc==11){
        int p,q,i,j;
        while(cin>>p>>q>>i>>j){
            vector<P> f,g;
            findpair(a[p],a[q],i,j,false,&f);
            findpair(a[q],a[p],j,i,true,&g);
            sort(g.begin(),g.end());assert(f==g);
            cout<<p<<" "<<q<<" "<<i<<" "<<j<<" "<<f.size()<<endl;
            for(auto [u,v]:f)cout<<u<<" "<<v<<"\n";
        }
        return 0;
    }
    for(int p=0;p<9;p++)for(int q=p+1;q<9;q++)
        for(int i=0;i<2;i++)for(int j=0;j<2;j++){
            auto [u,v]=findpair(a[p],a[q],i,j,false);
            auto [w,z]=findpair(a[q],a[p],j,i,true);
            assert((u>=0)==(w>=0));
            if(u>=0){
                assert(legal(a[p],a[q],a[p].s[i][u],a[q].s[j][v]));
                assert(legal(a[q],a[p],a[q].s[j][w],a[p].s[i][z]));
            }
            cout<<p<<" "<<q<<" "<<i<<" "<<j<<" "<<u<<" "<<v<<endl;
        }
}
