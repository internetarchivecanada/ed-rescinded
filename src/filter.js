(function(){var o=document.getElementById('fo'),t=document.getElementById('ft'),f=document.getElementById('ff'),c=document.getElementById('count'),items=[].slice.call(document.querySelectorAll('#docs .doc'));
function run(){var q=f.value.toLowerCase().trim(),n=0;items.forEach(function(li){var ok=(!o.value||li.dataset.office===o.value)&&(!t.value||li.dataset.table===t.value)&&(!q||li.textContent.toLowerCase().indexOf(q)>-1);li.hidden=!ok;if(ok)n++});c.textContent=n+' of '+items.length+' documents';
try{var p=new URLSearchParams();if(o.value)p.set('office',o.value);if(t.value)p.set('group',t.value);if(q)p.set('title',q);history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''))}catch(e){}}
var p=new URLSearchParams(location.search);o.value=p.get('office')||'';t.value=p.get('group')||'';f.value=p.get('title')||'';
[o,t].forEach(function(e){e.addEventListener('change',run)});f.addEventListener('input',run);run()})();
