(function(){var q=new URLSearchParams(location.search).get('q')||'',inp=document.getElementById('q'),sum=document.getElementById('sum'),out=document.getElementById('hits');inp.value=q;if(!q.trim()){sum.textContent='Type words above to search all 118 documents.';return}
fetch('data/search.json').then(function(r){return r.json()}).then(function(all){
var terms=q.toLowerCase().split(/\s+/).filter(Boolean),res=[];
all.forEach(function(d){var low=(d.t+' '+d.x).toLowerCase(),ok=terms.every(function(t){return low.indexOf(t)>-1});if(!ok)return;var n=0;terms.forEach(function(t){var i=-1;while((i=low.indexOf(t,i+1))>-1)n++});res.push({d:d,n:n})});
res.sort(function(a,b){return b.n-a.n});sum.textContent=res.length+' of 118 documents contain '+(terms.length>1?'all of those words':'that word')+'.';
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
res.forEach(function(r){var d=r.d,low=d.x.toLowerCase(),i=low.indexOf(terms[0]),s=Math.max(0,i-90),snip=i<0?'':esc(d.x.slice(s,i+170).replace(/\s+/g,' '));
terms.forEach(function(t){snip=snip.replace(new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'),function(m){return'<mark>'+m+'</mark>'})});
var li=document.createElement('li');li.className='hit';li.innerHTML=(d.h?'<img class="th" src="'+d.h+'" alt="" width="60" loading="lazy">':'')+'<div><a href="d/'+d.n+'.html">'+esc(d.t)+'</a><div class="meta">'+esc(d.o)+' · '+r.n+' matches</div>'+(snip?'<p>…'+snip+'…</p>':'')+'</div>';out.appendChild(li)})})
.catch(function(){sum.textContent='Search could not load. Browse all documents from the Documents page.'})})();
