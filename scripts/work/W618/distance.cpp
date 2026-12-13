#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <utility>
using namespace std;
using Row=vector<int>;
Row vowel;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
struct Book{
    Row id,left,right;int n=0;
    void add(Row x){
        int k=0;for(int v:x)k+=vowel[v];
        for(int j=0;j<int(x.size());j++){
            id.push_back(n);left.push_back(j<k);right.push_back(j>=int(x.size())-k);
        }
        n++;
    }
};
struct Best{
    int score=1000,start=-1;long long ties=0;
    void push(int k,int s){
        if(k<score){score=k;start=s;ties=0;}
        if(k==score){ties++;start=min(start,s);}
    }
};
struct Search{
    const Book& b;Row q,used;
    int a[83][2]={},balance[83]={},cuts[13],s,n;
    Best best;
    Search(const Book& book,Row y):b(book),q(y){
        for(int j=0;j<int(q.size());j++)if(count(q.begin(),q.end(),q[j])>1)used.push_back(j);
    }
    void forward(int i,int cost){
        if(i==n){best.push(cost,s);return;}
        for(int k=0;k<2;k++){
            const Row& x=k?b.right:b.left;
            int z=cost,j=cuts[i];
            while(j<cuts[i+1] && z<=best.score){
                int t=used[j++];int* d=a[q[t]];int v=x[s+t];
                z+=d[v]<d[1-v];d[v]++;
            }
            if(z<=best.score)forward(i+1,z);
            while(j>cuts[i]){int t=used[--j];--a[q[t]][x[s+t]];}
        }
    }
    void backward(int i,int cost){
        if(i<0){best.push(cost,s);return;}
        for(int k=0;k<2;k++){
            const Row& x=k?b.left:b.right;
            int z=cost,j=cuts[i+1];
            while(j>cuts[i] && z<=best.score){
                int t=used[--j],sign=2*x[s+t]-1;
                int& h=balance[q[t]];z+=(sign*h<0);h+=sign;
            }
            if(z<=best.score)backward(i-1,z);
            while(j<cuts[i+1]){int t=used[j++];balance[q[t]]-=2*x[s+t]-1;}
        }
    }
    Best scan(bool reverse,int limit){
        best=Best();
        for(s=0;s<limit;s++){
            n=b.id[s+q.size()-1]-b.id[s]+1;assert(n<=12);
            int i=0;
            for(int j=0;j<n;j++){
                cuts[j]=i;
                while(i<int(used.size()) && b.id[s+used[i]]==b.id[s]+j)i++;
            }
            cuts[n]=i;assert(i==int(used.size()));
            if(reverse)backward(n-1,0);else forward(0,0);
        }
        return best;
    }
    Best both(int limit){
        auto x=scan(false,limit),y=scan(true,limit);
        assert(x.score==y.score && x.ties==y.ties && x.start==y.start);return x;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    int v=find(vowel.begin(),vowel.end(),1)-vowel.begin(),c=find(vowel.begin(),vowel.end(),0)-vowel.begin();
    Book toy;toy.add({v,c,v,c});
    auto bad=Search(toy,{1,2,1,2}).both(1);
    assert(bad.score==2 && bad.ties==2);
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            for(int k=0;k<2;k++)for(int v:x)if(vowel[v]==(k^(count%2)))plant.push_back(v);
        }
        plant.resize(135);assert(Search(b,plant).both(1).score==0);
        for(int p=0;p<9;p++){
            auto z=Search(b,qs[p]).both(b.id.size()-qs[p].size()+1);
            cout<<r/50<<" "<<r%50+1<<" "<<p<<" "<<z.score<<" "<<z.ties<<" "<<z.start<<"\n";
        }
        cout.flush();
    }
    assert(cin);
}
