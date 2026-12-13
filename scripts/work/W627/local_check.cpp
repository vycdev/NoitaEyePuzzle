// Second implementation. Direct per-slot rank charges and Pareto pruning.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Matrix=vector<Row>;
using Costs=array<unsigned char,83>;
using Rank=__uint128_t;
struct Term{int slot;Costs loss;};
using Tape=vector<Term>;
Tape tabulate(const Row &row,string d,char f){
    Tape tape(row.size());
    for(int lane=0;lane<5;lane++){
        Row seq;
        for(int t=0;t<int(row.size());t++)if(d[t%d.size()]%5==lane)seq.push_back(t);
        for(int h=0;h<9;h++)for(int s=0;s<83;s++){
            int y=s;
            for(int j=h;j<int(seq.size());j+=9){
                int t=seq[j],p=(row[t]+83-y)%83;
                y=f=='C'?row[t]:p;
                tape[t].slot=h*5+lane;
                tape[t].loss[s]=p<30?0:(string_view("!\"'(),-.:;?").find(char(p+3))!=string_view::npos?1:12);
            }
        }
    }
    return tape;
}
struct Interval{
    int tag;
    Costs loss[45]={};
    Rank clean[45]={},valid[45]={};
    int mincost=0;
    Interval(const Tape& tape,int panel,int t,int m):tag(panel*1000+t){
        for(int u=t;u<t+m;u++){
            auto &a=tape[u];
            for(int x=0;x<83;x++)loss[a.slot][x]+=a.loss[x];
        }
        for(int j=0;j<45;j++){
            mincost+=*min_element(loss[j].begin(),loss[j].end());
            for(int x=0;x<83;x++){
                if(!loss[j][x])clean[j]|=Rank(1)<<x;
                if(loss[j][x]<12)valid[j]|=Rank(1)<<x;
            }
        }
    }
};
using V=array<int,3>;
void pareto(vector<V>& live,V v){
    for(auto a:live)if(a[0]<=v[0]&&a[1]<=v[1]&&a[2]<=v[2])return;
    live.erase(remove_if(live.begin(),live.end(),[&](V a){return v[0]<=a[0]&&v[1]<=a[1]&&v[2]<=a[2];}),live.end());
    live.push_back(v);
}
bool valid(const Interval &a,const Interval &b,const Interval &c,int k){
    vector<V> states={V{}};
    for(int j=0;j<45;j++){
        if(a.clean[j]&b.clean[j]&c.clean[j])continue;
        if(!(a.valid[j]&b.valid[j]&c.valid[j]))return false;
        vector<V> moves,combined;
        for(int s=0;s<83;s++){
            V x={a.loss[j][s],b.loss[j][s],c.loss[j][s]};
            if(*max_element(x.begin(),x.end())<=k)pareto(moves,x);
        }
        for(auto x:moves)for(auto y:states){
            V z={x[0]+y[0],x[1]+y[1],x[2]+y[2]};
            if(*max_element(z.begin(),z.end())<=k)pareto(combined,z);
        }
        if(combined.empty())return false;
        states.swap(combined);
    }
    return true;
}
bool necessary(const Interval& x,const Interval& y,int k){
    int paid=0;
    for(int j=0;j<45;j++){
        if(x.clean[j]&y.clean[j])continue;
        if(!(x.valid[j]&y.valid[j]))return false;
        int v=100;
        for(int s=0;s<83;s++)v=min(v,x.loss[j][s]+y.loss[j][s]);
        paid+=v;
        if(paid>2*k)return false;
    }
    return true;
}
long long tested=0;
void exclude(vector<Tape>& data,int m,int k){
    vector<Interval> pool;
    for(int i=0;i<9;i++){
        for(int t=0;t+m<=int(data[i].size());t++){
            Interval x(data[i],i,t,m);
            if(x.mincost<=k)pool.push_back(x);
        }
    }
    for(auto &b:pool){
        if(b.tag<1000 || b.tag>=8000)continue;
        Row left,right;
        for(int j=0;j<int(pool.size());j++){
            auto &a=pool[j];
            if(b.tag/1000==a.tag/1000 || !necessary(a,b,k))continue;
            (a.tag<b.tag?left:right).push_back(j);
        }
        for(int x:left)for(int y:right){
            tested++;
            assert(!valid(pool[x],b,pool[y],k));
        }
    }
}
int main(){
    auto start=chrono::steady_clock::now();
    ifstream receipts("results/work/W627/local.txt");
    string tag,d,f;
    int r,h;
    int top[]={29,55,26,50,31,57,32,54};
    int lengths=0;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix rows(r);
        for(auto &v:rows){int n;cin>>n;v.resize(n);for(int &x:v)cin>>x;}
        if(tag!="012345678")continue;
        for(int z=0;z<8;z++){
            receipts>>d>>f;
            vector<Tape> data;
            for(auto &row:rows)data.push_back(tabulate(row,d,f[0]));
            for(int divisor:{20,10}){
                int m;receipts>>m;
                vector<Interval> witness;
                for(int j=0,u;j<3;j++){
                    receipts>>u;
                    witness.emplace_back(data[u/1000],u/1000,u%1000,m);
                }
                assert(valid(witness[0],witness[1],witness[2],m/divisor));
                for(int n=m+1;n<=top[z];n++){exclude(data,n,n/divisor);lengths++;}
            }
            int ignored;receipts>>ignored;
        }
        break;
    }
    cout<<lengths<<" "<<tested<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
