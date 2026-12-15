'use strict';
const assert=require('node:assert/strict');
// Track stock by location and SKU. Suggest replenishment using recent sales.
function transfer(stock, from, to, sku, qty) {
  if (!Number.isSafeInteger(qty) || qty <= 0 || from === to ||
      !Object.hasOwn(stock, from) || !Object.hasOwn(stock, to) ||
      !Object.hasOwn(stock[from], sku) || stock[from][sku] < qty)
    throw Error('Invalid transfer or insufficient stock');
  const next = (Object.hasOwn(stock[to], sku) ? stock[to][sku] : 0) + qty;
  if (!Number.isSafeInteger(next)) throw Error('Stock overflow');
  stock[from][sku] -= qty;
  stock[to][sku] = next;
}
function reorder(onHand, sales, leadDays, buffer) {
  if (!sales.length || ![onHand,...sales,leadDays,buffer].every(n => Number.isSafeInteger(n) && n >= 0))
    throw Error('Invalid demand data');
  const mean = sales.reduce((a,b) => a+b,0)/sales.length;
  return Math.max(0, Math.ceil(mean*leadDays)+buffer-onHand);
}
const stock = {hub:{B12:50}, north:{B12:2}, south:{}};
transfer(stock,'hub','north','B12',10);
assert.equal(stock.hub.B12,40);
assert.throws(() => transfer(stock,'north','south','B12',13));
assert.equal(stock.north.B12,12);
assert.equal(reorder(12,[3,4,5],4,2),6);
console.log(stock, 'Suggested order:',reorder(12,[3,4,5],4,2));
