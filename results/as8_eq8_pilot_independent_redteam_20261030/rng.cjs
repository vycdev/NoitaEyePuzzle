'use strict';
// Historical 386 namespace, shared deterministic RNG law; no producer imports.
const crypto=require('crypto');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([386000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
module.exports={rng};
