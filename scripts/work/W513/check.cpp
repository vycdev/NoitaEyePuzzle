// Exhaustive translate counts by direct membership. Input is CSV-derived ranks.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Result = array<int,13>;
int main() {
    int pos[83], size[9], wire[9][135];
    for (int &v:pos) cin>>v;
    for(int i=0;i<9;i++){
        cin>>size[i];
        for(int t=0;t<size[i];t++) cin>>wire[i][t];
    }
    for(int palette=0;palette<3;palette++){
        int allowed[83];
        for(auto &x:allowed) cin>>x;
        assert(cin);
        for(int k=0;k<2;k++) for(int f=0;f<83;f++) for(int d=0;d<83;d++){
            int totals[6][83]={};
            Result res={};
            for(int i=0;i<9;i++){
                int errors[6][83]={};
                int prev=0, step=0;
                for(int t=0;t<size[i];t++){
                    int c=wire[i][t];
                    int x=(pos[c]+83*85-f*prev-step)%83;
                    for(int j=0;j<83;j++)
                        errors[t%6][j]+=1-allowed[(x+83-j)%83];
                    if(t%6==5) step=(step+d)%83;
                    prev=k?pos[c]:c;
                }
                for(int r=0;r<6;r++){
                    res[i+4]+=*min_element(errors[r],errors[r]+83);
                    for(int j=0;j<83;j++) totals[r][j]+=errors[r][j];
                }
                res[1]+=res[i+4];
            }
            for(auto &col:totals) res[0]+=*min_element(col,col+83);
            auto copy=res;
            sort(copy.begin()+4,copy.end());
            res[2]=copy[4]+copy[5]+copy[6];
            res[3]=copy[4];
            for(int x:res) cout<<x<<' ';
            cout<<'\n';
        }
    }
}
