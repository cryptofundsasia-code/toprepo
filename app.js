'use strict';
const $=id=>document.getElementById(id);
const paths={
 save:'M5 4Q5 3 7 3H17Q19 3 19 5V21L12 16 5 21Z',
 search:'M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21',
 star:'M12 2L15 9 22 10 17 15 18 22 12 18 6 22 7 15 2 10 9 9Z',
 git:'M9 21V18Q9 16 10 16C3 15 2 8 5 6L5 2 9 4Q12 3 15 4L19 2 19 6C22 8 21 15 14 16Q15 16 15 18V21M9 19Q5 20 3 16'
};
const icon=k=>'<svg width="18" height="18" viewBox="0 0 24 24" stroke="'+(k==='star'?'#da9207':'currentColor')+'" fill="'+(k==='star'?'#ffc940':'none')+'" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"><path d="'+paths[k]+'"/></svg>';
document.querySelectorAll('[data-i]').forEach(i=>i.innerHTML=icon(i.dataset.i));
let art='<defs><pattern id="dots" width="15" height="15" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#d9d4f0"/></pattern></defs><rect x="25" y="25" width="330" height="140" fill="url(#dots)"/><path d="M24 137Q163 144 274 27" fill="none" stroke="#8b75f4" stroke-width="2" stroke-dasharray="5 6"/>';
[19,38,30,63,91,121].forEach((h,i)=>{
 const x=55+i*43,y=159-i*4;
 art+='<g transform="translate('+x+' '+(y-h)+')" opacity="'+(.39+i*.12)+'"><path fill="#7652ee" d="M0 0l20 9v'+h+'l-20-9Z"/><path fill="#4827bf" d="M20 9l20-9v'+h+'l-20 9Z"/><path fill="#a996ff" d="M0 0l20-9 20 9-20 9Z"/></g>';
});
$('art').innerHTML=art+'<g transform="translate(288 33) rotate(12) scale(2.8)"><path d="'+paths.star+'" fill="#ef9415" stroke="#ef9415" stroke-width="2" stroke-linejoin="round" transform="translate(0 1.8)"/><path d="'+paths.star+'" fill="#ffd04c" stroke="#ffda64" stroke-width="1.6" stroke-linejoin="round"/></g><path fill="#8968ee" d="M91 47q0 12 12 12-12 0-12 12 0-12-12-12 12 0 12-12M350 18q0 8 8 8-8 0-8 8 0-8-8-8 8 0 8-8M188 23q0 8 8 8-8 0-8 8 0-8-8-8 8 0 8-8"/>';
const fmt=n=>n.toLocaleString('vi-VN');
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d');
const colors={Python:'#3679b4',TypeScript:'#3178c6',JavaScript:'#eed539',Go:'#00acc6',Rust:'#d78b64','C++':'#ee5689',Java:'#bd7324'};
const options=['Tất cả','AI','Agent','MCP','LLM','RAG','Video','Giọng nói','Map','GIS','GeoAI','Spatial Data','Remote sensing','EarthAI','Digital Twin','SLAM','Drone','Robots','Khác'];
let data=window.TOPREPO||{updated:"1970-01-01",rows:[]},cat=options[0],only=false,limit=25,book=new Set();
try{book=new Set(JSON.parse(localStorage.toprepoSaved||'[]'))}catch{}
function show(dataset,source){
 data=dataset;
 const d=data.updated.slice(0,10).split('-').reverse().join('/');
 $('date').textContent=source+' · '+d;
 $('note').textContent=source+' · '+d+' · Giờ Việt Nam';
 for(const [id,title] of [['lang','Ngôn ngữ'],['country','Quốc gia']]){
   const el=$(id),value=el.value;
   el.replaceChildren(new Option(title,''));
   [...new Set(data.rows.map(r=>r[id]))].sort((a,b)=>a.localeCompare(b,'vi')).forEach(v=>el.add(new Option(v,v)));
   el.value=value;if(el.selectedIndex<0)el.selectedIndex=0;
 }
 render();
}
function render(){
 const day=data.updated.slice(0,10),period=+$('period').value;
 const prev=new Date(Date.parse(day)-86400000*(period||1)).toISOString().slice(0,10);
 const q=fold($('query').value.trim());
 let total=0;
 const matches=data.rows.map(r=>{
   const stars=r.history[day],compare=r.history[prev];
   total+=stars;
   return {...r,stars,gain:compare!=null?stars-compare:period<=1?r.trend:null,external:compare==null&&r.trend!=null};
 }).filter(r=>(!only||book.has(r.name))&&
   (!$('lang').value||r.lang===$('lang').value)&&(!$('country').value||r.country===$('country').value)&&
   fold([r.name,r.desc,r.topics,r.cats].join(' ')).includes(q));
 const rows=matches.filter(r=>cat===options[0]||r.cats.includes(cat))
 .sort((a,b)=>(period&&((b.gain??-Infinity)-(a.gain??-Infinity)))||b.stars-a.stars);
 const counts=new Map([[options[0],matches.length]]);
 for(const row of matches)for(const c of row.cats)counts.set(c,(counts.get(c)||0)+1);
 $('cats').innerHTML=options.map(c=>`<button class="${cat===c?'active':''}" aria-pressed="${cat===c}" data-count="${fmt(counts.get(c)||0)}">${c}</button>`).join('');
 $('stats').innerHTML='<strong>'+fmt(data.rows.length)+'</strong> repo <em></em>'+icon('star')+' <strong>'+fmt(total)+'</strong> tổng sao';
 $('all').classList.toggle('active',!only);$('saved').classList.toggle('active',only);
 $('count').textContent=book.size||'';
 $('results').textContent=fmt(rows.length)+' repo'+(only?' đã lưu':'');
 $('reset').hidden=!(q||$('lang').value||$('country').value||cat!==options[0]||period!==1);
 $('delta').textContent=period>1?period+' ngày':'Trong ngày';
 $('list').innerHTML=rows.slice(0,limit).map((r,i)=>{
 const [owner,name]=r.name.split('/'),g=r.gain;
 return `<article class="row">
 <span class="rank ${i<3?'top':''}">${i+1}</span>
 <div class="repo"><a class="title" href="https://github.com/${encodeURIComponent(owner)}/${encodeURIComponent(name)}" target="_blank" rel="noopener"><img alt="" loading="lazy" src="https://github.com/${encodeURIComponent(owner)}.png?size=64"><div><span>${esc(owner)} / </span>${esc(name)}</div></a>
 <p>${esc(r.desc)}</p><div class="meta">${r.cats.map(c=>'<button class="tag">'+esc(c)+'</button>').join('')} ${r.country==='Chưa rõ'?'':' · '+esc(r.country)}</div></div>
 <span class="lang"><b style="background:${colors[r.lang]||'#9483dd'}"></b>${esc(r.lang)}</span>
 <div class="num">${icon('star')}${fmt(r.stars)}</div>
 <div class="num">${g==null?'—':'<span class="gain '+(g<0?'down':'')+'" title="'+(r.external?'GitHub Trending':'Thay đổi ròng')+'">'+(g>0?'+':'')+fmt(g)+(r.external?'*':'')+'</span>'}</div>
 <button class="bookmark ${book.has(r.name)?'active':''}" data-name="${esc(r.name)}" aria-label="${book.has(r.name)?'Bỏ lưu':'Lưu'} ${esc(r.name)}">${icon('save')}</button></article>`;
 }).join('')||'<p class="empty">'+(only&&!book.size?'Nhấn biểu tượng đánh dấu để lưu repo trên thiết bị này.':'Không có repo phù hợp với bộ lọc.')+'</p>';
 $('more').hidden=limit>=rows.length;
}
$('list').addEventListener('error',e=>{
 if(e.target.tagName==='IMG'){
 const fallback=document.createElement('div');fallback.className='avatar';
 fallback.textContent=e.target.nextSibling.textContent[0].toUpperCase();e.target.replaceWith(fallback);
 }
},true);
function refresh(){limit=25;render()}
$('more').onclick=()=>{limit+=25;render()};
$('all').onclick=()=>{only=false;refresh()};
$('saved').onclick=()=>{only=true;refresh()};
$('reset').onclick=()=>{cat=options[0];for(const id of ['query','lang','country'])$(id).value='';$('period').value='1';refresh()};
for(const id of ['query','lang','country','period'])$(id).oninput=refresh;
document.addEventListener('keydown',e=>{if(e.key==='/'&&e.target!==$('query')){e.preventDefault();$('query').focus()}});
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.closest('#cats')||b.matches('.tag')){cat=b.textContent;refresh()}
 if(b.dataset.name){
 const n=b.dataset.name;book.has(n)?book.delete(n):book.add(n);
 try{localStorage.toprepoSaved=JSON.stringify([...book])}catch{}
 render();
 }
});
async function loadLatest(){
 let current=window.TOPREPO;
 if(current)show(current,'Cập nhật '+current.updated.slice(11,16));
 try{
 const response=await fetch('https://raw.githubusercontent.com/cryptofundsasia-code/toprepo/main/data.js',{cache:'no-cache'});
 if(!response.ok)throw Error();
 const fresh=JSON.parse((await response.text()).replace(/^window\.TOPREPO=/,''));
 if(!current||fresh.updated>current.updated)show(fresh,'Cập nhật '+fresh.updated.slice(11,16));
 }catch{
 if(!current)$('date').textContent='Không tải được dữ liệu. Hãy kiểm tra kết nối và tải lại trang.';
 }
}
loadLatest();
