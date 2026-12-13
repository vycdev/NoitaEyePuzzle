// Read d, binary miss string (1 = exception). Output a profile of one block.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;
using Row = unsigned;
int count1(Row a){return __builtin_popcount(a);}
struct Profile {
    int d,n,q,r,best=0;
    long long layouts=0;
    int pref[101],window[11];
    Profile(int side,int size):d(side),n(size),q(n/d),r(n%d){
        fill_n(pref,101,999);
        fill_n(window,11,999);
        pref[0]=window[0]=0;
    }
    // Maximum sum of good suffix and good prefix in one freely ordered group.
    int both(Row a,Row b,Row group){
        int common=count1(a&b&group);
        return common?count1(group)-common:2*count1(group)-count1(a&group)-count1(b&group);
    }
    void visit(Row *row,Row tall){
        ++layouts;
        Row all=(1u<<d)-1,sh=all^tall;
        int idx[10],bad[10],g=0;
        for(int i=0;i<q;i++){
            bad[i]=count1(row[i]);
            g+=!bad[i];
            int z=i;
            while(z && bad[idx[z-1]]>bad[i]){
                idx[z]=idx[z-1];--z;
            }
            idx[z]=i;
        }
        // Whole rows, with optional suffix before and prefix after.
        int extra=r?r-count1(row[q]):0;
        for(int i=g;i<q;i++){
            Row a=row[idx[i]];
            best=max(best,d-bad[idx[i]]);
            int sa=d-r-count1(a&sh);
            extra=max(extra,sa+(sa==d-r?r-count1(a&tall):0));
            extra=max(extra,r-count1(a&tall)+(!(a&tall)?sa:0));
            for(int j=g;j<q+(r>0);j++){
                if(i==j)continue;
                Row b=row[j==q?q:idx[j]];
                extra=max(extra,sa+r-count1(b&tall));
                if(!(a&sh))extra=max(extra,d-r+both(a,b,tall));
                if(j<q && !(b&tall))extra=max(extra,r+both(a,b,sh));
            }
        }
        best=max(best,g*d+extra);
        int cost=0;
        for(int m=1;m<=q;m++){
            cost+=bad[idx[m-1]];
            window[m]=min(window[m],cost);
        }
        for(int i=0;i<q;i++){
            Row a=row[i];
            for(int j=0;j<q+(r>0);j++)if(i!=j){
                Row b=row[j];
                // Split in tall or short group. In the split group each column
                // can favor whichever endpoint has a good cell.
                int loss=count1(a&sh)+count1(a&b&tall);
                if(j<q) loss=min(loss,count1(b&tall)+count1(a&b&sh));
                int m=1;
                window[m]=min(window[m],loss);
                for(int l=0;l<q;l++)if(idx[l]!=i && idx[l]!=j){
                    loss+=bad[idx[l]];
                    ++m;
                    window[m]=min(window[m],loss);
                }
            }
        }
        // k complete rows and a partial row. The ragged row must come last.
        int full=0;
        for(int k=0;k<=q;k++){
            pref[k*d]=min(pref[k*d],full);
            int next=999;
            for(int i=0;i<(k==q?1:q);i++){
                Row a=row[k==q?q:idx[i]];
                int loss=full+(i<k && k<q?bad[idx[k]]-bad[idx[i]]:0);
                if(k<q && loss>=next)continue;
                int bt=count1(a&tall),bs=count1(a&sh);
                for(int j=1;j<=(k==q?r:d-1);j++){
                    int z=loss+(j<=r?max(0,j-r+bt):bt+max(0,j-d+bs));
                    pref[k*d+j]=min(pref[k*d+j],z);
                }
                next=min(next,loss+bt+bs);
            }
            if(k<q)full+=bad[idx[k]];
        }
    }
    void scan(const string& bits){
        for(Row tall=0;tall<(1u<<d);tall++)if(count1(tall)==r){
            for(int special=0;special<=(r?q:0);special++){
                Row base[11]={},delta[11]={};
                for(int j=0,t=0;j<d;j++){
                    int hi=(tall>>j)&1, h=q+hi;
                    for(int i=0;i<h;i++){
                        int k=hi?(i==special?q:i-(i>special)):i;
                        if(bits[t+i]=='1')base[k]|=1u<<j;
                        if(bits[t+i]!=bits[t+h-1-i])delta[k]|=1u<<j;
                    }
                    t+=h;
                }
                for(Row flip=0;flip<(1u<<d);flip++){
                    Row rows[11];
                    for(int i=0;i<=q;i++)rows[i]=base[i]^(delta[i]&flip);
                    visit(rows,tall);
                }
            }
        }
    }
    void print(){
        cout<<layouts<<" "<<best;
        for(int j=1;j<=q;j++)cout<<" "<<window[j];
        for(int j=0;j<=n;j++)cout<<" "<<pref[j];
        cout<<"\n";
    }
};
int main(){
    int d;
    string s;
    while(cin>>d>>s){
        assert(1<=d && d<=10 && int(s.size())<=d*d);
        Profile p(d,s.size());
        p.scan(s);
        p.print();
    }
}
