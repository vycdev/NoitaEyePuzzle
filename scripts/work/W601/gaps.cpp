// Graph is the checked weighted matching implementation from W596.
#include "graph.h"
#include <set>
struct Search {
    string key, t;
    int n,m,len[3],pos[3],start[3],last,p;
    int letters[128],ranks[83],links[128];
    int bits[3][256],possible[4];
    int best=99,high=0;
    long long count=0,total=0;
    bool log;
    void score(const V& x,int mask) {
        string left,flags;
        V right;
        for(int j=0;j<n;j++)for(int k=0;k<len[j];k++) {
            int a=t[pos[j]+k],b=x[start[j]+k];
            if(letters[a]==b)flags+='1';
            else if(letters[a]!=-1 || ranks[b]!=-1)flags+='0';
            else {left+=char(a);right.push_back(b);flags+='?';}
        }
        array<string,3> kept;
        assert(left.size()<=50 && set<char>(left.begin(),left.end()).size()<=26);
        Graph(left,right).solve(kept);
        int h=0;
        for(char& c:flags)if(c=='?')c=kept[0][h++];
        int loss=std::count(flags.begin(),flags.end(),'0');
        best=min(best,loss);
        if(log){
            cout<<"row "<<key<<" "<<p<<" "<<last<<" "<<mask<<" "<<flags;
            for(int j=0;j<n;j++)cout<<" "<<start[j];
            cout<<"\n";
        }
    }
    void visit(const V& x,int j,int lo,int hit) {
        if(j==n) {
            int k=__builtin_popcount(hit);
            high=max(high,k);
            if(k>=4){count++;score(x,hit);}
            return;
        }
        int upper=last-m+pos[j];
        for(int i=lo;i<=upper;i++){
            int next=hit|bits[j][i];
            if(__builtin_popcount(next|possible[j+1])<min(4,high+1))continue;
            start[j]=i;
            visit(x,j+1,i+len[j],next);
        }
    }
    void scan(const V& x) {
        assert(x.size()<256);
        for(last=m+1;last+int(t.size())-m<=int(x.size());last++){
            fill_n(letters,128,-1);fill_n(ranks,83,-1);fill_n(links,128,0);
            bool ok=true;
            for(int k=m;k<int(t.size());k++){
                int a=t[k],b=x[last+k-m];
                if((letters[a]>=0 && letters[a]!=b)||(ranks[b]>=0 && ranks[b]!=a)){ok=false;break;}
                letters[a]=b;ranks[b]=a;links[a]|=1<<(k-m);
            }
            if(!ok)continue;
            long long ways=1;
            for(int j=1;j<=n;j++)ways=ways*(last-m-1+j)/j;
            total+=ways;
            possible[n]=0;
            for(int j=n-1;j>=0;j--){
                possible[j]=possible[j+1];
                for(int i=1+pos[j];i<=last-m+pos[j];i++){
                    int bit=0;
                    for(int k=0;k<len[j];k++){
                        int a=t[pos[j]+k];
                        if(letters[a]==x[i+k])bit|=links[a];
                    }
                    bits[j][i]=bit;
                    possible[j]|=bit;
                }
            }
            visit(x,0,1,0);
        }
    }
};
int main(){
    ios::sync_with_stdio(false);
    int id,panels,patterns;
    while(cin>>id>>panels>>patterns){
        vector<V> xs(panels);
        for(auto& x:xs){int size;cin>>size;x.resize(size);for(auto& u:x)cin>>u;}
        Search s;
        s.log=id==0;
        while(patterns--){
            cin>>s.key>>s.t>>s.n;
            s.m=0;
            for(int j=0;j<s.n;j++){
                s.pos[j]=s.m;cin>>s.len[j];s.m+=s.len[j];
            }
            for(s.p=0;s.p<panels;s.p++)s.scan(xs[s.p]);
        }
        cout<<"out "<<id<<" "<<s.total<<" "<<s.count<<" "<<s.high<<" "<<s.best<<"\n";
    }
}
