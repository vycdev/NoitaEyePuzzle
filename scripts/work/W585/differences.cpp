// Eliminate any common additive schedule. Compute exception counts only.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

using Order=array<int,6>;
using Value=short __attribute__((ext_vector_type(4)));
using Mask=__uint128_t;
constexpr short INF=2000;
const Value huge={INF,INF,INF,INF};
const Value zero={};
inline Value minv(Value x,Value y){ return x<y?x:y; }
bool allowed[3][83];
Value price[165][165],one[165];
struct Move { int diff,next; };
struct Choices { Move v[2]; int n; };
Choices forward_table[9][165][17],back_table[9][165][17];

void init(){
    // Independent local calculation A: enumerate all triples of ranks.
    for(auto &row:price) fill_n(row,165,huge);
    fill_n(one,165,huge);
    for(int p=0;p<83;p++) for(int q=0;q<83;q++){
        Value pair={};
        for(int k=0;k<3;k++) pair[k]=2-allowed[k][p]-allowed[k][q];
        int i=q-p+82;
        one[i]=minv(one[i],pair);
        for(int r=0;r<83;r++){
            Value cost=pair;
            for(int k=0;k<3;k++) cost[k]+=!allowed[k][r];
            price[i][r-p+82]=minv(price[i][r-p+82],cost);
        }
    }
    // B: translate the banks onto possible first ranks and intersect masks.
    Mask valid[165]={},ok[3][165]={};
    for(int i=0;i<165;i++) for(int p=0;p<83;p++){
        int x=p+i-82;
        if(x<0 || x>=83) continue;
        valid[i]|=Mask(1)<<p;
        for(int k=0;k<3;k++) if(allowed[k][x]) ok[k][i]|=Mask(1)<<p;
    }
    for(int k=0;k<3;k++) for(int i=0;i<165;i++){
        Mask p=ok[k][82],q=ok[k][i];
        assert(one[i][k]==((p&q)?0:((p|q)&valid[i]?1:2)));
        for(int j=0;j<165;j++){
            Mask r=ok[k][j],group=valid[i]&valid[j];
            int x=!group?INF:(group&p&q&r)?0:(group&((p&q)|(p&r)|(q&r)))?1:
                            (group&(p|q|r))?2:3;
            assert(price[i][j][k]==x);
        }
    }
    for(int d:{1,4,2,8,5,7}){
        int inv=1;
        while(inv*d%83!=1) ++inv;
        for(int y=-82;y<=82;y++) for(int h=-8;h<=8;h++){
            auto &a=forward_table[d][y+82][h+8], &b=back_table[d][y+82][h+8];
            int r=(y-h+166)*inv%83;
            for(int delta=r;delta>=-82;delta-=83){
                int z=d*delta+h-y;
                assert(z%83==0 && abs(z/83)<=8);
                a.v[a.n++]={delta+82,8+z/83};
            }
            for(int q=-8;q<=8;q++){
                int num=y+83*q-h;
                if(abs(num)<=82*d && num%d==0) b.v[b.n++]={num/d+82,8+q};
            }
            assert(a.n==b.n && a.n<=2);
            for(int i=0;i<a.n;i++)
                assert(a.v[i].diff==b.v[a.n-1-i].diff && a.v[i].next==b.v[a.n-1-i].next);
        }
    }
}

