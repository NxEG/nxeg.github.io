// nxeg index: search + chips + theme + the header count. No dependencies, no fixed numbers.
(function(){
  var q=document.getElementById('q'), chips=document.getElementById('chips'),
      grid=document.getElementById('grid'), count=document.getElementById('count'),
      cards=[].slice.call(grid.querySelectorAll('.app')), cat='';
  function apply(){
    var term=(q.value||'').trim().toLowerCase(), shown=0;
    cards.forEach(function(c){
      var okCat=!cat||c.dataset.cat===cat;
      var okTerm=!term||(c.dataset.text||'').toLowerCase().indexOf(term)>-1;
      var show=okCat&&okTerm;
      c.hidden=!show;                       // the CSS must carry .app[hidden]{display:none}
      if(show) shown++;
    });
    count.textContent=shown+' من '+cards.length;
    var none=grid.querySelector('.empty');
    if(!shown){ if(!none){ none=document.createElement('p'); none.className='empty'; none.textContent='مفيش نتيجة للبحث ده.'; grid.appendChild(none);} }
    else if(none){ none.remove(); }
  }
  q.addEventListener('input',apply);
  chips.addEventListener('click',function(e){
    var b=e.target.closest('.chip'); if(!b) return;
    [].forEach.call(chips.querySelectorAll('.chip'),function(c){c.setAttribute('aria-pressed',String(c===b));});
    cat=b.dataset.cat||''; apply();
  });
  // العدد في الرأس بيتحسب من الكروت نفسها، مش مكتوب في الـHTML: رقم ثابت بيتقادم
  var sub=document.querySelector('small.sub');
  if(sub){ sub.textContent=cards.length+' موقع عربي'; }

  var tb=document.getElementById('themeBtn');
  if(tb){
    var root=document.documentElement;
    var set=function(dark){ root.dataset.theme=dark?'dark':'light'; tb.setAttribute('aria-pressed',String(dark));
      try{localStorage.setItem('nx-theme',dark?'dark':'light');}catch(e){} };
    try{ var saved=localStorage.getItem('nx-theme'); if(saved) set(saved==='dark'); }catch(e){}
    tb.addEventListener('click',function(){ set(root.dataset.theme!=='dark'); });
  }
  apply();
})();
