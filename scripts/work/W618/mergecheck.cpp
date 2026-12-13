#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;
using Row=vector<int>;
Row vowel;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
struct Verse{
    Row x,y;int start,n;
    Verse(Row z,int i):start(i),n(z.size()){
        for(int v:z)(vowel[v]?x:y).push_back(1<<v);
        assert(n<48);
    }
};
struct Book{
    vector<Verse> lines;Row ids;
    void add(Row x){
        lines.emplace_back(x,ids.size());
        for(int v:x)ids.push_back(lines.size()-1);
    }
};
struct Grid{
    unsigned allow[48],letters[48];
    int v[48],c[48],a,b;
    signed char memo[48][48];
    // From suffix lengths i,j, can any completion reach the end?
    // Visit every successful outgoing edge, including both choices on ties.
    bool visit(int i,int j){
        if(!i && !j)return true;
        auto& m=memo[i][j];if(m!=-1)return m;
        int k=i+j-1;
        m=0;
        if(i && (allow[k]&v[i-1]) && visit(i-1,j)){
            letters[k]|=v[i-1];m=1;
        }
        if(j && (allow[k]&c[j-1]) && visit(i,j-1)){
            letters[k]|=c[j-1];m=1;
        }
        return m;
    }
    bool paths(const Verse& line){
        a=line.x.size();b=line.y.size();
        copy(line.x.begin(),line.x.end(),v);copy(line.y.begin(),line.y.end(),c);
        fill_n(letters,a+b,0u);
        bool any=false;
        for(int h=0;h<4;h++){
            if(h%2)reverse(v,v+a);else reverse(c,c+b);
            memset(memo,-1,sizeof(memo[0])*(a+1));
            any|=visit(a,b);
        }
        return any;
    }
};
bool check(const Book& book,const Row& q,int s){
    unsigned possible[83];fill_n(possible,83,~0u);
    int end=s+q.size();
    Grid z;
    bool change;
    do{
        change=false;
        for(int r=book.ids[end-1];r>=book.ids[s];--r){
            auto& line=book.lines[r];
            int begin=line.start;
            for(int t=0;t<line.n;t++){
                int k=begin+t;
                z.allow[t]=(k<s||k>=end)?~0u:possible[q[k-s]];
            }
            if(!z.paths(line))return false;
            for(int j=max(s,begin);j<min(end,begin+line.n);j++){
                unsigned& opt=possible[q[j-s]];
                unsigned old=opt;
                opt&=z.letters[j-begin];
                if(!opt)return false;
                change|=opt!=old;
            }
        }
    }while(change);
    return true;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            if(count%2)reverse(x.begin(),x.end());
            plant.insert(plant.end(),x.begin(),x.end());
        }
        plant.resize(135);assert(check(b,plant,0));
        for(int p=0;p<9;p++){
            auto& q=qs[p];int hits=0,first=-1;
            for(int s=0;s+int(q.size())<=int(b.ids.size());s++)
                if(check(b,q,s)){if(!hits)first=s;hits++;}
            cout<<r/50<<" "<<r%50+1<<" "<<p<<" "<<hits<<" "<<first<<"\n";
        }
        cout.flush();
    }
    assert(cin);
}
