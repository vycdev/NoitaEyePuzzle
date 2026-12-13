#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Costs=array<int,83>;

struct Decoder {
    Row seed,wire,parent,x;
    char f;
    string d;
    int n;
    Decoder(Row p,string word,string digits,char feedback):wire(p),f(feedback),d(digits),n(p.size()){
        for(char c:word)seed.push_back(c%83);
        for(int i=0;i<n;i++){
            int u=i-8+(d[i%4]-'0');
            parent.push_back(u);
            int shift=u<0?seed[u+7]:f=='x'?x[u]:wire[u];
            x.push_back((wire[i]+83-shift)%83);
        }
    }

    // Min cost to make x[start,end) clean, only its own ancestors can matter.
    int cost(int start,int end) const{
        vector<Costs> table(end+7);
        int check=0;
        for(int t=end-1;t>=0;t--){
            auto& child=table[t+7];
            int width=t>=start?30:83;
            int minimum=*min_element(child.begin(),child.begin()+width);
            int y=wire[t];
            auto& into=table[parent[t]+7];
            for(int u=0;u<83;u++){
                int exact=(y-u+83)%83;
                int penalty;
                if(f=='x'||width==83)penalty=minimum+1;
                else{
                    int least=1000;
                    for(int i=u;i<u+30;i++)least=min(least,child[i<83?i:i-83]);
                    penalty=least+1;
                }
                int msg=exact<width?min(penalty,child[f=='x'?exact:y]):penalty;
                // Check Bellman lower bound on every legal transition, and tightness.
                bool attained=false;
                for(int a=0;a<width;a++){
                    int b=(u+a)%83;
                    int implied=child[f=='x'?a:b]+(y!=b);
                    assert(implied>=msg);
                    attained|=implied==msg;
                }
                assert(attained);
                into[u]+=msg;
                if(parent[t]<0&&seed[parent[t]+7]==u)check+=msg;
            }
        }
        int total=0;
        for(int i=0;i<7;i++)total+=table[i][seed[i]];
        assert(check==total);
        return total;
    }

    // Exhaustive physical one-cell altered wires, direct seven-slot buffer.
    int single() const{
        int best=0;
        for(int t=0;t<n;t++)for(int delta=0;delta<83;delta++){
            int q[7];
            copy(seed.begin(),seed.end(),q);
            int s=0;
            for(int i=0;i<n;i++){
                int y=(wire[i]+(i==t?delta:0))%83;
                int a=(83+y-q[(i+d[i%4]-'1')%7])%83;
                q[i%7]=f=='x'?a:y;
                if(!delta)assert(a==x[i]);
                s=a<30?s+1:0;
                best=max(best,s);
            }
        }
        return best;
    }
};

int main(){
    vector<Row> packet(9);
    while(cin>>ws&&!cin.eof()){
        Row lengths;
        for(auto& row:packet){
            int n;cin>>n;row.resize(n);for(int& y:row)cin>>y;
            lengths.push_back(n);
        }
        sort(lengths.rbegin(),lengths.rend());
        for(string word:{"testme_","TESTME_"})for(char f:{'y','x'}){
            string d="1234";
            while(next_permutation(d.begin(),d.end())){
                Row minima(9,999);
                int maxone=0;
                for(auto& row:packet){
                    Decoder dec(row,word,d,f);
                    int n=row.size();
                    if(n>=lengths[1])maxone=max(maxone,dec.single());
                    for(int k=0;k<=8;k++){
                        int w=lengths[k];
                        for(int i=0;i<=n-w;i++)
                            minima[k]=min(minima[k],dec.cost(i,i+w));
                    }
                }
                assert((maxone>=lengths[1])==(minima[1]<=1));
                cout<<word<<" "<<f<<" "<<d<<" "<<maxone;
                for(int v:minima)cout<<" "<<v;
                cout<<endl;
            }
        }
    }
}
