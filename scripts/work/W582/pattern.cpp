// Count windows with the exact aligned block partition, via previous
// occurrence distances and independently via explicit two-way tables.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Row=vector<int>;
Row readrow(){
    int n; cin>>n; Row x(n);
    for(int& v:x) cin>>v;
    return x;
}
Row blocks(const Row& x,int start,int stride){
    Row out;
    for(int j=start;j+1<(int)x.size();j+=stride)
        out.push_back(83*x[j]+x[j+1]);
    return out;
}
Row prevs(const Row& x,int stride){
    Row last(6889*stride,-10000000),d;
    for(int i=0;i<(int)x.size();++i){
        int key=x[i]+(i%stride)*6889;
        if(x[i]<0) { d.push_back(10000000); continue; }
        d.push_back((i-last[key])/stride);
        last[key]=i;
    }
    return d;
}
int main(){
    ios::sync_with_stdio(false);
    vector<Row> panels,books;
    for(int i=0;i<9;i++) panels.push_back(readrow());
    for(int i=0;i<50;i++) books.push_back(readrow());
    int seen[6889]={},plain[6889]={},epoch=0;
    for(int s=0;s<2;s++) for(const Row& w:panels){
        Row target=blocks(w,s,2),d=prevs(target,1);
        int valid=0,hits=0,plants=0,first=-1,book=-1,k=0;
        for(const Row& x:books){
            ++k;
            Row tokens=blocks(x,0,1),p=prevs(tokens,2);
            Row holes(1,0);
            for(int v:x) holes.push_back(holes.back()+(v<0));
            for(int i=0;i+(int)w.size()<=(int)x.size();i++){
                if(holes[i]!=holes[i+w.size()]) continue;
                valid++;
                bool same=true,bij=true;
                for(int j=0;j<(int)d.size();j++){
                    int a=p[i+s+2*j],b=d[j];
                    if(a!=b && min(a,b)<=j){same=false;break;}
                }
                // Independent direct scan right to left, reversed radix,
                // using latest-position equality on both streams.
                epoch+=100;
                for(int j=(int)target.size()-1;j>=0;j--){
                    int t=s+2*j;
                    int u=x[i+t]+83*x[i+t+1],v=w[t]+83*w[t+1];
                    if(max(epoch,seen[u])!=max(epoch,plain[v])){bij=false;break;}
                    seen[u]=plain[v]=epoch+1+j;
                }
                assert(bij==same);
                if(same){
                    if(!hits){first=i;book=k;}
                    hits++;
                }
                if(i==0){
                    Row plant;
                    for(int j=0;j<(int)target.size();j++)
                        plant.push_back((7*tokens[i+s+2*j]+5)%6889);
                    Row sig=prevs(plant,1);
                    for(int j=0;j<(int)sig.size();j++){
                        int a=p[i+s+2*j];
                        assert(sig[j]==a || min(sig[j],a)>j);
                    }
                    plants++;
                }
            }
        }
        cout<<valid<<' '<<hits<<' '<<plants<<' '<<book<<' '<<first<<'\n';
        fill_n(seen,6889,0);fill_n(plain,6889,0);epoch=0;
    }
}
