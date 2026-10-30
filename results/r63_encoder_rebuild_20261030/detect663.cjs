'use strict';
// Independent exhaustive windows, expressed with fresh bijection maps per start.
const fs=require('fs'),readline=require('readline');
function detect(S){
 const cuts=S.map((v,i)=>{let best=0;for(let j=0;j<i;j++){let k=0;while(k<Math.min(v.length,S[j].length)&&v[k]===S[j][k])k++;best=Math.max(k,best);}return best;});let H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const a=S[i],b=S[j];
  for(let off=1-a.length;off<b.length;off++){
   let lo=Math.max(cuts[i],cuts[j]-off,0,-off),hi=Math.min(a.length,b.length-off),previous=-1;if(hi-lo<24)continue;
   for(let left=lo;left<hi;left++){
    const f=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1);let end=left,kinds=0,equal=0;
    while(end<hi){let x=a[end],y=b[end+off];if((f[x]>=0&&f[x]!==y)||(rev[y]>=0&&rev[y]!==x))break;if(f[x]<0){f[x]=y;rev[y]=x;kinds++;}equal+=x===y;end++;}
    let n=end-left;if(end!==previous&&n>=24&&equal*4<=n&&n-kinds>=3){let arrows=[];for(let x=0;x<83;x++)if(f[x]>=0)arrows.push([x,f[x]]);H.push({i,j,start:left,end,other_start:left+off,other_end:end+off,offset:off,length:n,strength:n-kinds,distinct:kinds,literal_equalities:equal,arrows});}previous=end;
   }
  }
 }return H;
}
async function main(){let input=readline.createInterface({input:fs.createReadStream(process.argv[2]),crlfDelay:Infinity}),fd=fs.openSync(process.argv[3],'wx');for await(const line of input){let p=JSON.parse(line),H=detect(p.S);fs.writeSync(fd,JSON.stringify({trial:p.trial,id:p.id,H})+'\n');}fs.closeSync(fd);}
if(require.main===module)main();module.exports={detect};
