// Verify both endpoints without language scoring or big-integer masks.
// A word cell requires one initial rank or is independent of every seed.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Cell{
    int slot;
    array<int,29> demand;
};
using Seq=vector<Cell>;
Seq tabulate(const string& d,char f,vector<int> row){
    Seq out(row.size());
    for(auto &cell:out)cell.demand.fill(-1);
    for(int s=0;s<83;s++){
        int pos[5]={},ring[45];
        fill(ring,ring+45,s);
        for(int t=0;t<int(row.size());t++){
            int j=d[t%d.size()]%5;
            int k=j*9+pos[j]++%9;
            int p=(row[t]+83-ring[k])%83;
            ring[k]=f=='C'?row[t]:p;
            out[t].slot=k;
            if(p<29){
                int &u=out[t].demand[p];
                u=u==-1?s:83;
            }
        }
    }
    return out;
}
struct Rule{int a,b; bool ok[29][29]={};};
vector<Rule> constraints(const Seq& row,int t,int m){
    vector<Rule> rules;
    int seen[45];fill(seen,seen+45,-1);
    for(int j=0;j<m;j++){
        auto &cell=row[t+j];
        int &i=seen[cell.slot];
        if(count(cell.demand.begin(),cell.demand.end(),-1)!=0){
            Rule r={j,j};
            for(int y=0;y<29;y++)r.ok[y][y]=cell.demand[y]!=-1;
            rules.push_back(r);
        }else if(i==-1)i=j;
        else{
            Rule r={i,j};
            for(int a=0;a<29;a++)for(int b=0;b<29;b++)
                r.ok[a][b]=row[t+i].demand[a]==cell.demand[b];
            rules.push_back(r);
        }
    }
    return rules;
}
bool contains(const vector<Rule>& rules,const string& book,int s){
    for(auto &r:rules)
        if(!r.ok[int(book[s+r.a])][int(book[s+r.b])])return false;
    return true;
}
bool common(const Seq& a,const Seq& b,int t,int m){
    for(int j=0;j<m;j++)if(a[t+j].demand!=b[t+j].demand)return false;
    return true;
}
int main(){
    auto start=chrono::steady_clock::now();
    string lang,d;
    int n,cases=0;
    long long tests=0;
    while(cin>>lang>>n){
        vector<string> books(n);
        for(auto &book:books){
            cin>>book;
            for(char &x:book){x-='A';assert(x>=0 && x<29);}
        }
        for(int z=0;z<8;z++){
            char f;cin>>d>>f;
            vector<Seq> all;
            for(int i=0;i<9;i++){
                int k,m,t,b,s;cin>>k;
                vector<int> row(k);
                for(auto &x:row)cin>>x;
                auto a=tabulate(d,f,row);
                all.push_back(a);
                cin>>m>>t>>b>>s;
                assert(s+m<=int(books[b-1].size()));
                assert(contains(constraints(a,t,m),books[b-1],s));
                for(int u=0;u+m<k;u++){
                    auto rules=constraints(a,u,m+1);
                    for(auto &book:books)for(int j=0;j+m<int(book.size());j++){
                        assert(!contains(rules,book,j));tests++;
                    }
                }
                cases++;
            }
            int m,i,j,k,t,b,s;cin>>m>>i>>j>>k>>t>>b>>s;
            for(int y:{i,j,k}){
                assert(common(all[i],all[y],t,m));
                assert(contains(constraints(all[y],t,m),books[b-1],s));
            }
            for(int x=0;x<9;x++)for(int y=0;y<x;y++)for(int w=0;w<y;w++)
                for(int u=0;u+m<int(min({all[x].size(),all[y].size(),all[w].size()}));u++){
                    if(!common(all[x],all[y],u,m+1)||!common(all[x],all[w],u,m+1))continue;
                    auto rules=constraints(all[x],u,m+1);
                    for(auto &book:books)for(int v=0;v+m<int(book.size());v++)
                        assert(!contains(rules,book,v));
                }
        }
    }
    assert(cases==144);
    cout<<cases<<" "<<tests<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
