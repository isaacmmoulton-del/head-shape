// "See all cuts": every cut shows once, best first, with working pictures. Saves out-all-*.png to look at.
import {chromium} from 'playwright';import http from 'http';import fs from 'fs';
const T={html:'text/html',js:'text/javascript',css:'text/css',webp:'image/webp',png:'image/png'};
const srv=http.createServer((q,r)=>{let p='../..'+q.url.split('?')[0];if(p.endsWith('/'))p+='index.html';fs.readFile(p,(e,b)=>{r.writeHead(e?404:200,{'content-type':T[p.split('.').pop()]||'application/octet-stream'});r.end(b)})}).listen(8126);
const b=await chromium.launch({channel:'chrome'});let bad=0;
const ok=(name,pass,got)=>{if(!pass)bad++;console.log(pass?'ok  ':'FAIL',name,got??'')};
for(const [who,total] of [['f',34],['m',33]]){
  const cx=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2,serviceWorkers:'block'}),p=await cx.newPage();
  p.on('pageerror',e=>ok('page error',false,e.message));
  await p.goto('http://localhost:8126/');await p.click(`#who [data-k=${who}]`);await p.click('#go');
  const names=()=>p.$$eval('.cut h3',l=>l.map(x=>x.textContent)),first=await names();
  ok(who+' starts with the best only',first.length<=6&&first.length>0,await p.textContent('#count'));
  await p.screenshot({path:`out-all-${who}1.png`});
  await p.tap('#next');await p.waitForTimeout(900);const x=await p.evaluate(()=>document.querySelector('#cuts').scrollLeft);
  await p.tap('#all');const all=await names();
  ok(who+' shows every cut once',all.length===total&&new Set(all).size===total,await p.textContent('#count'));
  ok(who+' best stay first',first.every((n,i)=>all[i]===n));
  await p.waitForTimeout(300);ok(who+' keeps your place',Math.abs(await p.evaluate(()=>document.querySelector('#cuts').scrollLeft)-x)<3);
  const miss=await p.$$eval('.cut',l=>l.map(c=>!!c.querySelector('.miss')));
  ok(who+' unsuitable ones last',miss.lastIndexOf(false)<miss.indexOf(true),miss.filter(Boolean).length+' marked');
  const broken=await p.evaluate(async()=>{const l=[...document.querySelectorAll('.pic img')];l.forEach(i=>i.loading='eager');await Promise.all(l.map(i=>i.decode().catch(()=>0)));return l.filter(i=>!i.naturalWidth).map(i=>i.src)});
  ok(who+' pictures load',!broken.length,broken.join());
  await p.evaluate(()=>{const c=document.querySelector('#cuts');c.scrollLeft=c.scrollWidth});await p.waitForTimeout(400);
  ok(who+' arrow stops at the end',await p.isDisabled('#next'));await p.screenshot({path:`out-all-${who}2.png`});
  ok(who+' no sideways overflow',await p.evaluate(()=>document.documentElement.scrollWidth)===390);
  await p.tap('#all');ok(who+' goes back to the best',(await names()).join()===first.join());
  await p.tap('#all');await p.tap('#again');await p.click(`#who [data-k=${who}]`);await p.click('#go');
  ok(who+' next client starts fresh',(await names()).length===first.length);await cx.close();
}
await b.close();srv.close();console.log(bad?bad+' failed':'all passed');process.exitCode=bad?1:0;
