#include <cstdio>
#include <cassert>
#include <iostream>
#include <string>
#include <ctime>
using namespace std;
int main(){
    auto start=clock();
    string s;
    while(getline(cin,s)){
        int longest=0,winner=0,offset=0,mode=0,hist[136]={};
        for(int p=0;p<64;p++){
            int a=p/8+1,b=p%8+1;
            int type[136][29];
            for(int t=1;t<=135;t++)for(int x=0;x<29;x++){
                int r=x%2,u=(x/2+a*(r+1)+t)%41;
                int v=r^((u*b+t)%41%2);
                type[t][x]=v?2+r:0;
            }
            for(int i=0;i+98<=s.size();i++){
                int t=1,d=type[1][s[i+1]-65];
                while(t<135 && i+t+1<s.size() && type[t+1][s[i+t+1]-65]==d)t++;
                hist[t]++;
                if(t>longest){longest=t;winner=p;offset=i;mode=d;}
            }
        }
        cout<<longest<<" "<<winner<<" "<<offset<<" "<<mode;
        for(int i=1;i<=longest;i++)cout<<" "<<hist[i];
        cout<<"\n";
    }
    cout<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
