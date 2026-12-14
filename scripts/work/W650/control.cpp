#define CONTROL_REPLAY
#define AFFINE_COVER
#include "punctcover.cpp"
#include <numeric>
int main(){
    for(int i=0;i<9;i++){
        cin>>n[i];for(int t=0;t<n[i];t++)cin>>c[i][t];
        for(int j=0;j<10;j++)h[i][j]=(n[i]+9-j)/10;
    }
    for(int j:{0,1,2,5,6,7,8})cap_[j]=j==2?3:j==8?2:1;
    State all;all.fill((M(1)<<83)-1);
    for(int k:{30,45}){
        rows.clear();
        for(int y=0;y<k;y++)
            for(int x=0;x<83;x++)origins[0][x]|=M(1)<<((x-y+83)%83);
        begin_=Clock::now();
        for(int j:{0,1,2,5,6,7,8}){
            for(int i=0;i<9;i++){
                int r=n[i]%10-(j<n[i]%10);
                options[i].clear();
                for(int a=0;a<=r;a++)for(int b=0;b<=9-r;b++)
                    options[i].push_back(a*(n[i]/10+1)+b*(n[i]/10));
                sort(options[i].begin(),options[i].end());
            }
            attempts=0;tuples.clear();assert(enumerate(0,j,all,0));
            cout<<tuples.size()<<" ";
            for(auto& row:tuples)rows.push_back({row,j});
        }
        cout<<endl;
        vector<int> active(rows.size());iota(active.begin(),active.end(),0);
        for(int alt=0;alt<2;alt++){
            copy_n(cap_,10,left_);
            nodes=largest=0;begin_=Clock::now();
            int value=alt?frontier(active,0):exact(active,0);
            cout<<k<<" "<<alt<<" "<<value<<" "<<nodes<<" "<<largest<<endl;
        }
    }
}
