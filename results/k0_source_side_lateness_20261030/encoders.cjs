'use strict';
// K0 physical implementation reused unchanged; only this task's null RNG is new.
const crypto=require('crypto'),E=require('../marathon22_s2_late_returns_20261030/encoders.cjs');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([398000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
module.exports={...E,rng};
