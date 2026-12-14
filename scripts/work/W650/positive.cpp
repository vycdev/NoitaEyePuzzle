#define POSITIVE
#include "affine.cpp"
int main(){
    State all;all.fill((M(1)<<83)-1);
    for(int k=0;k<39;k++){
        int y;cin>>y;palette[0].push_back(y);
        for(int x=0;x<83;x++)origins[0][x]|=M(1)<<((x-y+83)%83);
    }
    for(int j:{0,1,2,5,6,7,8})cap_[j]=j==2?3:j==8?2:1;
    for(int p=0;p<4;p++){
        int a,raw[9][135];cin>>a;
        int inv=1;while(a*inv%83!=1)inv++;
        M base=0;for(int y:palette[0])base|=M(1)<<(inv*y%83);
        for(int x=0;x<83;x++)allowed_[x]=rotateMask(base,(83-x)%83);
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>raw[i][t];
            for(int j=0;j<10;j++)h[i][j]=(n[i]+9-j)/10;
        }
        vector<vector<T>> saved(10);
        for(int alt=0;alt<2;alt++){
            rows.clear();bool complete=true;
            for(int i=0;i<9;i++)for(int t=0;t<n[i];t++)c[i][t]=raw[i][t]*(alt?1:a)%83;
            begin_=Clock::now();
            long long total=0;
            for(int j:{0,1,2,5,6,7,8}){
                for(int i=0;i<9;i++){
                    set<int> offsets;
                    if(!alt){
                        for(int s=0;s<1024;s++)if(!(s>>j&1)){
                            int t=0;
                            for(int l=0;l<10;l++)if(s>>l&1)t+=h[i][l];
                            offsets.insert(t);
                        }
                    }else{
                        int r=n[i]%10-(j<n[i]%10);
                        for(int x=0;x<=r;x++)for(int y=0;y<=9-r;y++)
                            offsets.insert(n[i]-h[i][j]-x*(n[i]/10+1)-y*(n[i]/10));
                    }
                    options[i].assign(offsets.begin(),offsets.end());
                }
                attempts=0;tuples.clear();
                complete=alt?backwards(0,j,all):enumerate(0,j,all,0);
                total+=attempts;
                if(!complete)break;
                sort(tuples.begin(),tuples.end());
                if(!alt)saved[j]=tuples;
                else if(!saved[j].empty())assert(saved[j]==tuples);
                for(auto& row:tuples)rows.push_back({row,j});
            }
            vector<int> active(rows.size());iota(active.begin(),active.end(),0);
            copy_n(cap_,10,left_);
            nodes=largest=0;begin_=Clock::now();
            int value=complete?(alt?frontier(active,0):exact(active,0)):-1;
            cout<<a<<" "<<alt<<" "<<total<<" "<<rows.size()<<" "<<value<<" "<<nodes<<" "<<largest<<endl;
        }
    }
}
