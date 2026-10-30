'use strict';
// Reuse 483 byte for byte except the single registered TC level substitution.
// Compile at its original filename so the dependency resolution is identical.
const fs=require('fs'),path=require('path'),Module=require('module'),crypto=require('crypto');
const root=path.resolve(__dirname,'..');
const filename=path.join(__dirname,'w1_e2_coset_global_generators_20261030.cjs');
const original=fs.readFileSync(filename,'utf8');
if(crypto.createHash('sha256').update(original).digest('hex')!=='bb231f20084b511d3573bbd6e851f8124a00dae795b66c07aa5badfcbf0ed91e')throw Error('483 generator pin');
const [seedArg,countArg,levelArg,dst]=process.argv.slice(2),seed=+seedArg,count=+countArg,level=+levelArg;
if(![2,3].includes(level))throw Error('TC level');
const needle='m:16,level:3,trial,c:.015673386';
if(original.split(needle).length!==2)throw Error('unique level site');
const code=original.replace(needle,`m:16,level:${level},trial,c:.015673386`);
const m=new Module(filename,module);m.filename=filename;m.paths=Module._nodeModulePaths(path.dirname(filename));m._compile(code,filename);
const rows=[];
for(let i=0;i<count;i++){
 const p=m.exports.k0(seed+i,i%2?'fi':'en');rows.push({...p,arm:'K0',TC_level:level});
 if((i+1)%16===0)process.stderr.write(JSON.stringify({generated:i+1,total:count,TC_level:level})+'\n');
}
fs.writeFileSync(dst,JSON.stringify(rows)+'\n',{flag:'wx'});
