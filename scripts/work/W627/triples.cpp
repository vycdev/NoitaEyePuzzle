// Necessary support and independent unary K constraints for three windows.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Bits=__uint128_t;
const Bits full=(Bits(1)<<83)-1;
struct Cell{
    int k;
    array<int,29> demand;
    Bits ok;
};
using Seq=vector<Cell>;
using Row=vector<int>;
Seq table(const string& d,char f,Row row,const Row& alphabet){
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
            out[t].k=k;
            if(p<29){
                if(alphabet[p])out[t].ok|=Bits(1)<<s;
                int &u=out[t].demand[p];
                u=u==-1?s:83;
            }
        }
    }
    return out;
}
using Domains=array<Bits,45>;
struct Window{int panel,t;Domains possible;};
struct Word{int runo,t;};
using Books=vector<string>;
struct Filter{
    vector<Seq> all;
    Books books;
    vector<vector<Word>> index;
    Filter(Books data):books(data),index(29){
        for(int i=0;i<int(data.size());i++)
            for(int j=0;j<int(data[i].size());j++)index[int(data[i][j])].push_back({i,j});
    }
    vector<Word> words(const Window& win,const Domains& can,int m,int cap){
        // Begin at the least common allowed position, then verify every
        // repeated-slot equality and every fixed cell.
        auto &row=all[win.panel];
        int low=100000000,start=-1;
        Row vals;
        for(int j=0;j<m;j++){
            auto &c=row[win.t+j];
            Row y;
            int sum=0;
            for(int p=0;p<29;p++){
                int s=c.demand[p];
                if(s>=0 && (s==83 || (can[c.k]>>s&1))){
                    y.push_back(p);sum+=index[p].size();
                }
            }
            if(sum<low){low=sum;start=j;vals=y;}
        }
        vector<Word> result;
        for(int p:vals)for(auto hit:index[p]){
            auto &text=books[hit.runo];
            int t=hit.t-start;
            if(t<0 || t+m>int(text.size()))continue;
            int used[45];fill(used,used+45,-1);
            bool ok=true;
            for(int j=0;j<m;j++){
                auto &c=row[win.t+j];
                int x=c.demand[int(text[t+j])];
                if(x==83)continue;
                int &y=used[c.k];
                if(x<0 || !(can[c.k]>>x&1) || (y>=0 && x!=y)){ok=false;break;}
                y=x;
            }
            if(ok){
                result.push_back({hit.runo,t});
                if(int(result.size())==cap)return result;
            }
        }
        return result;
    }
    void run(int m){
        vector<Window> pool;
        for(int i=0;i<9;i++){
            auto &v=all[i];
            for(int t=0;t+m<=int(v.size());t++){
                Domains a;a.fill(full);
                bool ok=true;
                for(int j=t;j<t+m;j++)if(!(a[v[j].k]&=v[j].ok)){ok=false;break;}
                if(ok)pool.push_back({i,t,a});
            }
        }
        int pairs=0,triples=0,remaining=0;
        for(auto &x:pool)for(auto &y:pool)if(x.panel<y.panel){
            Domains ab;
            bool ok=true;
            for(int j=0;j<45;j++)if(!(ab[j]=x.possible[j]&y.possible[j])){ok=false;break;}
            if(!ok)continue;
            pairs++;
            for(auto &z:pool)if(z.panel>y.panel){
                Domains abc;
                bool good=true;
                for(int j=0;j<45;j++)if(!(abc[j]=ab[j]&z.possible[j])){good=false;break;}
                if(!good)continue;
                triples++;
                if(words(x,abc,m,1).empty() || words(y,abc,m,1).empty() ||
                   words(z,abc,m,1).empty())continue;
                remaining++;
            }
        }
        cout<<" "<<pool.size()<<" "<<pairs<<" "<<triples<<" "<<remaining<<endl;
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    string lang,d;
    int n;
    while(cin>>lang>>n){
        Books books(n);
        Row alphabet(29);
        for(auto &book:books){
            cin>>book;
            for(char &x:book){x-='A';alphabet[int(x)]=1;}
        }
        Filter filter(books);
        for(int z=0;z<8;z++){
            char f;cin>>d>>f;
            filter.all.clear();
            for(int i=0;i<9;i++){
                int k,v;cin>>k;
                Row row(k);
                for(auto &x:row)cin>>x;
                filter.all.push_back(table(d,f,row,alphabet));
                for(int j=0;j<4;j++)cin>>v;
            }
            for(int j=0,v;j<7;j++)cin>>v;
            cout<<lang<<" "<<d<<" "<<f;
            filter.run(24);
        }
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
