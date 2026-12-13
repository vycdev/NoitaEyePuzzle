// Second route: forward layered shortest paths, increasing source times
// during the first 18 visits (at most one lane can have used feedback).
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <fstream>
#include <functional>
#include <array>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Matrix=vector<V>;
const int stop=9000;
struct Clock {
    int used=0,full=0;
};
Clock flags[100000];
int forward(const Matrix& feed,const Matrix &seed,int mask,int through){
    const int size=100000;
    V old(size,stop),now(size);
    old[0]=0;
    Matrix hist;
    bool trace=through<0;
    if(trace)hist.push_back(old);
    int n=seed.size();
    // Before visit ten there cannot be any feedback. From then on
    // represent last predecessor + 1 in the leading coordinate.
    for(int t=0;t<n;t++){
        int layers=old.size()/size;
        int newlayers=t>=9 && t+1<through ? t-7 : 1;
        now.assign(size*newlayers,stop);
        V low(t+1,stop);
        for(int i=t-9;i>=0;i--)low[i]=min(low[i+1],feed[t][i]);
        for(int l=0;l<layers;l++){
            int out=(newlayers==1?0:l*size);
            int off=l*size;
            for(int j=0,stride=1;j<5;j++,stride*=10){
                for(int start=0;start<size;start+=10*stride)
                    for(int d=0;d<9;d++){
                        int delta=seed[t][9*j+((mask&(1<<j))?8-d:d)];
                        int left=start+stride*d;
                        for(int m=left;m<left+stride;m++)
                            now[out+m+stride]=min(now[out+m+stride],old[off+m]+delta);
                    }
            }
            if(t<9)continue;
            for(int m=0;m<size;m++){
                int v=old[off+m];
                if(v==stop || !flags[m].full)continue;
                if(t<through){
                    for(int u=l;u<=t-9;u++){
                        int k=newlayers==1?m:(u+1)*size+m;
                        now[k]=min(now[k],v+feed[t][u]);
                    }
                } else {
                    int z=flags[m].full>1?0:t-flags[m].used;
                    assert(z>=0);
                    now[m]=min(now[m],v+low[z]);
                }
            }
        }
        now.swap(old);
        if(trace)hist.push_back(old);
    }
    int best=*min_element(old.begin(),old.end());
    if(trace){
        // Mark only vertices belonging to an optimal path. Traverse the
        // first 18 steps backwards, requiring each feedback to price its
        // true source. Only one lane can have gone past nine by then.
        V live(size);
        for(int m=0;m<size;m++)live[m]=(old[m]==best);
        auto back=[&](int t,int m,auto visit){
            int d=hist[t+1][m];
            for(int j=0,k=1;j<5;j++,k*=10){
                int pos=(m/k)%10;
                if(pos && hist[t][m-k]+seed[t][j*9+((mask>>j)&1?9-pos:pos-1)]==d)
                    visit(m-k,j,pos,0);
            }
            if(flags[m].full && flags[m].used<=t){
                int lo=flags[m].full>1?0:t-flags[m].used;
                int fee=d-hist[t][m];
                for(int u=lo;u<=t-9;u++)if(feed[t][u]==fee){
                    visit(m,-1,lo+1,fee);break;
                }
            }
        };
        for(int t=n-1;t>=18;t--){
            V prior(size);
            for(int m=0;m<size;m++)if(live[m])
                back(t,m,[&](int prev,int,int,int){prior[prev]=1;});
            live.swap(prior);
        }
        array<int,10> due{},charge{};
        due.fill(-1);
        long long calls=0;
        function<void(int,int,int)> check=[&](int t,int m,int lane){
            calls++;
            assert(t>=0);
            back(t,m,[&](int prev,int j,int pos,int fee){
                if(j<0){
                    int a=0;
                    for(int k=m;k%10!=9;k/=10)a++;
                    assert(a<5 && pos<=9);
                    due[pos]=t;charge[pos]=fee;
                    check(t-1,prev,a);
                    due[pos]=-1;
                }else {
                    if(j==lane && due[pos]>=0){
                        int end=due[pos];
                        if(end-t<9 || feed[end][t]!=charge[pos])return;
                    }
                    check(t-1,prev,lane);
                }
            });
        };
        for(int m=0;m<size;m++)if(live[m])check(17,m,-1);
        cout<<"reverse "<<mask<<" "<<calls<<endl;
    }
    return best;
}
int main(){
    auto start=chrono::steady_clock::now();
    for(int i=0;i<100000;i++)for(int x=i;x;x/=10){
        flags[i].used+=x%10;flags[i].full+=x%10==9;
    }
    string tag,d,f,id;
    int r,h;
    ifstream ref("results/work/W627/order.txt");
    while(cin>>tag>>r>>h>>d>>f){
        Matrix rows(r);
        int n=0;
        for(auto &row:rows){
            int k;cin>>k;
            n=max(n,k);row.resize(k);for(int &x:row)cin>>x;
        }
        if(tag!="014" && tag!="018" && tag!="EN0" && tag!="FI40" && tag!="conflict")continue;
        int base;
        ref>>id>>base;
        assert(tag==id);
        V price(n);
        if(tag=="014" || tag=="018"){
            ifstream dual("results/work/W627/fixed.txt");
            string line;
            while(dual>>id){
                if(id==tag)break;
                getline(dual,line);
            }
            int v;
            dual>>id>>v;
            assert(id=="C");
            for(int j=0;j<n;j++)dual>>v;
            for(int &x:price){dual>>v;x=-v/10000;}
            if(tag=="018")price[1]++;
        }
        assert(accumulate(price.begin(),price.end(),0)==base);
        Matrix seed(n,V(45)),feed(n,V(n));
        string all="eyespot_aeyespot_beyespot_ceyespot_deyespot_e";
        for(int t=0;t<n;t++){
            feed[t]=price;
            for(auto &row:rows)if(t<int(row.size())){
                bool good[83]={};
                for(int b=0;b<30;b++)good[(row[t]+83-b)%83]=true;
                for(int u=0;u<t;u++)feed[t][u]+=!good[row[u]];
                for(int j=0;j<45;j++)seed[t][j]+=!good[all[j]%83];
            }
        }
        for(int m=0;m<(h?32:1);m++){
            int bound;ref>>bound;
            assert(forward(feed,seed,m,0)==bound+base);
            if(tag=="018" && bound==31)
                {
                    cout<<m<<" "<<forward(feed,seed,m,18)-base<<endl;
                    forward(feed,seed,m,-1);
                }
        }
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
