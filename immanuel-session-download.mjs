import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {execFileSync as run} from 'node:child_process';
const root=path.resolve(process.argv[2]||'public');
const read=n=>fs.readFileSync(path.join(root,n),'utf8');
const imp=n=>import(pathToFileURL(path.join(root,n)));
const audio=n=>{
  if(!/^media\/[A-Za-z0-9_.-]+\.mp3$/.test(n||''))throw Error('Non-local audio source '+n);
  const f=path.join(root,n);if(!fs.statSync(f).isFile())throw Error('Missing '+n);return f;
};
const mod=read('edition-rt17-18-previews.mjs'),a=mod.indexOf('const earlyApproved='),b=mod.indexOf('const $=',a);
if(!(a>=0&&b>a))throw Error('Lost public playlist anchors');
const [{edition:chapterEdition},{mainBetas},{betaTimeline:chapterTimeline},{closing,closingTiming,openingDuration}]=await Promise.all(['edition-data.mjs','main-beta.mjs','beta-timeline.mjs','edition-closing.mjs'].map(imp));
const {edition,betaTimeline}=new Function('chapterEdition','mainBetas','chapterTimeline','closing','closingTiming','openingDuration',mod.slice(a,b)+'\nreturn {edition,betaTimeline};')(chapterEdition,mainBetas,chapterTimeline,closing,closingTiming,openingDuration);
const shared=mod.match(/const audioUrl='([^']+)'/)?.[1], cueBlock=mod.match(/const cueTracks=(\{[\s\S]*?\n\});/)?.[1]||'{}';
const cues=new Function('return ('+cueBlock+')')();
const omitted=Array.from({length:32},(_,i)=>String(i+1).padStart(2,'0')).filter(n=>!edition.some(e=>e.n===n)&&!['19','22','25','27','28'].includes(n));
if(edition[0]?.n!=='00'||edition.at(-1)?.n!=='closing'||edition.length!==betaTimeline.length||new Set(edition.map(e=>e.n)).size!==edition.length)throw Error('Unexpected public timeline; inspect release scope');
for(const n of ['09','12']){const item=edition.find(e=>e.n===n);if(!item?.freshBeta||!item.original||item.original.includes('dec11-beta'))throw Error('Missing updated RT'+n);}
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'immanuel-session-'));
const pub='media/session-tracks', dest=path.join(root,pub);
fs.mkdirSync(dest,{recursive:true});
const chapters=[],wavFiles=[];
let expected=0;
const ff=(...x)=>run('ffmpeg',['-nostdin','-hide_banner','-loglevel','error','-xerror','-y',...x],{stdio:'inherit'});
const duration=f=>Number(run('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',f],{encoding:'utf8'}).trim());
const slug=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const pcm=(src,start,len)=>{
  const f=path.join(dir,String(wavFiles.length).padStart(3,'0')+'.wav');
  ff('-ss',String(start),'-i',audio(src),'-t',String(len),'-map','0:a:0','-vn','-ac','2','-ar','44100','-c:a','pcm_s16le',f);
  const d=duration(f);if(!Number.isFinite(d)||Math.abs(d-len)>.25)throw Error('Segment duration wrong '+src+' '+d+' '+len);
  wavFiles.push(path.basename(f));expected+=d;return f;
};
try{
  const hearted={'19':['Shepherds Beneath the Stars','media/immanuel-19-shepherds-beneath-the-stars.mp3'],'22':['Star of the East','media/immanuel-22-star-of-the-east.mp3'],'25':['Flight into Egypt','media/immanuel-25-flight-into-egypt.mp3'],'27':['Out of Egypt','media/immanuel-27-out-of-egypt.mp3'],'28':['Nazareth','media/immanuel-28-nazareth.mp3']};
const heartedDone=new Set();
const addHearted=n=>{if(heartedDone.has(n))return;heartedDone.add(n);const [title,file]=hearted[n];pcm(file,0,duration(audio(file)));const filename='Chapter-'+n+'-'+slug(title)+'.mp3';fs.copyFileSync(audio(file),path.join(dest,filename));chapters.push({filename,href:pub+'/'+filename,label:'Chapter '+n+' · '+title,kind:'music'});};
for(const [i,item] of edition.entries()){
  for(const n of Object.keys(hearted))if(item.n==='closing'||Number(n)<Number(item.n))addHearted(n);
    const row=betaTimeline[i];if(row.n!==item.n||row.sourceEnd<=row.sourceStart)throw Error('Invalid chapter clock '+item.n);
    const cue=cues[item.n]?.bc;
    if(cue)pcm(cue,0,duration(audio(cue)));
    const src=item.freshBeta?item.original:shared,f=pcm(src,row.sourceStart,row.sourceEnd-row.sourceStart);
    const filename=(item.n==='00'?'Intro':item.n==='closing'?'Closing':'Chapter-'+item.n)+'-'+slug(item.title)+'.mp3';
    if(item.freshBeta)fs.copyFileSync(audio(src),path.join(dest,filename));else ff('-i',f,'-c:a','libmp3lame','-b:a','128k',path.join(dest,filename));
    chapters.push({filename,href:pub+'/'+filename,label:(item.n==='00'?'Intro':item.n==='closing'?'Closing':'Chapter '+item.n)+' · '+item.title,kind:item.kind});
  }
  const listing=path.join(dir,'concat.txt');
  fs.writeFileSync(listing,wavFiles.map(f=>"file '"+f+"'").join('\n')+'\n');
  const full='media/IMMANUEL-current-listening-session.mp3';
  ff('-f','concat','-safe','1','-i',listing,'-c:a','libmp3lame','-b:a','128k','-metadata','title=IMMANUEL – Current listening session','-metadata','artist=CHANOKH',path.join(root,full));
  const d=duration(path.join(root,full));
  if(Math.abs(d-expected)>.25)throw Error('Combined MP3 length mismatch');
  const mixes=[['music','Music only','music'],['radio-theatre','Radio theatre only','drama'],['both','Both · all available chapter files',null]];
  for(const [id,,kind] of mixes){
    const files=chapters.filter(x=>!kind||x.kind===kind).map(x=>x.filename);
    if(!files.length)throw Error('Empty selection '+id);
    const archive=path.join(root,'media','IMMANUEL-'+id+'.zip');fs.rmSync(archive,{force:true});run('zip',['-0','-q',archive,...files],{cwd:dest});
    run('unzip',['-tq',path.join(root,'media','IMMANUEL-'+id+'.zip')]);
  }
  const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  const filename='index.html';let h=read(filename);
  const sizes=Math.round(fs.statSync(path.join(root,full)).size/1e6);
  const footer='<p id="session-download-note">Includes the chapters and previews hosted here, in story order, with the BC date cues.'+(omitted.length?' Not included: '+(omitted.includes('03')?'RT‑03 (no render); ':'')+(omitted.some(n=>n!=='03')?'Suno-only or unavailable chapters '+omitted.filter(n=>n!=='03').join(', ')+'.':''):'')+'</p>';
  const heading='<div class="edition-session-download"><a href="'+full+'" download aria-describedby="session-download-note">Download current listening session (MP3 · '+sizes+' MB)</a>'+footer+'<p><a href="#download-menu" data-download-trigger aria-controls="download-menu" aria-haspopup="dialog" data-listening-dialog="download-menu">Advanced downloads</a></p></div>';
  const anchor='<div class="player" id="main-player">';
  if(!h.includes(anchor))throw Error('Opening control anchor not found');
  const topDownloads=/<a href="#download-menu" data-download-trigger aria-label="Download"[^>]*>[\s\S]*?<\/a>/g;
  h=h.replace(/<div class="edition-session-download">[\s\S]*?<\/div>/g,'').replace(/<style>\.edition-session-download\{[\s\S]*?<\/style>/g,'');
  h=h.replace(topDownloads,'').replace(anchor,heading+anchor);
  const start=h.indexOf('<div class="listening-dialog-scroll download-menu">'),end=h.indexOf('</dialog>',start);
  if(start<0||end<0)throw Error('Download dialog anchor not found');
  const advanced='<div class="listening-dialog-scroll download-menu"><p>Download chapter files in a ZIP:</p><p class="download-legend"><span aria-hidden="true">♫</span> Song / music &nbsp;·&nbsp; <span aria-hidden="true">🎭</span> Radio theatre &nbsp;·&nbsp; <span aria-hidden="true">✦</span> Welcome / closing</p><ul>'+mixes.map(([id,label])=>'<li><a href="media/IMMANUEL-'+id+'.zip" download>'+label+' (ZIP)</a></li>').join('')+'</ul><details><summary>Individual chapter files</summary><ol>'+chapters.map(({href,label,kind})=>{const music=kind==='music'||kind==='song',drama=kind==='drama';return '<li><a href="'+esc(href)+'" download aria-label="'+(music?'Song':drama?'Radio theatre':'Welcome or closing')+': '+esc(label)+' (MP3)"><span aria-hidden="true">'+(music?'♫':drama?'🎭':'✦')+'</span> '+esc(label)+' (MP3)</a></li>';}).join('')+'</ol></details></div>\n';
  h=h.slice(0,start)+advanced+h.slice(end);
  // Retain the shared listening-dialog controller, but remove the legacy selector module.
  h=h.replace(/<script type="module" src="download-menu\.mjs[^"]*"><\/script>/,'');
  h=h.replace('</head>','<style>.edition-session-download{margin:.75rem 0 1rem}.edition-session-download>a{display:inline-block;background:#f2cb91;color:#201710!important;padding:.75rem 1rem;font-weight:800;border-radius:.55rem;text-decoration:none;box-sizing:border-box;max-width:100%;white-space:normal;overflow-wrap:anywhere}.edition-session-download>a:focus-visible{outline:3px solid #fff;outline-offset:3px}.edition-session-download p{margin:.4rem 0}</style></head>');
  fs.writeFileSync(path.join(root,filename),h);
  console.log(JSON.stringify({chapters:chapters.length,seconds:d,omitted,sizeMB:sizes}));
}finally{fs.rmSync(dir,{recursive:true,force:true});}

