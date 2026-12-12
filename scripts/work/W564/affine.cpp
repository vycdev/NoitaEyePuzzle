// Universal rank-domain test only. Does not output any chart or decoding.
#include <array>
#include <vector>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;
using Row=vector<int>;
using Packet=vector<Row>;
using Mask=unsigned;
const Mask ALL=(1u<<30)-1;
int mod(int x){return ((x%83)+83)%83;}
struct Law {
    int a,b;
    Mask table[3][83]={},alt[3][83]={};
    Law(int a,int b):a(a),b(b){
        int w[]={1,a,b};
        for(int p=0;p<30;p++)for(int q=0;q<30;q++)for(int r=0;r<30;r++){
            int y=mod(p+a*q+b*r);
            table[0][y]|=1u<<p;table[1][y]|=1u<<q;table[2][y]|=1u<<r;
        }
        // The unobserved signed pair fills an integer interval of width 58.
        for(int h=0;h<3;h++){
            int lo=29*(min(0,w[(h+1)%3])+min(0,w[(h+2)%3]));
            for(int y=0;y<83;y++){
                for(int p=0;p<30;p++)
                    if(mod(y-w[h]*p-lo)<=58) alt[h][y]|=1u<<p;
                assert(table[h][y]==alt[h][y]);
            }
        }
    }

    bool forward(const Row &c,int s,int l,int start,bool pp,int u,int v) const {
        Mask dom[135];
        if(pp) fill(dom,dom+c.size(),ALL);
        for(int k=pp?start+l:max(start,l);k<(int)c.size();++k){
            if(pp){
                int y=(u*c[k]+v)%83;
                if(!(dom[k]&=table[0][y]) || !(dom[k-s]&=table[1][y]) ||
                   !(dom[k-l]&=table[2][y]))return false;
            }else if(mod(u*(c[k]-a*c[k-s]-b*c[k-l])+v)>=30)return false;
        }
        return true;
    }

    bool backward(const Row &c,int s,int l,int start,bool pp,int u,int v) const {
        int n=c.size();
        for(int k=n-1;k>=start;--k){
            if(pp){
                Mask m=ALL;
                if(k>=start+l)m=alt[0][(u*c[k]+v)%83];
                if(k+s>=start+l && k+s<n)m&=alt[1][(u*c[k+s]+v)%83];
                if(k+l<n)m&=alt[2][(u*c[k+l]+v)%83];
                if(!m)return false;
            }else if(k>=l){
                int z=mod(v+u*c[k]-a*(u*c[k-s]%83)-b*(u*c[k-l]%83));
                if(!(ALL & (static_cast<unsigned __int128>(1)<<z)))return false;
            }
        }
        return true;
    }
};

int main(){
    Packet x(9);
    for(auto &c:x){
        int n;cin>>n;
        assert(n>66&&n<=135);
        c.resize(n);
        for(int &v:c)cin>>v;
    }
    for(bool pp:{false,true})for(int a:{-1,1})for(int b:{-1,1}){
        Law law(a,b);
        for(int s=1;s<=39;++s)for(int l=s+1;l<=40;++l){
            int u0,v0,n;cin>>u0>>v0>>n;
            assert(cin && n>66 && n<=135);
            Row c(n);
            int last=66;
            for(auto &z:c){cin>>z;assert(z>=0&&z<83&&z!=last);last=z;}
            for(int start:{0,66}){
                assert(law.forward(c,s,l,start,pp,u0,v0));
                assert(law.backward(c,s,l,start,pp,u0,v0));
                int total=0;
                for(int u=1;u<=82;u++)for(int v=0;v<=82;v++){
                    bool left=true,right=true;
                    for(auto &row:x)
                        if(!law.forward(row,s,l,start,pp,u,v)){left=false;break;}
                    for(auto it=x.rbegin();it!=x.rend();it++)
                        if(!law.backward(*it,s,l,start,pp,u,v)){right=false;break;}
                    assert(left==right);
                    total+=left;
                }
                cout<<total<<' ';
            }
        }
        cout<<'\n'<<flush;
    }
}
