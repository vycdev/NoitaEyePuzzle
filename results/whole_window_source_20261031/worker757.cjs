'use strict';
const fs=require('fs'),S=require('./generated/pinned745/source745.cjs'),L=require('./laws757.cjs'),W=require('./generated/pinned745/worker745.cjs');
const cache=new Map(process.env.SOURCE757_CACHE?fs.readFileSync(process.env.SOURCE757_CACHE,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse).filter(x=>!x.status).map(x=>[x.trial+'|'+x.law,x]):[]);
const old=S.make,ids=new Set(L.settings.map(x=>x.id));S.make=(law,trial,b)=>ids.has(law)?(cache.get(trial+'|'+law)||L.make(law,trial,b)):old(law,trial,b);
W.run(JSON.parse(fs.readFileSync(process.argv[2])),process.argv[3],+process.argv[4]);
