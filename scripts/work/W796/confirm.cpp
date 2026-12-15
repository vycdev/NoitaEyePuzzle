// Independent single-exchange route for the unknown-move conditional check.
// Track original cards by location. Count ordered prefix pairs by divisibility.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <iostream>
using namespace std;
using Byte=unsigned char;
using Deck=array<Byte,83>;
int lens[]={98,102,117,101,136,123,118,119,113};
template<typename T> void get(T& x){if(fread(&x,sizeof(x),1,stdin)!=1)abort();}
struct Visit {int t,h,x;};
int main(){
    Byte A;
    while(fread(&A,1,1,stdin)==1){
        Byte check;
        get(check);
        Byte text[9][137]{};
        int shared[9]{};
        for(int i=0;i<9;i++){
            if(fread(text[i]+1,1,lens[i],stdin)!=size_t(lens[i]))abort();
            for(int j=0;j<i;j++){
                int n=0;
                while(n<min(lens[i],lens[j]) && text[i][n+1]==text[j][n+1])n++;
                shared[i]=max(shared[i],n);
            }
        }
        Deck S,R,inv;
        get(S);get(R);
        for(int j=0;j<83;j++)inv[S[j]]=j;
        for(int q=0;q<2;q++){
            Deck T[30];
            for(int a=0;a<A;a++)get(T[a]);
            for(int v=0;v<3*A;v++){Deck skip;get(skip);}
            for(int start:{1,3}){
                Visit events[1100];
                int n=0,ok=3;
                for(int i=0;i<9;i++){
                    int h=0;
                    Deck loc;
                    for(int j=0;j<83;j++)loc[j]=j;
                    for(int t=start;t<=lens[i];t++){
                        int a=text[i][t],x=find(loc.begin(),loc.end(),R[a])-loc.begin();
                        assert(x<83);
                        if(t==1 && x%2)ok=0;
                        if(t==2)ok&=x%2?1:2;
                        if(start==3 && t==3){
                            if(x==5)ok&=2;
                            if(x==68)ok&=1;
                        }
                        if(t>shared[i])events[n++]={t,h,x};
                        for(auto& site:loc)site=T[a][x%2 ? S[site]:inv[site]];
                        h+=x%2?-1:1;
                    }
                }
                if(!ok){cout<<"0 0 0 ";continue;}
                assert(n==(start==1?918:916));
                sort(events,events+n,[](Visit a,Visit b){return a.t>b.t;});
                int raw=82*(start==1?417695:415862),tail=82*164125;
                for(int mod=2;mod<=83;mod++){
                    short seen[83][83]{},all[83]{};
                    for(int i=0;i<n;){
                        int j=i;
                        while(j<n && events[j].t==events[i].t){
                            auto e=events[j++];
                            int r=(e.h+mod*136)%mod;
                            int a=83*seen[r][e.x]-all[r];
                            raw+=a;
                            if(e.t>=51)tail+=a;
                        }
                        for(;i<j;i++){
                            auto e=events[i];
                            int r=(e.h+mod*136)%mod;
                            seen[r][e.x]++;
                            all[r]++;
                        }
                    }
                }
                cout<<ok<<" "<<raw<<" "<<tail<<" ";
            }
        }
        cout<<endl;
    }
}
