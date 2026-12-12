#include "index.hpp"
#include "spots.hpp"
using Lines=vector<vector<int>>;
Lines lines[2];
int R=1;
int minimum[3]={999,999,999};
// Index the currently active line's canonical first occurrences.
// Upon success test cyclic reuse against the full pair relation.
bool segment(const B* x,const B* y,const int* id,const int* q,int n){
    B lp[9][40]={},gp[9][83]={};
    int base=0;
    for(int j=0;j<n;++j){
        if(j&&id[j]!=id[j-1])base=j;
        int h=q[j];
        auto& a=lp[h][x[j]];
        auto& b=gp[h][y[j]];
        if(a!=b&&max(a,b)>base)return false;
        a=b=j+1;
    }
    return true;
}
bool replay(const B* x,const B* y,const int* id,int n,const Book& k,char t,int m,int r){
    int seen[136][9]={},link[136],q=0;
    for(int j=0;j<n;++j){
        auto& head=seen[id[j]%r][q];
        for(int i=head;i;i=link[i-1])
            if((x[j]==x[i-1])!=(y[j]==y[i-1]))return false;
        link[j]=head;
        head=j+1;
        if(k.step(x[j],t)&&++q==m)q=0;
    }
    return true;
}
void setup(){
    ifstream f(dir+"lines");
    for(int a=0;a<2;++a){
        lines[a].resize(50);
        for(int r=0;r<50;++r){
            auto& v=lines[a][r];
            v.resize(d.books[a].runs[r].size());
            for(int& i:v)f>>i;
            assert(f);
            for(int j=134;j<int(v.size());++j)R=max(R,v[j]-v[j-134]+1);
        }
    }
    assert(R<=135);
}
int main(){
    elapsed();
    setup();
    ofstream s(out+"reuse.csv");
    s<<"lang,t,m,r,states,coverage,disjoint";
    for(int b=0;b<9;++b)s<<",hits"<<b<<",runo"<<b<<",start"<<b;
    s<<"\n";
    for(int l=0;l<2;++l)for(int t=0;t<3;++t)for(int m=2;m<=9;++m){
        const auto& k=d.books[l];
        char trigger="VCA"[t];
        vector<Census> census(R+1);
        for(int b=0;b<9;++b){
            int n=d.len[b];
            const B* y=d.wire[0][b].data();
            for(int h=0;h<50;++h){
                auto& z=k.runs[h];
                vector<int> p(z.size()+1);
                for(int j=0;j<int(z.size());++j)p[j+1]=(p[j]+k.step(z[j],trigger))%m;
                for(int a=0;a+n<=int(z.size());++a){
                    auto x=z.data()+a;
                    auto id=lines[l][h].data()+a;
                    auto q=p.data()+a;
                    if(!segment(x,y,id,q,n))continue;
                    bool conflict[136]={};
                    for(int j=1;j<n;++j)for(int i=0;i<j;++i)
                        if(q[i]==q[j]&&(x[i]==x[j])!=(y[i]==y[j]))conflict[id[j]-id[i]]=true;
                    assert(!conflict[0]);
                    for(int r=1;r<=R;++r){
                        bool ok=true;
                        for(int u=r;u<R;u+=r)if(conflict[u])ok=false;
                        assert(ok==replay(x,y,id,n,k,trigger,m,r));
                        if(ok)census[r][b].add(h+1,a);
                    }
                }
            }
        }
        for(int r=1;r<=R;++r){
            auto& v=census[r];
            int order[9],covered=0;
            iota(order,order+9,0);
            stable_sort(order,order+9,[&](int a,int b){return v[a].points.size()<v[b].points.size();});
            for(auto& c:v)covered+=c.count>0;
            Pair choice[9];
            bool ok=covered==9&&disjoint(v,order,choice);
            if(covered==9)minimum[t]=min(minimum[t],r*m);
            s<<k.lang<<","<<trigger<<","<<m<<","<<r<<","<<m*r<<","<<covered<<","<<ok;
            for(int b=0;b<9;++b){
                s<<","<<v[b].count;
                if(ok)s<<","<<choice[b].first<<","<<choice[b].second;
                else s<<",,";
            }
            s<<endl;
        }
        cout<<k.lang<<" "<<trigger<<" "<<m<<" R="<<R<<" "<<elapsed()<<endl;
    }
    for(int b=0;b<9;++b)index_by_panel[b].build(b);
    Set pending;
    for(int a=0;a<1000;++a)pending.insert(a);
    ofstream nulls(out+"reuse-tail.csv");
    nulls<<"packet,at_or_below\n";
    for(int l=0;l<2;++l)for(int r=1;r<=R;++r){
        Lines id=lines[l];
        for(auto& row:id)for(auto& i:row)i%=r;
        for(int m=2;m<=9&&m*r<=minimum[0];++m){
            Set live=pending;
            for(int b:{4,5,7,6,2,8,1,3,0}){
                if(!live.any())break;
                auto a=hits(d.books[l],m,b,live,false,'V',0,&id);
                assert(a==hits(d.books[l],m,b,live,true,'V',0,&id));
                live=a;
            }
            pending.subtract(live);
        }
    }
    assert(!pending.has(0));
    for(int a=0;a<1000;++a)nulls<<a<<","<<!pending.has(a)<<"\n";
    cout<<"minima "<<minimum[0]<<" "<<minimum[1]<<" "<<minimum[2]<<" "<<windows<<" "<<candidates<<" "<<elapsed()<<endl;
}
