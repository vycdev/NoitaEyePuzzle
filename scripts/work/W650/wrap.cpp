#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
using namespace std;
using Cost=array<int,30>;
int c[135],n,h[10],len[1024];
string file[10][4];
Cost block[135][10];

Cost window(int t,int j){
    Cost a,b;a.fill(200);b.fill(200);
    int l=h[j];
    auto save=[](Cost& r,int pos,int x,int y){
        r[pos]=min(r[pos],x);r[pos+1]=min(r[pos+1],y);
    };
    for(int f=0;f<4;f++){
        string word=file[j][f];int m=word.size();
        for(int dir:{1,-1}){
            string doubled=word+word;
            if(dir==-1)reverse(doubled.begin(),doubled.end());
            for(int p=0;p<m;p++){
                string w=doubled.substr(dir==1?p:m-1-p,l);
                for(int sign:{1,-1}){
                    int kind=(dir!=1||sign!=1)?2:(p==0?0:1);
                    int bad[2][14]={};
                    for(int i=0;i<l;i++)for(int x=0;x<l;x++){
                        int z=(166+c[t+i]-sign*word[(p+dir*x+m)%m])%83;
                        int k=(i-x+l)%l;
                        if(z>=30)bad[0][k]++;
                        if(z>=30&&z<68)bad[1][k]++;
                    }
                    int idx=6*f+2*kind;
                    save(a,idx,*min_element(bad[0],bad[0]+l),*min_element(bad[1],bad[1]+l));
                    for(int k=0;k<l;k++){
                        int x=0,y=0;
                        for(int i=0;i<l;i++){
                            int low=(int(w[i])*sign+166)%83;
                            x+=(83+c[t+i]-low)%83>=30;
                            y+=(98+c[t+i]-low)%83>=45;
                        }
                        assert(x==bad[0][k]&&y==bad[1][k]);
                        save(b,idx,x,y);rotate(w.begin(),w.end()-1,w.end());
                    }
                }
            }
        }
        for(int k=0;k<6;k++){
            int z=f*6+k;
            if(k>=2){
                a[z]=min(a[z],a[z-2]);
                b[z]=min(b[z],b[z-2]);
            }
            a[24+k]=min(a[24+k],a[z]);
            b[24+k]=min(b[24+k],b[z]);
        }
    }
    assert(a==b);
    return a;
}
int main(){
    for(auto& paths:file)for(auto& path:paths)cin>>path;
    while(cin>>n){
        for(int i=0;i<n;i++)cin>>c[i];
        bool seen[135][10]={};
        for(int j=0;j<10;j++)h[j]=(n+9-j)/10;
        for(int s=0;s<1024;s++){
            len[s]=0;
            for(int j=0;j<10;j++)if(s>>j&1)len[s]+=h[j];
            for(int j=0;j<10;j++)if(!(s>>j&1)&&!seen[len[s]][j]){
                block[len[s]][j]=window(len[s],j);seen[len[s]][j]=true;
            }
        }
        Cost fwd[1024],back[1024];
        fwd[0].fill(0);back[0].fill(0);
        for(int s=1;s<1024;s++){
            fwd[s].fill(200);back[s].fill(200);
            for(int j=0;j<10;j++)if(s>>j&1){
                int before=s^(1<<j);
                for(int k=0;k<30;k++){
                    fwd[s][k]=min(fwd[s][k],fwd[before][k]+block[len[before]][j][k]);
                    back[s][k]=min(back[s][k],back[before][k]+block[n-len[s]][j][k]);
                }
            }
        }
        assert(fwd[1023]==back[1023]);
        for(int z:fwd[1023])cout<<z<<" ";
        cout<<endl;
    }
}
