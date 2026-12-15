'use strict';
const assert=require('node:assert/strict');
// Explicit offsets allow overnight shifts. Threshold is a demo setting.
function shift(start,end,breakMin=0,threshold=480) {
  const stamp=s=>/T\d\d:\d\d(Z|[+-]\d\d:\d\d)$/.test(s)?Date.parse(s):NaN;
  const elapsed=(stamp(end)-stamp(start))/60000;
  if(!Number.isInteger(elapsed)||elapsed<=0||elapsed>1440||
     !Number.isInteger(breakMin)||breakMin<0||breakMin>=elapsed||
     !Number.isInteger(threshold)||threshold<=0) throw Error('Review time record');
  const worked=elapsed-breakMin;
  return {worked,regular:Math.min(worked,threshold),extra:Math.max(0,worked-threshold)};
}
const start='2026-01-10T21:00+05:30', end='2026-01-11T06:30+05:30';
assert.deepEqual(shift(start,end,30),{worked:540,regular:480,extra:60});
assert.throws(()=>shift(end,start));
assert.throws(()=>shift(start,end,600));
assert.equal(shift(start,end,120).extra,0);
console.log(shift(start,end,30));
