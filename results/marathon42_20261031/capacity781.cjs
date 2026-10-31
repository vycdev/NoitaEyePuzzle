console.log('781_CAPACITY_NODE_ENTRY');
const fs=require('fs'),B=require('../marathon37_20261030/source743.cjs').Books;
const hb=()=>fs.writeFileSync(process.env.HEARTBEAT_PATH,String((process.cpuUsage().user+process.cpuUsage().system)/1e6));hb();setInterval(hb,10000).unref();
const [part,dest]=process.argv.slice(2),out=[];
for(const [i,b] of B.load().entries())if(i%2===+part){let c=new Map();for(let t=0;t+24<=b.text.length;t++){let k=b.text.slice(t,t+24);c.set(k,(c.get(k)||0)+1);}let three=0,max=0;for(const n of c.values()){three+=n>=3;max=Math.max(max,n);}out.push({book:b.book,language:b.language,characters:b.text.length,distinct_24strings:c.size,at_least_three:three,top_count:max});console.log('781_CAPACITY_BOOK',b.book,three,max);}
fs.writeFileSync(dest,JSON.stringify(out));
