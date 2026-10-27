// Reuse the frozen ordinary substitution implementation on exact ring tokens.
// Build prepends the historical definitions before their main, byte for byte.

int main(int argc,char**argv){try{
 if(argc!=8)throw runtime_error("token_packet A table coords seconds seed output");
 Wake wake;Data d(argv[1],stoi(argv[2]));
 // The packet labels already are ring sites, so no progressive time is added.
 fill(d.t.begin(),d.t.end(),0);
 substitution(d,argv[3],argv[4],stod(argv[5]),stoull(argv[6]),argv[7],false);return 0;
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
