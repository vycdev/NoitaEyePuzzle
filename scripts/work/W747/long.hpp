    Mask ban[N];
    Word diff[N+1][N];
    int touched[N+1][N]{},serial=0;
    int64_t arcs=0;
    Word negate(Word u)const{
        Word ans=0;
        for(;u;u&=u-1)ans|=Word(1)<<((m-__builtin_ctzll(u))%m);
        return ans;
    }
    bool confirm_arc(Mask yes,Mask free,int x,int y)const{
        // For each selected endpoint inspect all earlier occurrences of
        // the required start, including those before mandatory events.
        Word possible=x==n?all:x==y?1:all^1;
        for(int dest:{y,x}){
            if(dest>=n)continue;
            int src=dest==y?x:y;
            for(int i:at[dest]){
                Word d=1;
                for(int l=i;l>=e[i].first;--l){
                    int z=e[l].y;
                    Word active=l==i?d:(d&(z==dest?1:all^1));
                    Word next=(yes&bit(z))?0:d;
                    if((yes|free)&bit(z))for(Word v=e[l].options;v;v&=v-1){
                        int jump=__builtin_ctzll(v);
                        if(dest!=y)jump=m-jump;
                        next|=(active>>jump)|((active<<(m-jump))&all);
                    }
                    d=next;
                    int prior=l==e[i].first?n:e[l-1].y;
                    if(prior==src)possible&=d;
                    if(!possible)return true;
                }
            }
            if(x==y)break;
        }
        return !possible;
    }
    bool arc_fail(Mask yes,Mask free){
        ++serial;
        for(Mask u=yes;u;u&=u-1){
            int y=low(u);
            for(int i:at[y]){
                Word d=e[i].options;
                for(int j=i-1;j>=e[i].first-1&&d!=all;--j){
                    int x=j<e[i].first?n:e[j].y;
                    bool optional=x<n && !(yes&bit(x));
                    if(optional&&!(free&bit(x)))continue;
                    Word available=d;
                    if(x<n)available&=x==y?1:all^1;
                    if(!optional){
                        Word joint=available;
                        if(x!=n&&touched[y][x]==serial)joint&=negate(diff[y][x]);
                        if(touched[x][y]==serial)joint&=diff[x][y];
                        if(!joint){
                            assert(confirm_arc(yes,free,x,y));
                            ++arcs;return true;
                        }
                        touched[x][y]=serial;diff[x][y]=joint;
                    }
                    if(x==n)break;
                    d=(optional?d:0)|rotate(available,e[j].a)|rotate(available,e[j].b);
                    if(x==y)break;
                }
            }
        }
        return false;
    }
    void incompatible(Mask live){
        fill_n(ban,n,0);
        for(Mask u=live;u;u&=u-1)for(Mask v=u&(u-1);v;v&=v-1){
            int x=low(u),y=low(v);
            Mask must=bit(x)|bit(y),opt=live^must;
            charge();
            if(arc_fail(must,opt)){
                ban[x]|=bit(y);
                ban[y]|=bit(x);
            }
        }
    }
