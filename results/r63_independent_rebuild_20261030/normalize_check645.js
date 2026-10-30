// Independent JavaScript Unicode normalization audit on the nine explicitly pinned public books.
const fs=require('fs'), crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030';
const list=JSON.parse(fs.readFileSync(root+'/reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json')).source.books;
const out=[];
for(const b of list){let s=fs.readFileSync(root+'/generated/public/'+b.path,'utf8');let m=s.match(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(m)s=s.slice(m.index+m[0].length);m=s.match(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(m)s=s.slice(0,m.index);s=s.toUpperCase().replace(b.language==='fi'?/[^A-ZÄÖÅ]+/g:/[^A-Z]+/g,' ').trim();out.push({book:b.book,length:s.length,sha256:crypto.createHash('sha256').update(s).digest('hex')});}
process.stdout.write(JSON.stringify(out,null,2)+'\n');
