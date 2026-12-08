'use strict';
const $=id=>document.getElementById(id), a=$('audio'), tracks=$('chapters');
let rows=[],at=0;
function select(i,start=false){
 if(!rows[i])return;
 at=i;const r=rows[i];a.src=r.file;$('track').textContent=r.title;
 for(let k=0;k<tracks.children.length;k++)tracks.children[k].firstElementChild.toggleAttribute('aria-current',k===at);
 $('prev').disabled=i===0;$('next').disabled=i===rows.length-1;
 if(start)a.play().catch(()=>$('state').textContent='Tap Play to start listening.');
}
function move(i){select(i,!a.paused);}
$('prev').onclick=()=>move(at-1);$('next').onclick=()=>move(at+1);
a.addEventListener('ended',()=>select(at+1,true));a.addEventListener('playing',()=>$('state').textContent='');
fetch('./recordings.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error();return r.json();}).then(data=>{
 rows=data.filter(r=>typeof r.title==='string'&&typeof r.file==='string'&&/^\.\/audio\/[a-z0-9_-]+\.mp3$/.test(r.file));
 if(!rows.length)return;
 for(const [i,r] of rows.entries()){const li=document.createElement('li'),button=document.createElement('button');button.type='button';button.textContent=r.title;button.onclick=()=>select(i,true);li.append(button);tracks.append(li);}
 $('player').hidden=false;$('state').textContent='Open listening edition.';select(0);
}).catch(()=>{});
