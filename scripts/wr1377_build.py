"""Make the W4 copy; index and frozen1370 search order stay byte-identical."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/ix83_1375_refill.cpp').read_text()
s=s.replace('// INDEX83/1375:','// WIDEREFILL/1377: W4 catalogue; frozen1370 order. Based on INDEX83/1375:')
s=s.replace(' void makecatalogue(){',' bool w4=true;\n void makecatalogue(){',1)
at=s.index('  for(int u=0;u<n;++u)')
s=s[:at]+'''  if(w4){
   for(int k=2;k<=4;++k){
    vector<int> sites;
    function<void(int)> choose=[&](int first){
     if(int(sites.size())==k){auto image=sites;
      do{bool der=true;for(int j=0;j<k;++j)der&=sites[j]!=image[j];if(!der)continue;
       Row row;row.len=k;for(int j=0;j<k;++j){row.site[j]=sites[j];row.image[j]=image[j];row.support|=Mask(1)<<sites[j];}catalogue.push_back(row);
      }while(next_permutation(image.begin(),image.end()));return;
     }
     for(int v=first;v<n;++v){sites.push_back(v);choose(v+1);sites.pop_back();}
    };choose(0);
   }return;
  }
'''+s[at:]
s=s.replace('   if(moved!=0&&moved!=3&&moved!=4)return false;\n   if(moved==4)for(int r=0;r<n;++r)if(row[row[r]]!=r)return false;',
'''   if(w4){if(moved>4)return false;}
   else{if(moved!=0&&moved!=3&&moved!=4)return false;
    if(moved==4)for(int r=0;r<n;++r)if(row[row[r]]!=r)return false;}
''')
s=s.replace('int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;',
'''int main(int argc,char**argv){
 if(argc==5&&string(argv[1])=="--catalogue"){
  Solver s;s.n=stoi(argv[2]);s.w4=string(argv[3])=="W4";s.makecatalogue();ofstream o(argv[4]);
  for(const auto&row:s.catalogue){vector<int> dense(s.n);iota(dense.begin(),dense.end(),0);for(int j=0;j<row.len;++j)dense[row.site[j]]=row.image[j];for(int y:dense)o<<y<<' ';o<<'\\n';}return 0;
 }
 if(argc!=3&&argc!=4&&argc!=5)return 2;''')
s=s.replace('s.out=argv[2];if(argc==4){','s.out=argv[2];if(argc==5)s.w4=string(argv[4])!="L1249";if(argc>=4){')
base=(R/'scripts/ix83_1375_refill.cpp').read_text()
assert s[s.index(' // Global beam ranking'):s.index('\n void run(){')]==base[base.index(' // Global beam ranking'):base.index('\n void run(){')]
(R/'scripts/wr1377_refill.cpp').write_text(s)
