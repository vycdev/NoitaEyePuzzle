'use strict';
const fs=require('fs'),Module=require('module'),path=require('path');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane8/results/joint_corner_saved_independent_census_20261029/generated';
const manifest=JSON.parse(fs.readFileSync(root+'/source_dependencies.json','utf8'));
const allowed=new Set(manifest.authenticated.map(x=>x.path));
allowed.add('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/source_provider.cjs');
const original=Module._load;const loaded=new Set();
Module._load=function(request,parent,isMain){
 const resolved=Module._resolveFilename(request,parent,isMain);
 if(path.isAbsolute(resolved)){if(!allowed.has(resolved))throw Error('unapproved source module: '+resolved);loaded.add(resolved);}
 return original.apply(this,arguments);
};
const read=fs.readFileSync;const reads=new Set();
fs.readFileSync=function(p,...args){
 if(typeof p==='string' && path.isAbsolute(p)){const full=path.resolve(p);if(!allowed.has(full))throw Error('unapproved source read: '+full);reads.add(full);}
 return read.call(this,p,...args);
};
process.on('exit',()=>fs.writeFileSync(root+'/source_runtime_access.json',JSON.stringify({loaded:[...loaded].sort(),reads:[...reads].sort()})+'\n'));
