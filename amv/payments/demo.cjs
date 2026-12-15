'use strict';
const assert=require('node:assert/strict');
// Simulated gateway callback. All amounts are integer cents.
const {createHmac,timingSafeEqual,randomBytes}=require('node:crypto');
const key=randomBytes(32);
const sign=body=>createHmac('sha256',key).update(body).digest();
const orders=new Map([['A1',{due:2800,paid:false}]]);
const processed=new Map();
function receive(body,mac) {
  if(mac.length!==32 || !timingSafeEqual(sign(body),mac)) throw Error('Invalid signature');
  const {id,order,amount,status}=JSON.parse(body);
  if(typeof id!=='string'||!id.trim()) throw Error('Missing event ID');
  if(processed.has(id)) return processed.get(id)===body?'duplicate':'conflict';
  const item=orders.get(order);
  if(!item || item.paid || item.due!==amount || status!=='captured') return 'review';
  processed.set(id,body);
  item.paid=true;
  return 'matched';
}
const raw=JSON.stringify({id:'evt1',order:'A1',amount:2800,status:'captured'});
const wrong=raw.replace('2800','2900');
assert.throws(()=>receive(wrong,sign(raw)));
assert.equal(receive(wrong,sign(wrong)),'review');
assert.equal(receive(raw,sign(raw)),'matched');
assert.equal(receive(raw,sign(raw)),'duplicate');
assert.equal(receive(wrong,sign(wrong)),'conflict');
console.log([...orders]);
