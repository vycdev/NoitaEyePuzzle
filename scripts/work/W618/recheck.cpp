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
Row vowel;
struct L{
    vector<Row> forms;
    int n,start;
    L(Row x,int s):n(x.size()),start(s){
        // Ten exact orders, then all their cyclic shifts with duplicates removed.
        for(int a=0;a<10;a++){
            Row ids;
            for(int j=0;j<n;++j)ids.push_back(j);
            if(a<8){
                auto key=[&](int i){
                    int side=(a&1)^vowel[x[i]];
                    int col=(a&(2<<side))?-i:i;
                    return make_pair(side,col);
                };
                sort(ids.begin(),ids.end(),[&](int i,int j){return key(i)<key(j);});
            }else if(a==9)reverse(ids.begin(),ids.end());
            Row u;for(int i:ids)u.push_back(x[i]);
            forms.push_back(u);
        }
        for(int a=0;a<10;a++)for(int j=1;j<n;j++){
            Row u;
            for(int i=0;i<n;i++)u.push_back(forms[a][(i+j)%n]);
            forms.push_back(u);
        }
        sort(forms.begin(),forms.end());forms.erase(unique(forms.begin(),forms.end()),forms.end());
    }
};
struct Book{
    vector<L> lines;Row id;
    void add(Row x){
        lines.emplace_back(x,id.size());
        for(int v:x)id.push_back(lines.size()-1);
    }
};
struct Check{
    const Book& b;
    const Row& q;
    int s,base,N,lo[12],hi[12],used[12],ok[12][256],val[135],parent[135];
    Check(const Book& book,const Row& query):b(book),q(query){
        for(int i=0;i<int(q.size());i++)parent[i]=find(q.begin(),q.end(),q[i])-q.begin();
    }
    bool local(int start){
        s=start;base=b.id[s];N=b.id[s+q.size()-1]-base+1;assert(N<=12);
        // Full lines first, each repeat compared to its first occurrence within this line.
        for(int h=0;h<N;h++){
            int i=(h+1)%N;auto& line=b.lines[base+i];
            int off=s-line.start;
            lo[i]=max(0,-off);hi[i]=min(int(q.size()),line.n-off);
            int pairs=0,left[135],right[135];
            for(int j=lo[i];j<hi[i];j++){
                int k=parent[j];
                if(k<lo[i])k=find(q.begin()+lo[i],q.begin()+j,q[j])-q.begin();
                if(k!=j){left[pairs]=off+j;right[pairs++]=off+k;}
            }
            used[i]=0;assert(line.forms.size()<=256);
            for(int k=0;k<int(line.forms.size());k++){
                auto& z=line.forms[k];int j=0;
                while(j<pairs && z[left[j]]==z[right[j]])j++;
                if(j==pairs)ok[i][used[i]++]=k;
            }
            if(!used[i])return false;
        }
        return true;
    }
    bool join(int i){
        if(i==N)return true;
        auto& line=b.lines[base+i];
        for(int k=0;k<used[i];k++){
            auto& z=line.forms[ok[i][k]];bool agree=true;
            for(int j=lo[i];j<hi[i];j++){
                val[j]=z[j+s-line.start];
                if(val[j]!=val[parent[j]]){agree=false;break;}
            }
            if(agree && join(i+1))return true;
        }
        return false;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;b.lines.reserve(count);
        while(count--)b.add(readrow());
        Row planted;
        for(auto& line:b.lines){
            auto& z=line.forms[(line.start+17)%line.forms.size()];
            planted.insert(planted.end(),z.begin(),z.end());
        }
        planted.resize(135);
        Check positive(b,planted);assert(positive.local(0)&&positive.join(0));
        for(int p=0;p<9;p++){
            Check c(b,qs[p]);int local=0,full=0;
            for(int s=0;s+int(qs[p].size())<=int(b.id.size());s++)
                if(c.local(s)){local++;full+=c.join(0);}
            cout<<r/50<<" "<<r%50+1<<" "<<p<<" "<<local<<" "<<full<<"\n";
        }
    }
    assert(cin);
}
