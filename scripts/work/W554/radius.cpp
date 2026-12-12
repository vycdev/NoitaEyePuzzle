// Development diagnostic only. Input: log tables as counts, then reference and bodies.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <vector>
using namespace std;

constexpr int A=29, N=32*2*A, Cube=A*A*A;
using Scores=array<double,N>;
double table[2][Cube*A];
double penalty=log(1e-9);
int id(int s,int lang,int h){return ((s-1)*2+lang)*A+h;}
void train(int lang){
    int n, size=lang?29:26;
    cin>>n;
    vector<int> freq(Cube*A), sum(Cube);
    while(n--){
        int a,b,c,d,count;
        cin>>a>>b>>c>>d>>count;
        int p=(a*A+b)*A+c;
        sum[p]+=count;
        freq[p*A+d]=count;
    }
    for(int q=0;q<Cube*A;q++){
        bool valid=true;
        for(int p=q;p;p/=A) if(p%A>=size) valid=false;
        table[lang][q]=valid?log((1.+freq[q])/(size+sum[q/A])):penalty;
    }
}
Scores score(const vector<int>& w){
    int n=w.size()-1;
    Scores out;
    int r[136],p[136],pool[136];
    for(int t=1;t<=n;t++) r[t]=(w[t]-(w[t]>w[t-1])+82*40-17*t)%82;
    for(int s=1;s<=32;s++){
        for(int i=0;i<n;++i) pool[i]=i;
        int j=0;
        for(int t=1,m=n;t<=n;t++,m--){
            j=(j+s+w[t-1]-1)%m;
            p[pool[j]]=r[t];
            for(int i=j;i<m-1;i++) pool[i]=pool[i+1];
        }
        double en=0,fi=0;
        for(int i=3;i<n;i++){
            int a=p[i-3],b=p[i-2],c=p[i-1],d=p[i];
            if(max(max(a,b),max(c,d))>=A){ en+=penalty; fi+=penalty; }
            else{
                int q=((a*A+b)*A+c)*A+d;
                en+=table[0][q]; fi+=table[1][q];
            }
        }
        bool ok=max({p[0],p[1],p[2]})<A;
        int tail=(p[0]*A+p[1])*A+p[2];
        for(int h=0;h<A;h++){
            out[id(s,0,h)]=en+(ok?table[0][h*Cube+tail]:penalty);
            out[id(s,1,h)]=fi+(ok?table[1][h*Cube+tail]:penalty);
        }
    }
    return out;
}
struct Move {double gain=0;int b=0,t=0,z=0;};
int main(){
    cout<<setprecision(17);
    train(0);train(1);
    int s,l,h;
    while(cin>>s>>l>>h){
        int ref=id(s,l,h);
        vector<array<Move,9>> moves(N);
        Scores base{};
        for(int b=0;b<9;b++){
            int len;cin>>len;
            vector<int> w(len);
            for(auto& x:w) cin>>x;
            auto init=score(w);
            for(int i=0;i<N;i++) base[i]+=init[i]-init[ref];
            int count=0;
            for(int t=1;t<len;t++){
                int old=w[t];
                for(int z=0;z<83;z++){
                    if(z==old||z==w[t-1]||(t+1<len&&z==w[t+1])) continue;
                    w[t]=z;
                    auto val=score(w);
                    if(++count==3001){
                        cout<<"sample "<<b<<" "<<t<<" "<<z;
                        for(double v:val) cout<<" "<<v;
                        cout<<"\n";
                    }
                    double cost=val[ref]-init[ref];
                    for(int i=0;i<N;i++){
                        double gain=val[i]-init[i]-cost;
                        if(gain>moves[i][b].gain) moves[i][b]={gain,b,t,z};
                    }
                }
                w[t]=old;
            }
            cout<<"n "<<count<<"\n";
        }
        for(auto& m:moves) stable_sort(m.begin(),m.end(),[](Move a,Move b){return a.gain>b.gain;});
        for(int k=0;k<=9;k++){
            double best=-1e30;
            int index=-1;
            for(int i=0;i<N;i++) if(i/(2*A)+1!=s){
                double v=base[i];
                for(int j=0;j<k;j++) v+=moves[i][j].gain;
                if(v>best) best=v,index=i;
            }
            cout<<"bound "<<k<<" "<<best<<" "<<index/(2*A)+1<<" "<<(index/A)%2<<" "<<index%A;
            for(int j=0;j<k;j++){
                auto m=moves[index][j];
                if(m.t) cout<<" "<<m.b<<" "<<m.t<<" "<<m.z;
            }
            cout<<"\n";
        }
        cout<<flush;
    }
}
