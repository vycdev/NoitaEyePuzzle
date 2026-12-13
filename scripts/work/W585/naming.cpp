// Necessary support conditions only. The dual never constructs a matching.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

using Line=array<int,83>;
using Cost=array<Line,83>;
using Order=array<int,6>;
using Summary=array<int,6>;
using Set=__uint128_t;
struct Support { unsigned next; Set out; };
bool allowed[4][83];
vector<vector<int>> packet;
int b;

int bound(const Cost &m,int n=83){
    // Price each row at fixed order statistics. The residual column minima
    // are feasible column prices. Also check the transposed convention.
    int best=0;
    for(int flip:{0,1}){
        Cost sorted;
        for(int i=0;i<n;i++){
            for(int j=0;j<n;j++) sorted[i][j]=flip?m[j][i]:m[i][j];
            sort(sorted[i].begin(),sorted[i].begin()+n);
        }
        for(int k:{0,1,3,7,15,23,31,39,47,55,63,71,79,82}){
            if(k>=n) continue;
            Line u={},v;
            v.fill(2000);
            for(int i=0;i<n;i++) u[i]=sorted[i][k];
            for(int i=0;i<n;i++) for(int j=0;j<n;j++)
                v[j]=min(v[j],(flip?m[j][i]:m[i][j])-u[i]);
            int sum=0;
            for(int i=0;i<n;i++) sum+=u[i]+v[i];
            if(sum>best){
                for(int i=0;i<n;i++) for(int j=0;j<n;j++)
                    assert(u[i]+v[j]<=(flip?m[j][i]:m[i][j]));
                best=sum;
            }
        }
    }
    return best;
}

void toy(){
    for(int rep=0;rep<60;rep++){
        Cost a={};
        int n=2+rep%6;
        vector<int> p;
        for(int i=0;i<n;i++){
            p.push_back(i);
            for(int j=0;j<n;j++) a[i][j]=(i*i+(rep+3)*j*i+2*j+rep)%11;
        }
        int exact=2000;
        do{
            int cost=0;
            for(int i=0;i<n;i++) cost+=a[i][p[i]];
            exact=min(exact,cost);
        }while(next_permutation(p.begin(),p.end()));
        assert(bound(a,n)<=exact);
    }
}

Support step(int d,int t,unsigned mask,int k){
    Support s={};
    for(int h=0;h<=9;h++) if(mask>>h&1)
        for(int x=0;x<83;x++) if(allowed[k][x]){
            int z=x*d+h+b*t;
            s.next|=1u<<(z/83);
            s.out|=Set(1)<<(z%83);
        }
    // Reconstruct via residue search, independent of rank emission.
    Support other={};
    int inv=1;
    while(inv*d%83!=1) ++inv;
    for(int c=0;c<83;c++) for(int h=0;h<10;h++) if(mask>>h&1){
        int p=(c+166-b*t-h)*inv%83;
        if(!allowed[k][p]) continue;
        other.out|=Set(1)<<c;
        other.next|=1u<<((p*d+h+b*t-c)/83);
    }
    assert(s.next==other.next && s.out==other.out && s.next<1024);
    return s;
}

struct Panel {
    Line hist;
    Cost single,odd,even,strict;
};

void add(Line &row,Set x){
    for(int i=0;i<83;i++) row[i]+=1-int((x>>i)&1);
}

Summary test(const Order &order,int k,bool triples){
    Set s[135],p[135],f[135];
    unsigned all=1,prev=1,full=1;
    int cap=count(allowed[k],allowed[k]+83,true);
    for(int t=0;t<135;t++){
        int d=order[t%6];
        auto a=step(d,t,all,k),q=step(d,t,prev,k),r=step(d,t,full,k);
        s[t]=a.out; p[t]=q.out; f[t]=r.out;
        all=step(d,t,all,3).next;
        prev=a.next;
        full=r.next;
    }
    vector<Panel> part(9);
    for(int j=0;j<9;j++){
        auto &u=part[j];
        int h=0,t=0;
        for(int c:packet[j]){
            add(u.single[c],s[t]);
            add(t%2?u.odd[c]:u.even[c],p[t]);
            add(u.strict[c],f[t]);
            int d=order[t%6],x=0;
            while((x*d+h+b*t)%83!=c) ++x;
            assert(x<83);
            u.hist[x]++;
            h=(x*d+h+b*t)/83;
            t++;
        }
    }
    Summary answer;
    answer.fill(9999);
    for(int subset=1;subset<512;subset++){
        if(triples?__builtin_popcount(subset)!=3:subset!=511) continue;
        Panel total={};
        for(int j=0;j<9;j++) if(subset>>j&1){
            auto &a=part[j];
            for(int r=0;r<83;r++){
                total.hist[r]+=a.hist[r];
                for(int c=0;c<83;c++){
                    total.single[r][c]+=a.single[r][c];
                    total.odd[r][c]+=a.odd[r][c];
                    total.even[r][c]+=a.even[r][c];
                    total.strict[r][c]+=a.strict[r][c];
                }
            }
        }
        sort(total.hist.begin(),total.hist.end());
        int outside=accumulate(total.hist.begin(),total.hist.end()-cap,0);
        int singles=bound(total.single),odd=bound(total.odd),even=bound(total.even);
        int strict=bound(total.strict);
        Summary ans={outside,singles,odd,even,max({singles,odd,even}),strict};
        for(int i=0;i<6;i++) answer[i]=min(answer[i],ans[i]);
    }
    return answer;
}

int main(){
    toy();
    for(int k=0;k<3;k++) for(auto &x:allowed[k]) cin>>x;
    fill_n(allowed[3],83,true);
    int control;
    while(cin>>control){
        packet.assign(9,{});
        for(auto &v:packet){
            int n; cin>>n;
            v.resize(n);
            for(int &x:v) cin>>x;
        }
        for(b=0;b<2;b++) for(int k=0;k<3;k++){
            Order printed={1,4,2,8,5,7};
            if(control<0){
                Order order={1,2,4,5,7,8};
                do {
                    for(int x:test(order,k,false)) cout<<x<<' ';
                    cout<<'\n';
                }while(next_permutation(order.begin(),order.end()));
                for(int x:test(printed,k,true)) cout<<x<<' ';
                cout<<'\n';
            }else if(control==b){
                for(int x:test(printed,k,false)) cout<<x<<' ';
                cout<<'\n';
            }
        }
    }
}
