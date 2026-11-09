 // Exact image-union cache for the new chart-only hosts. No pruning change.
 vector<array<Bits,128>> fastLut;array<unsigned,12> fastChunks{};int fastPK=-1;
 void fastReset(){Bits image=0;for(int a=0;a<A;a++)image|=Bits(1)<<sites[a];for(int c=0;c<12;c++)fastChunks[c]=(unsigned)(image>>(7*c))&127;}
 Bits fastMask(int b,bool post,int j){
  int pk=32*key.P+key.k;
  if(fastPK!=pk){
   fastLut.clear();fastLut.resize(9*24*12);
   for(int kind=0;kind<9;kind++)for(int jj=0;jj<key.P;jj++)for(int ch=0;ch<12;ch++)for(int v=1;v<128;v++){
    int x=ch*7+__builtin_ctz((unsigned)v);Bits m=0;
    if(x<83)for(int dv=0;dv<r;dv++){int y=ranks[((jj+dv)%key.P)+key.P*key.k][x];m|=Bits(1)<<charts[kind][y];}
    auto&tab=fastLut[(kind*24+jj)*12+ch];tab[v]=tab[v&(v-1)]|m;
   }fastPK=pk;
  }
  int kind=post?b:0;Bits m=0;for(int ch=0;ch<12;ch++)m|=fastLut[(kind*24+j)*12+ch][fastChunks[ch]];return m;
 }
