/* Built by scripts/site/build.py. Offers the visitor's own language once, never redirects. */
(function(){
  var L={
 "en": [
  "This page is also available in English.",
  "Read in English",
  "Close"
 ],
 "de": [
  "Diese Seite gibt es auch auf Deutsch.",
  "Auf Deutsch lesen",
  "Schließen"
 ],
 "es-419": [
  "Esta página también está disponible en español de Latinoamérica.",
  "Leer en español",
  "Cerrar"
 ],
 "es-ES": [
  "Esta página también está disponible en español de España.",
  "Leer en español",
  "Cerrar"
 ],
 "fr": [
  "Cette page existe aussi en français.",
  "Lire en français",
  "Fermer"
 ],
 "it": [
  "Questa pagina è disponibile anche in italiano.",
  "Leggi in italiano",
  "Chiudi"
 ],
 "ja": [
  "このページは日本語でもご覧いただけます。",
  "日本語で読む",
  "閉じる"
 ],
 "ko": [
  "이 페이지는 한국어로도 볼 수 있어요.",
  "한국어로 보기",
  "닫기"
 ],
 "pt-BR": [
  "Esta página também está disponível em português do Brasil.",
  "Ler em português",
  "Fechar"
 ],
 "pt-PT": [
  "Esta página também está disponível em português de Portugal.",
  "Ler em português",
  "Fechar"
 ],
 "zh-Hant": [
  "本頁也提供繁體中文版。",
  "閱讀繁體中文版",
  "關閉"
 ]
};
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
