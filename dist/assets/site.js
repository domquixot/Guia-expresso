(function(){
  var d=new Date(),dias=['domingo','segunda-feira','terça-feira','quarta-feira','quinta-feira','sexta-feira','sábado'],
  m=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  var h=document.getElementById('hoje'); if(h) h.textContent=(function(s){return s.charAt(0).toUpperCase()+s.slice(1)})(dias[d.getDay()]+', '+d.getDate()+' de '+m[d.getMonth()]+' de '+d.getFullYear());
  var c=document.getElementById('cookie-aviso');
  if(c&&!localStorage.getItem('cookies-ok')){c.hidden=false;c.querySelector('button').onclick=function(){localStorage.setItem('cookies-ok','1');c.hidden=true;mostrarBarra();};}
  document.querySelectorAll('.sh-cp').forEach(function(b){b.onclick=function(){navigator.clipboard&&navigator.clipboard.writeText(b.dataset.url);b.textContent='Link copiado!';};});
  var barra=document.querySelector('.barra-cta'); 
  function mostrarBarra(){if(barra) barra.classList.toggle('on',window.scrollY>600&&!(c&&!c.hidden));}
  window.addEventListener('scroll',mostrarBarra,{passive:true});
})();
