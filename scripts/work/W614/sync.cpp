// Two trajectories: primary inverse via unit lookup, relative by multiplier ratio.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
struct Stats{
    int all=0,legal=0,sync[4]={},pal=0,near=0,longest=0;
    int errors=0,later=0,maxerr=0,example[4]={};
    void dump(){
        cout<<all<<" "<<legal<<" ";
        for(int v:sync)cout<<v<<" ";
        cout<<pal<<" "<<near<<" "<<errors<<" "<<later<<" "<<maxerr<<" "<<longest;
        for(int v:example)cout<<" "<<v;
        cout<<"\n";
    }
};
int unit[40],inv[40][82],idx[82],rankof[83][83],relunit[40][40];
int main(){
    for(int u=0;u<83;u++){
        int r=0;
        for(int v=0;v<83;v++)if(v!=u)rankof[u][v]=r++;
    }
    for(int m=1,i=0;m<82;m+=2)if(m!=41){
        unit[i]=m;
        for(int x=0;x<82;x++)inv[i][x*m%82]=x;
        i++;
    }
    for(int i=0;i<40;i++)for(int j=0;j<40;j++)relunit[i][j]=inv[j][unit[i]];
    for(int c=0;c<4;c++){
        vector<int> text[9];
        for(auto&row:text){int n;cin>>n;row.resize(n);for(int&x:row)cin>>x;row[0]=0;}
        for(int k=0;k<64;k++){
            int a=k/8+1,b=k%8;
            for(int p=0;p<82;p++)idx[p]=(a*p+b)%40;
            int counts[83]={},wire[9][136],z[9][136];
            for(int j=0;j<9;j++){
                wire[j][0]=66;counts[66]++;
                for(int t=1;t<text[j].size();t++){
                    z[j][t]=unit[idx[text[j][t-1]]]*text[j][t]%82;
                    int r=(z[j][t]+17*t)%82;
                    wire[j][t]=r+(r>=wire[j][t-1]);counts[wire[j][t]]++;
                }
            }
            assert(*min_element(counts,counts+83)>0);
            Stats st[2];
            for(int j=0;j<9;j++){
                int* w=wire[j];int n=text[j].size();
                auto& x=text[j];
                for(int t=1;t<n;t++)for(int v=0;v<83;v++){
                    if(v==w[t] || v==w[t-1] || (t+1<n && v==w[t+1]))continue;
                    int first=(rankof[w[t-1]][v]+3280-17*t)%82;
                    int second=t+1<n?(rankof[v][w[t+1]]+3280-17*(t+1))%82:0;
                    for(int type=0;type<2;type++){
                        Stats& s=st[type];s.all++;
                        bool support=counts[w[t]]>1;
                        if(type==1){
                            int last=v,i=t;
                            counts[w[t]]--;counts[v]++;
                            for(int l=t+1;l<n;l++){
                                int r=(z[j][l]+17*l)%82;
                                last=r+(r>=last);
                                if(w[l]==last)break;
                                counts[w[l]]--;counts[last]++;i=l;
                            }
                            support=true;
                            for(int l=t;l<=i;l++)support&=counts[w[l]]>0;
                            last=v;
                            for(int l=t;l<=i;l++){
                                if(l!=t){
                                    int r=(z[j][l]+17*l)%82;
                                    last=r+(r>=last);
                                }
                                counts[w[l]]++;counts[last]--;
                            }
                        }
                        if(!support)continue;
                        s.legal++;
                        int stop=t+(!type&&t+1<n&&second!=z[j][t+1]);
                        int p=x[t-1],errors=0,last=t,ret=3,q=idx[p];
                        bool ok=true;
                        for(int l=t;l<n;l++){
                            int y=l==t?first:l<=stop?second:z[j][l];
                            p=inv[idx[p]][y];
                            int ref=l<=stop?(y*inv[q][1])%82:x[l]*relunit[idx[x[l-1]]][q]%82;
                            assert(p==ref);
                            q=(a*ref+b)%40;
                            ok&=p<29;
                            if(p!=x[l]){errors++;last=l;s.later+=l>stop;}
                            if(l>=stop && idx[p]==idx[x[l]]){
                                ret=l==stop?0:x[l]%41==0?1:2;break;
                            }
                        }
                        assert(errors>0);
                        s.sync[ret]++;s.pal+=ok;s.near+=errors<=20;s.errors+=errors;
                        s.maxerr=max(s.maxerr,errors);
                        if(last-t+1>s.longest){
                            s.longest=last-t+1;s.example[0]=j;s.example[1]=t;s.example[2]=v;s.example[3]=errors;
                        }
                    }
                }
            }
            for(auto& s:st)s.dump();
        }
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
