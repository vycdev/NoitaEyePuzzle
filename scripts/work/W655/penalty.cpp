#define main census_main
#include "windows.cpp"
#undef main
int main(){
    for(int b=1;b<=8;b++)for(int a=1;a<=min(b+1,8);a++)keys.emplace_back(a,b);
    setup();
    int r,need;
    string lang,s;
    Long count=0,miss=0;
    while(cin>>lang>>r>>need>>s){
        int minimum=8,wk=-1,wj=-1,wi=-1;
        Long calls=0;
        for(int i=0;i+98<=(int)s.size();i++){
            int enc[N][98];
            for(int k=0;k<N;k++){
                Bits flags=0;
                for(int u=1;u<=97;u++){
                    int x=s[i+u]-65;
                    enc[k][u]=encode(flags,x);
                    flags^=delta[k][u][x];
                }
            }
            for(int j=0;j<N;j++)for(int k=0;k<N;k++)if(j!=k){
                calls++;
                int invalid=0,covered=0,edge=3;
                Bits flags=0;
                for(int u=1;u<=97;u++){
                    int letter=decode(flags,enc[k][u]);
                    flags^=delta[j][u][letter];
                    if(letter<29)continue;
                    invalid++;
                    int end=min(u+4,98);
                    covered+=end-max(edge,u);
                    edge=end;
                    if(invalid>=8 && covered>=need)break;
                }
                if(invalid<minimum){minimum=invalid;wk=k;wj=j;wi=i;}
                if(covered<need){
                    if(++miss>10000)return 2;
                    cout<<"exception "<<lang<<" "<<r<<" "<<i<<" "<<k<<" "<<j<<" "<<invalid<<" "<<covered<<"\n";
                }
            }
            if(i%128==0 && clock()>1200.*CLOCKS_PER_SEC)return 3;
        }
        count+=calls;
        cout<<"minimum "<<lang<<" "<<r<<" "<<wi<<" "<<wk<<" "<<wj<<" "<<minimum<<" "<<calls<<endl;
        cerr<<lang<<" "<<r<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    cout<<"total "<<count<<" "<<miss<<endl;
}
