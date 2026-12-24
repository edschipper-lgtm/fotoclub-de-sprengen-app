/* Fotoclub De Sprengen - jaarprogramma in kaarten. Laadt openbare site-content.json. */
(()=>{
 const months='januari februari maart april mei juni juli augustus september oktober november december'.split(' ');
 const monthExpr=months.join('|');
 const dateRx=new RegExp('\\b(\\d{1,2})\\s+('+monthExpr+')\\s+(20\\d{2})\\b','gi');
 const host=document.querySelector('#view');if(!host)return;
 const css=document.createElement('style');css.textContent=`.jp-intro{background:linear-gradient(125deg,#143b60,#327d9b);color:white;border-radius:16px;padding:25px;margin:14px 0 22px}.jp-intro h2{margin:0 0 8px}.jp-years{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}.jp-year{background:white;border:1px solid #dce5eb;border-radius:16px;overflow:hidden;box-shadow:0 3px 12px #153b5a13}.jp-year>h2{margin:0;background:#194f73;color:white;padding:16px 20px}.jp-list{padding:14px}.jp-event{display:flex;gap:14px;align-items:flex-start;padding:12px;border-bottom:1px solid #e5edf2}.jp-event:last-child{border-bottom:0}.jp-date{min-width:64px;text-align:center;border-radius:10px;background:#e9f2f8;padding:8px;color:#143b60}.jp-date strong{display:block;font-size:24px}.jp-date span{font-size:12px;text-transform:capitalize}.jp-event p{margin:5px 0;color:#3e5c71;font-size:14px}.jp-badge{display:inline-block;font-size:12px;font-weight:700;border-radius:12px;background:#fff1c7;padding:4px 9px;margin-top:4px}.jp-other{background:white;padding:16px;border-radius:12px;margin-top:18px}.jp-other p{line-height:1.6}.jp-year a{color:inherit}`;document.head.append(css);
 let lastSignature='',working=false;
 async function decorate(){if(working)return;const active=document.querySelector('#nav button.active');if(!active||!(/jaarprogramma/i.test(active.textContent)))return;
 const title=host.querySelector('h1');if(!title)return;
 let json;try{const res=await fetch('./site-content.json',{cache:'no-store'});if(!res.ok)return;json=await res.json()}catch{return}
 const item=json.pages?.program;if(!item)return;
 const blocks=(item.blocks||[]).filter(x=>typeof x==='string');const signature=JSON.stringify(blocks);if(lastSignature===signature&&host.querySelector('.jp-years'))return;
 const text=blocks.join('\n');let matches=[...text.matchAll(dateRx)];if(!matches.length)return;
 const mentorDates=new Set(['29 september 2026','3 november 2026','12 januari 2027','2 maart 2027','11 mei 2027']);
 const clubDates=new Set(['15 september 2026','20 oktober 2026','17 november 2026','15 december 2026','19 januari 2027','16 februari 2027','16 maart 2027','20 april 2027','18 mei 2027']);
 const entries=[];for(const m of matches){const key=`${Number(m[1])} ${m[2].toLowerCase()} ${m[3]}`;let type=mentorDates.has(key)?'Mentoraat':clubDates.has(key)?'Clubavond':'Bijzondere activiteit';if(key==='16 februari 2027')type='Jaarvergadering';if(key==='29 september 2026')entries.push({year:m[3],day:m[1],month:m[2],type:'Activiteit Noordgouw'});entries.push({year:m[3],day:m[1],month:m[2],type})}
 const unique=new Map();for(const e of entries)unique.set(`${e.year}-${e.month}-${e.day}-${e.type}`,e);
 const years=[...new Set([...unique.values()].map(e=>e.year))].sort();if(!years.length)return;
 working=true;const intro=document.createElement('section');intro.className='jp-intro';intro.innerHTML='<h2>📅 Jaarprogramma Fotoclub De Sprengen</h2><p>Clubavonden en bijzondere activiteiten, overzichtelijk per kalenderjaar.</p>';
 const grid=document.createElement('div');grid.className='jp-years';for(const year of years){const card=document.createElement('section');card.className='jp-year';const h=document.createElement('h2');h.textContent='📆 '+year;card.append(h);const list=document.createElement('div');list.className='jp-list';for(const e of [...unique.values()].filter(e=>e.year===year)){const row=document.createElement('div');row.className='jp-event';const date=document.createElement('div');date.className='jp-date';const day=document.createElement('strong');day.textContent=e.day;const month=document.createElement('span');month.textContent=e.month;date.append(day,month);const info=document.createElement('div');const b=document.createElement('strong');b.textContent=e.type;const sub=document.createElement('p');sub.textContent=e.type==='Mentoraat'?'19.30-22.00 uur · Lounge, De Heerd':'19.30 uur · De Heerd, Heerde';info.append(b,sub);row.append(date,info);list.append(row)}card.append(list);grid.append(card)}
 const extra=document.createElement('section');extra.className='jp-other';extra.append(Object.assign(document.createElement('h2'),{textContent:'Overige informatie'}));for(const b of blocks){if(!dateRx.test(b)){const p=document.createElement('p');p.textContent=b;extra.append(p)}dateRx.lastIndex=0}
 host.replaceChildren(title,intro,grid,extra);lastSignature=signature;working=false;
 }
 const observer=new MutationObserver(()=>{if(!working)queueMicrotask(decorate)});observer.observe(host,{childList:true});document.querySelector('#nav')?.addEventListener('click',()=>setTimeout(decorate,150));setTimeout(decorate,900);
})();
