#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
using namespace std;
using Row=vector<int>;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
int check(const Row& x,int s,const Row& q,const Row& parent){
    // One edge to earliest occurrence per repeated rank, versus all pairs.
    int n=q.size(),k=n;
    for(int i=0;i<n;++i)if(x[s+parent[i]]!=x[s+i]){k=i;break;}
    for(int i=0;i<n;++i) for(int j=0;j<i;++j) if(q[j]==q[i] && x[s+j]!=x[s+i]){
        assert(k==i);return k;
    }
    assert(k==n);return k;
}
Row parents(const Row& q){
    Row p;
    for(int v:q)p.push_back(find(q.begin(),q.end(),v)-q.begin());
    return p;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Row vowel=readrow();vector<Row> qs(9);
    for(auto& q:qs)q=readrow();
    int cases;cin>>cases;
    for(int i=0;i<cases;i++){
        Row x=readrow(),q=readrow();int s;cin>>s;
        if(i%2==0){
            for(int& v:x)v/=2;
            auto p=parents(q);
            assert(check(x,s,q,p)==int(q.size()));
            int j=q.size()-1;while(p[j]==j)--j;
            x[s+j]=127;
            assert(check(x,s,q,p)==j);
        }
    }
    for(int l=0;l<2;l++)for(int r=1;r<=50;r++){
        int n;cin>>n;
        vector<Row> lines(n),form(5);
        Row id;
        vector<unsigned> masks;
        for(int i=0;i<n;i++){
            Row x=readrow();lines[i]=x;
            unsigned mask=0;
            for(int v:x){id.push_back(i);mask|=1u<<v;}
            masks.push_back(mask);
            for(int a=0;a<5;a++){
                Row z=x;
                if(a<4){
                    auto split=stable_partition(z.begin(),z.end(),[&](int v){return vowel[v]==1-a/2;});
                    if(a%2)reverse(split,z.end());
                }
                form[a].insert(form[a].end(),z.begin(),z.end());
            }
        }
        for(int p=0;p<9;p++){
            auto& q=qs[p];int m=q.size(),N=int(id.size())-m+1;
            auto parent=parents(q);
            int hi[3]={},pos[3]={};
            for(int s=0;s<N;s++){
                int a=id[s],b=id[s+m-1],freq[32]={};unsigned mask=0;
                for(int i=a;i<=b;i++){
                    mask|=masks[i];for(int v:lines[i])freq[v]++;
                }
                int t=0,u=0,v=0;
                for(int j=0;j<32;j++){
                    t+=min(2,freq[j]);u+=min(2,freq[j]+int(freq[j]==1 && (s==0||id[s-1]!=a) && ((masks[a]>>j)&1)));
                    v+=2*(freq[j]>0);
                }
                assert(v==2*__builtin_popcount(mask) && t<=u && u<=v);
                int vals[]={t,u,v};
                for(int k=0;k<3;k++) if(vals[k]>hi[k]){hi[k]=vals[k];pos[k]=s;}
            }
            cout<<l<<" "<<r<<" "<<p<<" "<<N;
            for(int k=0;k<3;k++)cout<<" "<<hi[k]<<" "<<pos[k];
            for(auto& x:form){
                int hits=0,best=0,where=-1;
                for(int s=0;s<N;s++){
                    int k=check(x,s,q,parent);
                    if(k>best){best=k;where=s;}
                    hits+=k==m;
                }
                cout<<" "<<hits<<" "<<best<<" "<<where;
            }
            cout<<"\n";
        }
    }
    assert(cin);
}
