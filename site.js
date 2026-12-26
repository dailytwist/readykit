(function(){
var b=document.querySelector('.menu-btn'),n=document.getElementById('mainnav');
if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu');document.body.classList.toggle('nav-open',o);});
n.addEventListener('click',function(e){if(e.target.tagName==='A'){n.classList.remove('open');b.setAttribute('aria-expanded','false');document.body.classList.remove('nav-open');}});}
var p=document.getElementById('promo');
if(p&&Date.now()>Date.UTC(2027,0,11,8))p.remove();
var here=location.pathname.split('/').pop()||'index.html';
document.querySelectorAll('#mainnav a').forEach(function(a){if(a.getAttribute('href')===here)a.setAttribute('aria-current','page');});
})();
