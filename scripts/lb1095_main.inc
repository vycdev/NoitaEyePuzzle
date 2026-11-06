int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream probe(argv[1]);string mode;probe>>mode;probe.close();
 if(mode!="LATENT")return lb1095_full_main(argc,argv);
 ifstream in(argv[1]);in>>mode;LatentSolver s;int nb,nclasses,enumerate;
 in>>s.ns>>s.na>>s.pairs>>s.cap>>s.seed>>nb>>s.physicalOrigin>>s.affine>>enumerate;
 s.enumerateAll=enumerate;s.xcount=min(14,s.na);s.ycount=min(13,s.ns-s.na);
 s.full=(Mask(1)<<s.ns)-1;s.letters=(Mask(1)<<s.na)-1;
 s.pt.resize(nb);s.ct.resize(nb);s.cls.resize(nb);s.fixedI.resize(s.ns);s.fixedB.resize(s.na);s.fixedM.resize(s.na*s.ns);
 for(int&v:s.fixedI)in>>v;for(int&v:s.fixedB)in>>v;for(int&v:s.fixedM)in>>v;
 in>>nclasses;s.classInitial.assign(nclasses,s.letters);
 for(int c=0;c<nclasses;c++){int value;in>>value;if(value>=0)s.classInitial[c]=bit(value);if(value== -2)s.initialValid=false;}
 for(int b=0;b<nb;b++){int n;in>>n;s.pt[b].resize(n);s.ct[b].resize(n);s.cls[b].resize(n);
   for(int&v:s.pt[b])in>>v;for(int&v:s.ct[b])in>>v;for(int&v:s.cls[b])in>>v;}
 int np;in>>np;for(int i=0;i<np;i++){array<int,5> h;for(int&v:h)in>>v;s.passages.push_back(h);}
 int nn;in>>nn;for(int i=0;i<nn;i++){int c,d;in>>c>>d;s.unequal.push_back({c,d});}
 if(!in)return 3;s.stopfile=string(argv[1])+".STOP";s.run();s.output(argv[2]);cerr<<"done seconds="<<s.elapsed()<<" nodes="<<s.nodes<<"\n";return 0;
}
