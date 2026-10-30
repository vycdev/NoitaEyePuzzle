'use strict';
// Execute only the named, unchanged detector module, replacing its source-factory
// import by the sole definition it uses: longest common prefix.
const fs=require('fs'),vm=require('vm'),path=require('path');
const filename=path.resolve('scripts/marathon8b_detector_20261029.cjs');
const source=fs.readFileSync(filename,'utf8');
const lcp=(a,b)=>{let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;};
const m={exports:{}};
const req=x=>x==='./related_text_models_20261025.cjs'?{lcp}:require(x);
vm.runInThisContext('(function(require,module,exports,__dirname){'+source+'\n})',{filename})(req,m,m.exports,path.dirname(filename));
const S=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(m.exports.detect(S)));
