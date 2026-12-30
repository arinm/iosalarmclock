/* Built by scripts/site/build.py. Offers the visitor's own language once, never redirects. */
(function(){
  var L=[[data]];
  var here=document.documentElement.lang, KEY='punctual-lang';
  function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function set(v){try{localStorage.setItem(KEY,v)}catch(e){}}
  document.querySelectorAll('.lang-menu a,.foot-langs a').forEach(function(a){
    a.addEventListener('click',function(){set(a.hreflang)});
  });
  function match(tag){
    var t=tag.toLowerCase(), b=t.split('-')[0];
    if(b==='es') return t==='es-es'?'es-ES':'es-419';
    if(b==='pt') return t==='pt'||t==='pt-br'?'pt-BR':'pt-PT';
    if(b==='zh') return /hant|-tw|-hk|-mo/.test(t)?'zh-Hant':null;
    return L[b]?b:null;
  }
  if(get()) return;
  var want=null, list=navigator.languages||[navigator.language||''];
  for(var i=0;i<list.length&&!want;i++) want=match(list[i]);
  if(!want||want.split('-')[0]===here.split('-')[0]) return;
  var link=document.querySelector('.foot-langs a[hreflang="'+want+'"]');
  if(!link) return;
  var box=document.createElement('div'), s=document.createElement('span'), a=document.createElement('a'), x=document.createElement('button');
  box.className='suggest'; box.lang=want; box.setAttribute('role','region'); box.setAttribute('aria-label',L[want][0]);
  s.textContent=L[want][0]; a.textContent=L[want][1]; a.href=link.getAttribute('href'); a.hreflang=want;
  x.type='button'; x.setAttribute('aria-label',L[want][2]);
  x.innerHTML='<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';
  a.onclick=function(){set(want)}; x.onclick=function(){set(here);box.remove()};
  box.append(s,a,x); document.body.append(box);
})();