using Layer=array<Value,289>;
struct Group {
    int code;
    int first,second,third;
    vector<int> y,z;
    Group(const vector<vector<int>> &rows,int mask):code(mask){
        vector<int> ids;
        for(int i=0;i<int(rows.size());i++) if(mask>>i&1) ids.push_back(i);
        sort(ids.begin(),ids.end(),[&](int i,int j){return rows[i].size()>rows[j].size();});
        first=ids[0]; second=ids[1]; third=ids.size()==3?ids[2]:-1;
        for(int t=0;t<int(rows[second].size());t++){
            y.push_back(82+rows[second][t]-rows[first][t]);
            if(third!=-1 && t<int(rows[third].size())) z.push_back(82+rows[third][t]-rows[first][t]);
        }
    }
    Value solve(const Order &order,int l,int r) const{
        r=min(r,int(y.size()));
        if(l>=r) return zero;
        Layer x,tmp;
        if(l==0){
            x.fill(huge);
            x[8*17+8]=zero;
        }else x.fill(zero);
        for(int t=l;t<r;t++){
            auto a=forward_table[order[t%6]][y[t]];
            if(t<int(z.size())){
                auto c=forward_table[order[t%6]][z[t]];
                tmp.fill(huge);
                for(int i=0;i<17;i++) for(int j=0;j<17;j++){
                    Value base=x[i*17+j];
                    if(base[0]>=INF) continue;
                    for(int s=0;s<a[i].n;s++){
                        auto m=a[i].v[s];
                        for(int q=0;q<c[j].n;q++){
                            auto w=c[j].v[q];
                            auto &dst=tmp[m.next*17+w.next];
                            dst=minv(dst,base+price[m.diff][w.diff]);
                        }
                    }
                }
                x=tmp;
            }else{
                if(t==max(l,int(z.size()))){
                    for(int j=0;j<17;j++){
                        Value best=huge;
                        for(int k=0;k<17;k++) best=minv(best,x[j*17+k]);
                        x[j]=best;
                    }
                }
                fill_n(tmp.begin(),17,huge);
                for(int i=0;i<17;i++) for(int s=0;s<a[i].n;s++){
                    auto m=a[i].v[s];
                    tmp[m.next]=minv(tmp[m.next],x[i]+one[m.diff]);
                }
                copy_n(tmp.begin(),17,x.begin());
            }
        }
        Value v=huge;
        for(int i=0;i<(r<=int(z.size())?289:17);i++) v=minv(v,x[i]);
        // Backward value functions with independently enumerated arcs.
        x.fill(zero);
        for(int t=r-1;t>=l;t--){
            auto a=back_table[order[t%6]][y[t]];
            if(t>=int(z.size())){
                for(int i=0;i<17;i++){
                    tmp[i]=huge;
                    for(int s=0;s<a[i].n;s++){
                        auto m=a[i].v[s];
                        tmp[i]=minv(tmp[i],x[m.next]+one[m.diff]);
                    }
                }
                copy_n(tmp.begin(),17,x.begin());
            }else{
                if(t+1==int(z.size()) && r>int(z.size()))
                    for(int i=16;i>=0;i--) fill_n(x.begin()+17*i,17,Value(x[i]));
                auto c=back_table[order[t%6]][z[t]];
                for(int j=0;j<17;j++) for(int i=0;i<17;i++){
                    Value best=huge;
                    for(int q=0;q<c[j].n;q++) for(int s=0;s<a[i].n;s++){
                        auto w=c[j].v[q],m=a[i].v[s];
                        best=minv(best,x[m.next*17+w.next]+price[m.diff][w.diff]);
                    }
                    tmp[17*i+j]=best;
                }
                x=tmp;
            }
        }
        bool triple=l<int(z.size());
        Value back=x[triple?144:8];
        if(l) for(int i=0;i<(triple?289:17);i++) back=minv(back,x[i]);
        for(int k=0;k<3;k++) assert(v[k]==back[k]);
        return v;
    }
};

int main(){
    for(auto &row:allowed) for(auto &x:row) cin>>x;
    init();
    int n,mode;
    while(cin>>n>>mode){
        vector<vector<int>> rows(n);
        for(auto &v:rows){
            int size; cin>>size;
            v.resize(size);
            for(int &x:v) cin>>x;
        }
        vector<Group> groups;
        for(int m=0;m<(1<<n);m++) if(__builtin_popcount(m)==2 || __builtin_popcount(m)==3)
            groups.emplace_back(rows,m);
        Order order={1,4,2,8,5,7};
        if(mode) for(int &d:order) cin>>d;
        for(int width:{135,24,6}){
            for(int l=0;l<135;l+=width){
                for(auto &g:groups){
                    Value x=g.solve(order,l,l+width);
                    cout<<x[0]<<' '<<x[1]<<' '<<x[2]<<' ';
                }
                cout<<'\n';
            }
            if(!mode) break;
        }
    }
}
