// Second optimizer: choose whole row set first. Each emitted column may
// optimize its own flip conditional on its partial-row obligations.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;
int pop(int x){return __builtin_popcount(static_cast<unsigned>(x));}
struct Profile {
    int d,n,q,r;
    int win[101],pre[101];
    Profile(int side,int size):d(side),n(size),q(n/d),r(n%d){
        fill_n(win,101,999);
        fill_n(pre,101,999);
    }
    void relax(int i,int loss,bool prefix=false){
        win[i]=min(win[i],loss);
        if(prefix)pre[i]=min(pre[i],loss);
    }
    // With m interchangeable columns and u free increments, charge 1 each
    // after u. This follows from taking a minimum of two unit-cost choices.
    void curve(int start,int base,int m,int u,bool prefix=false){
        assert(u>=0 && u<=m);
        for(int i=0;i<=m;i++)relax(start+i,base+max(0,i-u),prefix);
    }
    void scan(const string& bits){
        for(int tall=0;tall<(1<<d);tall++)if(pop(tall)==r)
        for(int hole=0;hole<=(r?q:0);hole++){
            // Index rows in emitted order, including a hole for short columns.
            int wire[10][2]={};
            for(int j=0,t=0;j<d;j++){
                int high=(tall>>j)&1;
                int h=q+high;
                for(int l=0;l<h;l++){
                    int i=l+(r && !high && l>=hole);
                    wire[j][0]|=(bits[t+l]-'0')<<i;
                    wire[j][1]|=(bits[t+h-1-l]-'0')<<i;
                }
                t+=h;
            }
            int ord=(1<<(q+(r>0)))-1;
            int last=r?1<<hole:0;
            ord^=last;
            for(int m=ord;;m=(m-1)&ord){
                int rem=ord^m,k=d*pop(m);
                int price[10][2],base=0;
                for(int j=0;j<d;j++){
                    for(int f:{0,1})price[j][f]=pop(wire[j][f]&m);
                    base+=min(price[j][0],price[j][1]);
                }
                relax(k,base,true);
                for(int rest=rem|last;rest;rest&=rest-1){
                    int a=rest&-rest;
                    int u[2]={},singles[10];
                    for(int j=0;j<d;j++){
                        int value=min(price[j][0]+!!(wire[j][0]&a),price[j][1]+!!(wire[j][1]&a));
                        singles[j]=value;
                        int h=(tall>>j)&1;
                        if(a!=last || h)u[h]+=value==min(price[j][0],price[j][1]);
                    }
                    if(a!=last || !rem){
                        curve(k,base,r,u[1],true);
                        if(a!=last)curve(k+r,base+r-u[1],d-r,u[0],true);
                    }
                    if(!m)curve(0,0,a==last?r:d,u[0]+u[1]);
                    if(a==last)continue;
                    int s=d-r;
                    curve(k,base,s,u[0]);
                    curve(k+s,base+s-u[0],r,u[1]);
                    for(int tail=(rem^a)|last;tail;tail&=tail-1){
                        int b=tail&-tail;
                        // Moving the split across a height group, record
                        // the cost of neither, A, B, either and both.
                        int A[2]={},B[2]={},either[2]={},both[2]={};
                        for(int j=0;j<d;j++){
                            int h=(tall>>j)&1,x=price[j][0],y=price[j][1];
                            int v=min(x,y);
                            int left=singles[j]-v;
                            int right=min(x+!!(wire[j][0]&b),y+!!(wire[j][1]&b))-v;
                            A[h]+=left;
                            B[h]+=right;
                            either[h]+=min(left,right);
                            both[h]+=min(x+pop(wire[j][0]&(a|b)),y+pop(wire[j][1]&(a|b)))-v;
                        }
                        // A ends in short group and B starts in tall group.
                        curve(k,base,d,d-A[0]-B[1]);
                        // Entire short group belongs to A. Split tall group.
                        curve(k+s,base+A[0],r,r-either[1]);
                        curve(k+d,base+A[0]+either[1],r,r-both[1]+either[1]);
                        if(b==last)continue;
                        // Entire tall group belongs to B. Split short group.
                        curve(k+r,base+B[1],s,s-either[0]);
                        curve(k+d,base+B[1]+either[0],s,s-both[0]+either[0]);
                        // Both groups reached from opposite sides.
                        curve(k+d,base+A[0]+B[1],d,d-both[0]-both[1]+A[0]+B[1]);
                    }
                }
                if(!m)break;
            }
        }
        for(int j=0;j<=n;j++){
            assert(win[j]<=pre[j] && pre[j]<=j);
            cout<<win[j]<<" "<<pre[j]<<" ";
        }
        cout<<"\n";
    }
};
int main(){
    string bits;int d;
    while(cin>>d>>bits){
        assert(1<=d && d<=10 && bits.size()<=size_t(d*d));
        Profile(d,bits.size()).scan(bits);
    }
}
