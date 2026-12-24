/* Fotoclub De Sprengen: combineert opeenvolgende tekstkaarten tot één tekstvlak.
   Werkt op alle openbare pagina's zonder fotogalerijen, jaar-kaarten of knoppen te wijzigen. */
(()=>{
 const view=document.getElementById('view');
 if(!view)return;
 const style=document.createElement('style');
 style.textContent=`
 .sprengen-tekstvlak{background:#fff;border:1px solid #dce5eb;border-radius:14px;padding:20px 24px;margin:14px 0;line-height:1.65;box-shadow:0 2px 7px #153b5a0a}
 .sprengen-tekstvlak p{margin:0 0 13px;white-space:pre-line}
 .sprengen-tekstvlak p:last-child{margin-bottom:0}
 .sprengen-tekstvlak .sprengen-tussenkop{font-weight:750;font-size:1.06em;margin:16px 0 8px;color:#143b60}
 @media(max-width:600px){.sprengen-tekstvlak{padding:16px}}
 `;
 document.head.append(style);
 let running=false;
 function combine(){
  if(running)return;
  running=true;
  try{
   const children=[...view.children];
   let segment=[];
   const flush=()=>{
    if(segment.length<2){segment=[];return}
    const first=segment[0];
    const panel=document.createElement('section');
    panel.className='sprengen-tekstvlak';
    panel.setAttribute('aria-label','Pagina-informatie');
    for(const old of segment){
     const text=(old.textContent||'').trim();
     if(!text)continue;
     const para=document.createElement('p');
     para.textContent=text;
     if(text.length<85 && !/[.!?]$/.test(text) && !text.includes(':'))para.className='sprengen-tussenkop';
     panel.append(para);
    }
    first.before(panel);
    segment.forEach(el=>el.remove());
    segment=[];
   };
   for(const el of children){
    // Only direct text cards. Leave nested gallery, year, links and photo cards intact.
    const eligible=el.matches('.card')&&!el.matches('.program-note')&&!el.querySelector('button,img,a,input,select,textarea,.photos,.grid');
    if(eligible)segment.push(el);else flush();
   }
   flush();
  }finally{running=false}
 }
 const observer=new MutationObserver(()=>{if(!running)queueMicrotask(combine)});
 observer.observe(view,{childList:true});
 combine();
})();
