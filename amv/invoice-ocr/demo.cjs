'use strict';
const assert=require('node:assert/strict');
// Optional image input requires local Tesseract CLI with English language data.
const {execFileSync}=require('node:child_process');
const {resolve}=require('node:path');
function review(text) {
  const result={items:[],flags:[]};
  let total=null;
  for(const line of text.trim().split(/\r?\n/)) {
    const row=line.trim().replace(/\s+/g,' ');
    if(!row) continue;
    const m=row.match(/^([A-Z0-9-]+) (\d+) (\d+\.\d{2})$/);
    const sum=row.match(/^TOTAL (\d+\.\d{2})$/);
    if(sum && total===null) total=Number(sum[1].replace('.',''));
    else if(m && +m[2]>0 && Number.isSafeInteger(+m[2]*Number(m[3].replace('.',''))))
      result.items.push({sku:m[1],qty:+m[2],unitCents:Number(m[3].replace('.',''))});
    else result.flags.push('Review row: '+row);
  }
  result.cents=result.items.reduce((n,i)=>n+i.qty*i.unitCents,0);
  if(!result.items.length || !Number.isSafeInteger(result.cents) || total!==result.cents)
    result.flags.push('Check invoice total and line items');
  return result;
}
const sample='BK-7 2 12.50\nPEN 3 1.00\nTOTAL 28.00';
assert.deepEqual(review(sample).flags,[]);
assert.equal(review(sample).cents,2800);
assert.ok(review(sample.replace('12','I2')).flags.length);
assert.ok(review('PEN 1 2.00').flags.length);
console.log(review(process.argv[2] ? execFileSync('tesseract',[resolve(process.argv[2]),'stdout','--psm','6'],{encoding:'utf8',timeout:20000}) : sample));
