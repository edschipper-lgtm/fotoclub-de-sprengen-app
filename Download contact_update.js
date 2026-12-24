/* Fotoclub De Sprengen - contactgegevens en opmaak.
   Werkt op de bestaande index.html zonder synchronisatiebestanden te wijzigen. */
(()=>{
 const view=document.getElementById('view');if(!view)return;
 const email='fotoclubdesprengen@gmail.com';
 const style=document.createElement('style');style.textContent='.sprengen-mail{color:#176a9c;text-decoration:underline;text-underline-offset:3px;font-weight:500}.sprengen-mail:hover{color:#0b4264}';document.head.append(style);
 let running=false;
 function update(){if(running)return;const active=document.querySelector('#nav button.active');if(!active||!active.textContent.includes('Contact'))return;
  const panel=view.querySelector('.text-panel');if(!panel)return;
  running=true;
  try{
   let secretariaat=false,linked=false;
   for(const p of panel.querySelectorAll('p')){
    const text=p.textContent.trim();
    if(/^secretariaat$/i.test(text)){secretariaat=true;p.classList.remove('subhead');p.style.fontWeight='400';continue}
    if(secretariaat&&(/^(p\/a\b|prof\.|8181\b|m\. mornout)/i.test(text)||/^(p\/a\b|prof\.|8181\b)/i.test(text))){p.classList.remove('subhead');p.style.fontWeight='400'}
    if(/^e-?mail\s*:/i.test(text)||text.includes('[email protected]')||text.includes('[email protected]')||text.includes('email protected')){
     p.replaceChildren(document.createTextNode('E-mail: '));const a=document.createElement('a');a.className='sprengen-mail';a.href='mailto:'+email;a.textContent=email;p.append(a);p.classList.remove('subhead');p.style.fontWeight='400';linked=true;
    }
   }
   if(!linked){const p=document.createElement('p');p.textContent='E-mail: ';const a=document.createElement('a');a.href='mailto:'+email;a.textContent=email;a.className='sprengen-mail';p.append(a);panel.append(p)}
  }finally{running=false}
 }
 const observer=new MutationObserver(()=>{if(!running)queueMicrotask(update)});observer.observe(view,{childList:true,subtree:false});document.querySelector('#nav')?.addEventListener('click',()=>setTimeout(update,100));setTimeout(update,500);
})();
