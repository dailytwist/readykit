(function(){
var b=document.querySelector('.menu-btn'),n=document.getElementById('mainnav');
if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu');document.body.classList.toggle('nav-open',o);});
n.addEventListener('click',function(e){if(e.target.tagName==='A'){n.classList.remove('open');b.setAttribute('aria-expanded','false');document.body.classList.remove('nav-open');}});}
var p=document.getElementById('promo');
if(p&&Date.now()>Date.UTC(2027,0,11,8))p.remove();
var here=location.pathname.split('/').pop()||'index.html';if(here.indexOf('.')<0)here+='.html';
document.querySelectorAll('#mainnav a').forEach(function(a){if(a.getAttribute('href')===here)a.setAttribute('aria-current','page');});

var T=document.getElementById('tiles'),inp=document.querySelector('.find input');
if(!T)return;
var tiles=[].slice.call(T.querySelectorAll('[data-name]')),ch=[].slice.call(document.querySelectorAll('.gchips button')),none=document.getElementById('none'),cat='all';
function draw(){var q=inp.value.trim().toLowerCase(),n=0,w=q.split(/\s+/);
tiles.forEach(function(t){var ok=(cat==='all'||t.dataset.cat.split(' ').indexOf(cat)>-1)&&w.every(function(x){return t.dataset.name.indexOf(x)>-1});t.hidden=!ok;if(ok)n++;});
T.classList.toggle('flt',cat!=='all'||!!q);none.hidden=n>0;}
function pick(c){cat=c;ch.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===c)});draw();}
ch.forEach(function(b){b.addEventListener('click',function(){pick(b.dataset.f)})});
inp.addEventListener('input',function(){if(cat!=='all')pick('all');else draw();});
inp.form.addEventListener('submit',function(e){e.preventDefault();var f=tiles.filter(function(t){return !t.hidden});if(inp.value.trim()&&f.length===1)location.href=f[0].querySelector('a').href;});
document.getElementById('reset').addEventListener('click',function(){inp.value='';pick('all')});
document.getElementById('dice').addEventListener('click',function(){location.href=tiles[Math.floor(Math.random()*tiles.length)].querySelector('a').href});
var q0=new URLSearchParams(location.search).get('q');if(q0){inp.value=q0;draw();}
})();
