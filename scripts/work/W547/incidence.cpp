#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using V=vector<int>;
using Rows=vector<V>;
V read(istream& f){int n;f>>n;V x(n);for(int&v:x)f>>v;assert(f);return x;}
// Expanded line identifiers repeated once per word of this edge type.
Rows membership(const V& x,int a,const V& ids){
    map<int,V> table;
    for(int i=0;i<int(ids.size());i++)table[x[a+i]].push_back(ids[i]);
    Rows out;for(auto& it:table)out.push_back(it.second);
    sort(out.begin(),out.end());
    return out;
}
// Exact histogram of base-27 column vectors, sparse scratch, no hashes.
V counts(const V& x,int a,const V& sizes){
    static int digits[10000];
    int factor=1,start=a;
    for(int n:sizes){
        for(int i=0;i<n;i++)digits[x[a++]]+=factor;
        factor*=27;
    }
    V result;
    for(int i=start;i<a;i++){
        int& v=digits[x[i]];
        if(v){result.push_back(v);v=0;}
    }
    sort(result.begin(),result.end());
    return result;
}
int unique_count(const V& x,int a,int n){
    static int prev[10000],clock;
    clock++;
    int k=0;
    for(int i=a;i<a+n;i++)if(prev[x[i]]!=clock){prev[x[i]]=clock;k++;}
    return k;
}
bool inside(const V& x,int start,const V& y,const V& ids,const V& cuts,int& interior){
    int n=y.size(),left=ids[start],right=ids[start+n-1];
    assert(left+1<right);
    int l=cuts[left+1],r=cuts[right];
    int a=l-start,b=start+n-r;
    for(int t=left+1;t<right;t++){
        int q=cuts[t],w=cuts[t+1]-q;
        if(unique_count(x,q,w)!=unique_count(y,q-start,w))return false;
    }
    V mid(ids.begin()+l,ids.begin()+r);
    if(membership(x,l,mid)!=membership(y,a,mid))return false;
    interior++;
    V all(ids.begin()+start,ids.begin()+start+n);
    auto target=membership(y,0,all);
    int nl=l-cuts[left],nr=cuts[right+1]-r;
    assert(max(nl,nr)<20);
    for(int i=0;i<(1<<nl);i++)if(__builtin_popcount(i)==a){
        V tape;
        for(int j=0;j<nl;j++)if(i>>j&1)tape.push_back(x[cuts[left]+j]);
        tape.insert(tape.end(),x.begin()+l,x.begin()+r);
        for(int k=0;k<(1<<nr);k++)if(__builtin_popcount(k)==b){
            tape.resize(n-b);
            for(int j=0;j<nr;j++)if(k>>j&1)tape.push_back(x[r+j]);
            if(membership(tape,0,all)==target)return true;
        }
    }
    return false;
}
void controls(){
    mt19937 g(547);
    for(int trial=0;trial<500;trial++){
        V sizes{2,3,2},ids{0,0,1,1,1,2,2},x(7),y(7);
        for(auto&v:x)v=g()%4;
        for(auto&v:y)v=g()%4;
        V a=x;
        auto eq=[&](V u,V v){
            for(int i=0;i<7;i++)for(int j=0;j<i;j++)if((u[i]==u[j])!=(v[i]==v[j]))return false;
            return true;
        };
        bool ok=false;
        for(int u=0;u<2;u++){
            swap(a[0],a[1]);
            for(int v=0;v<2;v++){
                swap(a[5],a[6]);
                sort(a.begin()+2,a.begin()+5);
                do{ok|=eq(a,y);}while(next_permutation(a.begin()+2,a.begin()+5));
            }
        }
        assert((counts(x,0,sizes)==counts(y,0,sizes))==ok);
        assert((membership(x,0,ids)==membership(y,0,ids))==ok);
        int hit=0;
        assert(inside(x,0,y,ids,{0,2,5,7},hit)==ok);
    }
}
int main(){
    controls();
    ifstream f("generated/work_W547/free.in");
    Rows eye,y,width;
    for(int i=0;i<9;i++)eye.push_back(read(f));
    int m,h;f>>m;cin>>h;assert(m==h);
    for(int i=0;i<m;i++){
        int p,a,n;f>>p>>a>>n;
        y.emplace_back(eye[p].begin()+a,eye[p].begin()+a+n);
        V w(3);for(int& q:w)cin>>q;
        width.push_back(w);
        int groups;cin>>groups;while(groups--)read(cin);
        assert(accumulate(w.begin(),w.end(),0)==n);
    }
    for(int z=0;z<4;z++){
        vector<array<int,7>> stats(m*2);
        for(int run=1;run<=50;run++){
            V lens=read(cin),ids,cuts{0};
            for(int v:lens){ids.insert(ids.end(),v,cuts.size()-1);cuts.push_back(ids.size());}
            V x(ids.size());
            for(int k=0;k<2;k++){
                for(int&v:x){cin>>v;assert(v>=0&&v<10000);}
                assert(cin);
                for(int w=0;w<m;w++){
                    int n=y[w].size();
                    V phys;
                    for(int i=0;i<3;i++)phys.insert(phys.end(),width[w][i],i);
                    auto target=counts(y[w],0,width[w]);
                    auto expanded=membership(y[w],0,phys);
                    auto& d=stats[2*w+k];
                    for(int a=0;a+n<=int(x.size());a++){
                        d[0]++;
                        int b=a+width[w][0],c=b+width[w][1];
                        bool packed=ids[a]==int(lower_bound(cuts.begin(),cuts.end(),a)-cuts.begin())
                            && ids[b]!=ids[b-1] && ids[c]!=ids[c-1] && (a+n==int(x.size())||ids[a+n]!=ids[a+n-1]);
                        d[1]+=packed;
                        d[3]+=inside(x,a,y[w],ids,cuts,d[2]);
                        bool valid=counts(x,a,width[w])==target;
                        bool replay=unique_count(x,a,n)==int(expanded.size()) && membership(x,a,phys)==expanded;
                        assert(valid==replay);
                        d[4]+=valid;d[5]+=valid&&packed;
                        d[6]+=int(unique_count(x,a,n)==int(target.size()));
                    }
                }
            }
        }
        for(auto& d:stats){for(int v:d)cout<<v<<" ";cout<<endl;}
    }
}
