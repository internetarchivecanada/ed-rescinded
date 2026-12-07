(function(){var v=document.querySelector('.pv');if(!v)return;
var n=v.dataset.n,total=+v.dataset.pages,title=v.dataset.title,img=v.querySelector('.pvimg'),c=v.querySelector('.pvcount'),pb=v.querySelector('.pvprev'),nb=v.querySelector('.pvnext'),cur=1;
function show(i){if(i<1||i>total)return;cur=i;img.src='../pv/'+n+'/'+i+'.jpg';img.alt='Page '+i+' of '+total+': '+title;c.textContent='Page '+i+' of '+total;pb.disabled=i===1;nb.disabled=i===total;
if(i<total){var p=new Image();p.src='../pv/'+n+'/'+(i+1)+'.jpg'}try{history.replaceState(null,'',(i>1?'#page-'+i:location.pathname))}catch(e){}}
pb.onclick=function(){show(cur-1)};nb.onclick=function(){show(cur+1)};
v.tabIndex=0;v.addEventListener('keydown',function(e){if(e.key==='ArrowRight')show(cur+1);else if(e.key==='ArrowLeft')show(cur-1)});
var m=/^#page-(\d+)$/.exec(location.hash);show(m?Math.min(total,+m[1]):1);})();
