'use strict';
const assert=require('node:assert/strict');
// Local intent classifier using cosine similarity over word counts.
const faq = [
  ['return returns refund damaged book exchange','Keep the receipt and request a return review.'],
  ['delivery shipping track shipment order status','Open Orders and select Track shipment.'],
  ['payment charged twice duplicate debit','Report the transaction reference through secure support. Never share a PIN.']
];
function words(s) { return s.toLowerCase().match(/[a-z]+/g) || []; }
function similarity(a,b) {
  const x=words(a), y=words(b);
  const dot=(p,q)=>p.reduce((n,w)=>n+q.filter(t=>t===w).length,0);
  return dot(x,y)/Math.sqrt(dot(x,x)*dot(y,y)) || 0;
}
function reply(question) {
  const ranked=faq.map(([topic,answer])=>({answer,score:similarity(question,topic)}))
    .sort((a,b)=>b.score-a.score);
  return ranked[0].score >= 0.25 && ranked[0].score-ranked[1].score > 0.08
    ? ranked[0].answer : 'Please contact a support agent.';
}
assert.equal(reply('track my order'),faq[1][1]);
assert.equal(reply('charged twice'),faq[2][1]);
assert.equal(reply(''),reply('opening hours'));
assert.equal(reply('refund delivery'),reply(''));
console.log(reply(process.argv.slice(2).join(' ') || 'return a damaged book'));
