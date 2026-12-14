    // Aggregate constraints on ordinal differences, including from the reset.
    Word diff[N+1][N];
    int touched[N+1][N]{},serial=0;
    int64_t arcs=0;
    Word negate(Word u)const{
        Word ans=0;
        for(;u;u&=u-1)ans|=Word(1)<<((m-__builtin_ctzll(u))%m);
        return ans;
    }
    bool confirm_arc(Mask yes,Mask free,int x,int y)const{
        // Explicit projection of the two relevant endpoints. Use bit d
        // for the negative displacement. Build right rotations from the
        // independently sampled allowed set, beginning with a zero suffix.
        Word possible=all;
        if(x<n)possible=x==y?1:all^1;
        for(int dest:{y,x}){
            if(dest>=n)continue;
            for(int i:at[dest]){
                int j=i-1;
                while(j>=e[i].first&&!(bit(e[j].y)&yes))--j;
                int from=j<e[i].first?n:e[j].y;
                if(!((from==x&&dest==y)||(dest==x&&from==y)))continue;
                Word d=1;
                for(int l=i;l>j;--l){
                    if(l!=i&&!(free&bit(e[l].y)))continue;
                    Word active=l==i?d:(d&~Word(1));
                    Word next=l==i?0:d;
                    for(Word v=e[l].options;v;v&=v-1){
                        int z=__builtin_ctzll(v);
                        if(from!=x)z=m-z;
                        next|=(active>>z)|((active<<(m-z))&all);
                    }
                    d=next;
                }
                possible&=d;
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
                int x=n;
                Word d=e[i].options;
                for(int j=i-1;j>=e[i].first&&d!=all;--j){
                    auto &v=e[j];
                    if(bit(v.y)&yes){x=v.y;break;}
                    if(bit(v.y)&free){
                        Word q=d&~Word(1);
                        d|=rotate(q,v.a)|rotate(q,v.b);
                    }
                }
                if(d==all)continue;
                if(x!=n){
                    d&=x==y?1:all^1;
                    if(touched[y][x]==serial)d&=negate(diff[y][x]);
                }
                if(touched[x][y]==serial)d&=diff[x][y];
                if(!d){
                    assert(confirm_arc(yes,free,x,y));
                    ++arcs;return true;
                }
                touched[x][y]=serial;diff[x][y]=d;
            }
        }
        return false;
    }
