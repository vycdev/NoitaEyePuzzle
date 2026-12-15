// Precompute unions on small blocks. The forward solver fills each
// entry by rotation. The checker enumerates all pairs with opposite signs.
struct Support {
    U chunk[4][256];
    void fill(U singleton[32]){
        for(int i=0;i<4;i++){
            chunk[i][0]=0;
            for(int j=1;j<256;j++)
                chunk[i][j]=chunk[i][j&(j-1)]|singleton[i*8+low(j)];
        }
    }
    U image(U set) const {
        return chunk[0][set&255] | chunk[1][(set>>8)&255] |
               chunk[2][(set>>16)&255] | chunk[3][set>>24];
    }
};
