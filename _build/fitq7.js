/* lecture 7 on: the question column beside a live sheet grows, at most 1.3 times, until it reaches the bottom of the sheet. Measured with every reveal shown. */
(function(){
 function one(q){const s=q.closest('.slide'),k0=(s.getBoundingClientRect().height/720)||1,limit=720-36-8;
  const hid=[...q.querySelectorAll('.st:not(.show)')];hid.forEach(e=>e.classList.add('show'));s.classList.add('afm');
  const set=z=>{q.style.zoom=z;},last=()=>[...q.children].filter(e=>e.offsetParent!==null).pop();
  const ok=()=>{const l=last();if(!l)return false;return (l.getBoundingClientRect().bottom-s.getBoundingClientRect().top)/k0<=limit&&![...q.querySelectorAll('*')].some(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline');};
  set(1);if(ok()){let lo=1,hi=1.3;for(let i=0;i<6;i++){const m=(lo+hi)/2;set(m);if(ok())lo=m;else hi=m;}set(lo);}
  s.classList.remove('afm');hid.forEach(e=>e.classList.remove('show'));}
 const qs=[...document.querySelectorAll('.slide.qslide .xlq.qx>.qr')],all=()=>qs.forEach(one);
 const prev=window.__autofit;window.__autofit=()=>{prev&&prev();all();};
 /* once at load and once when every face has arrived: each pass lays out all the slides, so it is not repeated for every face */
 all();if(document.fonts)Promise.all([...document.fonts].map(f=>f.load().catch(()=>{}))).then(all);
})();
