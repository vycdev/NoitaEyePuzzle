#include "hash.hpp"
using Bundle=array<V,9>;
Bundle ys[48];
int origin[48][9],at[48][9],ans[48][1000][2],audit[48][1000][2];
struct Place{int k,p,r,a;};
struct Bucket{
    int first[2048]={};
    U code[49];int chain[49];
    void add(U u,int i){int b=u%2048;code[i]=u;chain[i]=first[b];first[b]=i;}
};
Bucket idx[9];
void input(){
    load();for(int i=1;i<140;i++)power[i]=power[i-1]*B;
    ifstream f(D+"power");
    for(int k=0;k<48;k++)for(int p=0;p<9;p++){
        int n;f>>origin[k][p]>>at[k][p]>>n;
        auto &q=ys[k][p];q.resize(n);for(int &x:q)f>>x;
        assert(f&&q[0]!=head&&adjacent_find(q.begin(),q.end())==q.end());
        idx[p].add(hashseq(q.data(),n),k+1);
    }
}
V stream(int r,const unsigned char*c,int mode){
    // mode 0 is H/T, 1 blind, 2 causal. Independent letter codes and parity.
    V z;int prev=-1,h=0,i=0;
    for(auto &w:book[r]){
        int state=0;
        for(int x:w){
            if(x==0||x==3||x==4)state|=1;
            if(x>=5&&x<8)state|=2;
            int u=x*3+(x<8||mode==1?0:mode==2?state%3:c[i]);
            h=u==prev?1-h:0;
            z.push_back(2*u+h);prev=u;
        }
        i++;
    }
    return z;
}
bool necessary(const int*x,const V&q){
    int seen[83]={},v[48]={};
    for(int j=0;j<int(q.size());j++){
        int t=x[j],g=q[j];
        if(t>=48)t=t/6*6;
        if(seen[g]&&seen[g]!=t+1)return false;
        seen[g]=t+1;
        if(t<48){
            if(v[t]&&v[t]!=g+1)return false;
            v[t]=g+1;
        }
    }
    return true;
}
void textScan(){
    vector<vector<Place>> list(50);
    vector<unsigned char> cs(nw);
    ifstream f(D+"classes",ios::binary);
    ofstream found(D+"Tfound");
    int retained=0;
    for(int t=0;t<1000;t++){
        f.read((char*)cs.data(),nw);assert(f);
        int pos=0;
        for(int r=0;r<50;r++){
            auto c=cs.data()+pos;pos+=book[r].size();
            if(t==0){
                auto b=stream(r,c,1),h=stream(r,c,0),online=stream(r,c,2);
                for(int k=0;k<48;k++)for(int p=0;p<9;p++){
                    auto &q=ys[k][p];int n=q.size();
                    if(origin[k][p]==r){
                        auto &s=k%2?online:h;
                        assert(conflict(s.data()+at[k][p],q).second==255);
                    }
                    for(int a=0;a+n<=int(b.size());a++)if(necessary(b.data()+a,q)){
                        list[r].push_back({k,p,r,a});retained++;
                    }
                }
            }
            for(int m=0;m<=(t==0);m++){
                auto z=encode(book[r],c,m);
                Index ix(z);
                for(int p=0;p<9;p++){
                    int n=ys[0][p].size();auto &bucket=idx[p];
                    ix.roll(n,[&](int a,U u,int d){
                        for(int i=bucket.first[u%2048];i;i=bucket.chain[i])if(bucket.code[i]==u&&d<=83){
                            auto &q=ys[i-1][p];
                            if(conflict(z.data()+a,q).second==255){
                                ans[i-1][t][m]++;
                                found<<i-1<<' '<<t<<' '<<m<<' '<<p<<' '<<r<<' '<<a<<'\n';
                            }
                        }
                    });
                }
                if(!list[r].empty()){
                    auto v=stream(r,c,m);
                    for(auto e:list[r]){
                        auto &q=ys[e.k][e.p];
                        if(firsts(v.data()+e.a,q.size())==firsts(q.data(),q.size()))audit[e.k][t][m]++;
                    }
                }
            }
        }
        for(int k=0;k<48;k++)for(int m=0;m<2;m++)assert(ans[k][t][m]==audit[k][t][m]);
    }
    ofstream o(D+"Tcounts");
    for(int k=0;k<48;k++)for(int t=0;t<1000;t++)o<<ans[k][t][0]<<' '<<ans[k][0][1]<<'\n';
    cout<<"T candidates "<<retained<<" "<<elapsed()<<endl;
}
string signature(const int*x,int l){
    string s;
    int seen[128]={},u=0;
    for(int j=l-1;j>=0;j--){
        if(!seen[x[j]])seen[x[j]]=++u;
        s.push_back(seen[x[j]]);
    }
    return s;
}
void wireScan(){
    ifstream f(D+"powerN",ios::binary);
    vector<V> all(48000);
    vector<unordered_map<U,V>> full(9);
    vector<unordered_map<string,V>> suffix(9);
    for(int k=0;k<48;k++)for(int t=0;t<1000;t++){
        int i=k*1000+t;
        auto &data=all[i];
        for(int p=0;p<9;p++){
            auto &y=ys[k][p];int n=y.size();
            V q=y;
            if(t)for(int &x:q)x=f.get();
            assert(f&&is_permutation(y.begin(),y.end(),q.begin())&&q[0]!=head&&adjacent_find(q.begin(),q.end())==q.end());
            full[p][hashseq(q.data(),n)].push_back(i);
            suffix[p][signature(q.data()+n-32,32)].push_back(i);
            data.insert(data.end(),q.begin(),q.end());
        }
    }
    assert(f.peek()==EOF);
    ofstream found(D+"Nfound");
    for(int r=0;r<50;r++)for(int m=0;m<2;m++){
        auto z=encode(book[r],nullptr,m);
        auto b=book[r];vector<unsigned char> cs;
        for(auto &w:b)cs.push_back(harmony(w));
        auto v=stream(r,cs.data(),m);
        Index ix(z);int start=0;
        for(int p=0;p<9;p++){
            int n=ys[0][p].size();
            ix.roll(n,[&](int a,U u,int){
                auto it=full[p].find(u);
                if(it==full[p].end())return;
                for(int i:it->second){
                    auto &s=all[i];V q(s.begin()+start,s.begin()+start+n);
                    if(conflict(z.data()+a,q).second==255){
                        ans[i/1000][i%1000][m]++;
                        found<<i/1000<<' '<<i%1000<<' '<<m<<' '<<p<<' '<<r<<' '<<a<<'\n';
                    }
                }
            });
            for(int a=0;a+n<=int(v.size());a++){
                auto it=suffix[p].find(signature(v.data()+a+n-32,32));
                if(it==suffix[p].end())continue;
                for(int i:it->second)if(firsts(v.data()+a,n)==firsts(all[i].data()+start,n))audit[i/1000][i%1000][m]++;
            }
            start+=n;
        }
    }
    ofstream o(D+"Ncounts");
    for(int k=0;k<48;k++)for(int t=0;t<1000;t++){
        for(int m=0;m<2;m++)assert(ans[k][t][m]==audit[k][t][m]);
        o<<ans[k][t][0]<<' '<<ans[k][t][1]<<'\n';
    }
    cout<<"N1 "<<elapsed()<<endl;
}
int main(int argc,char**argv){
    input();assert(argc==2);
    if(string(argv[1])=="T")textScan();else wireScan();
}
