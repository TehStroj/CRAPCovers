'use strict';
const $ = id => document.getElementById(id);
let token = location.hash.slice(1) || sessionStorage.getItem('crapcovers-token') || '';
if (token) sessionStorage.setItem('crapcovers-token', token);
history.replaceState(null, '', location.pathname);
document.body.classList.add('service-running');
const state = {selected: new Set(), page: [], total: 0, offset: 0, limit: 100, focused: null, inspected: new Map(), image: null, imageFile: null, rotation: 0, activeJob: null, plan: null, inspectSequence: 0, listSequence: 0, imageURLs: [], imageURL: null, imageSequence: 0, uploadSequence: 0, uploadKey: null, uploadPromise: null, pendingUploads: 0, pickerBusy: false, sourceBusy: false, backupBusy: false, restarting: false, history: [], historySequence: 0, pendingBackupDeletion: [], collectionSource: {}, tree: null, treeLoading: false, treeSequence: 0, artwork: new Map(), badgeSequence: 0, preferences: {automatic_backups:true,prompt_cleanup:true}, sessionBackups: new Set(), switchResolver: null, treeRestore: false};
try{state.sessionBackups=new Set(JSON.parse(sessionStorage.getItem('crapcovers-session-backups')||'[]'));}catch(_){}
function rememberSessionBackups(){sessionStorage.setItem('crapcovers-session-backups',JSON.stringify([...state.sessionBackups]));}
const bytes = n => n < 1024 ? `${n} B` : n < 1048576 ? `${(n/1024).toFixed(1)} KiB` : `${(n/1048576).toFixed(1)} MiB`;
const duration = n => n == null ? '' : `${Math.floor(n/60)}:${String(Math.floor(n%60)).padStart(2,'0')}`;
function el(tag, cls, text) {const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;}
function dismissible(node,text){
 node.replaceChildren();
 node.classList.toggle('hidden',!text);
 if(!text)return;
 const close=el('button','icon-button','×');
 close.type='button';
 close.setAttribute('aria-label','Dismiss message');
 close.onclick=()=>node.classList.add('hidden');
 node.append(el('span',null,text),close);
}
function toast(text,error=false){
 const node=$('toast');
 node.classList.toggle('error',error);
 dismissible(node,text);
 clearTimeout(toast.timer);
 toast.timer=setTimeout(()=>node.classList.add('hidden'),error?9000:4500);
}
function hidePickerStatus(){$('picker-status').classList.add('hidden');$('picker-status-text').textContent='';}
async function api(path, body, raw=false) {
 const response=await fetch('/api/'+path,{method:body!==undefined?'POST':'GET',headers:{'X-CrapCovers-Token':token,...(body!==undefined?{'Content-Type':raw?'application/octet-stream':'application/json'}:{})},body:body===undefined?undefined:raw?body:JSON.stringify(body),cache:'no-store'});
 if(!response.ok){let message='Request failed';try{message=(await response.json()).error;}catch(_){}throw new Error(message);}
 return response.json();
}
async function imageData(fileId, art, download=false) {
 const response=await fetch(`/api/artwork?id=${encodeURIComponent(fileId)}&art=${encodeURIComponent(art.key)}${download?'&download=1':''}`,{headers:{'X-CrapCovers-Token':token}});
 if(!response.ok){const data=await response.json();throw new Error(data.error);}
 return response.blob();
}
async function imageBlob(fileId,art,download=false){return URL.createObjectURL(await imageData(fileId,art,download));}
function view(name) {
 for(const key of ['collection','history','guide']) $(key+'-view').classList.toggle('hidden', key!==name);
 document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active', n.dataset.view===name));
 document.querySelectorAll('.workspace-nav .nav').forEach(n=>{if(n.dataset.view===name)n.setAttribute('aria-current','page');else n.removeAttribute('aria-current');});
 if(name==='history') loadHistory().catch(e=>toast(e.message,true));
 if(name==='collection')scheduleArtworkBadges();
}
document.querySelectorAll('[data-view]').forEach(n=>n.addEventListener('click',()=>view(n.dataset.view)));
document.querySelector('.brand').addEventListener('click',e=>{e.preventDefault();view('collection');});
function selectionChanged(){
 $('selected-count').textContent=`${state.selected.size.toLocaleString()} selected`;
 $('clear-selection').classList.toggle('hidden',!state.selected.size);
 $('select-page').checked=state.page.length>0&&state.page.every(f=>state.selected.has(f.id));
 $('select-page').indeterminate=state.page.some(f=>state.selected.has(f.id))&&!$('select-page').checked;
 $('preview').disabled=!state.selected.size||!!state.activeJob;
 $('inspect-selected').disabled=!state.selected.size||!!state.activeJob;
 $('batch-hint').textContent=state.selected.size?`${state.selected.size.toLocaleString()} file${state.selected.size===1?'':'s'} in this batch. Review before applying.`:'Select files to build your batch.';
 document.querySelectorAll('.file-row').forEach(row=>{const yes=state.selected.has(row.dataset.id);row.classList.toggle('selected',yes);row.querySelector('input').checked=yes;});
 updateControls();
}
function updateControls(){
 const collectionBusy=!!state.activeJob||state.pickerBusy||state.sourceBusy||state.restarting||state.backupBusy;
 for(const id of ['open-folder','choose-files','load-path','refresh','refresh-folders','include-all-folders','clear-folders','collapse-folders','recursive','auto-inspect'])$(id).disabled=collectionBusy;
 $('restart-workspace').disabled=collectionBusy||state.backupBusy||state.pendingUploads>0;
 $('rotate-image').disabled=!state.imageFile||!!state.activeJob||state.restarting;
 $('cleanup-backups').disabled=!state.history.length||!!state.activeJob||state.backupBusy||state.restarting;
 $('open-backups').disabled=!!state.activeJob||state.backupBusy||state.restarting;
 $('refresh-history').disabled=state.backupBusy;
 for(const id of ['automatic-backups','prompt-cleanup','choose-backup-folder','save-backup-folder','backup-folder-path'])$(id).disabled=collectionBusy||state.backupBusy;
 if(state.tree)updateFolderChecks();
 document.querySelectorAll('[data-backup-action]').forEach(button=>{button.disabled=!!state.activeJob||state.backupBusy||state.restarting||button.dataset.restored==='true';});
}
async function listing(){
 const seq=++state.listSequence;
 const q=new URLSearchParams({search:$('search').value,format:$('format-filter').value,offset:state.offset,limit:state.limit});
 const data=await api('library?'+q);if(seq!==state.listSequence)return;
 state.page=data.items;state.total=data.total;state.badgeSequence++;
 state.collectionSource=data.source||{};
 if(!$('folder-path').value&&state.collectionSource.folder)$('folder-path').value=state.collectionSource.folder;
 $('nav-count').textContent=data.library_total.toLocaleString();$('library-count').textContent=data.library_total.toLocaleString();
 const oldFormat=$('format-filter').value;
 $('format-filter').replaceChildren(new Option('All formats',''),...data.formats.map(f=>new Option(f,f)));$('format-filter').value=oldFormat;
 if(data.root){$('source-label').textContent=data.root;$('source-label').title=data.root;$('source-detail').textContent=`${data.library_total.toLocaleString()} MUSIC FILES · LOCAL WORKSPACE`;}
 if(!state.treeRestore&&state.collectionSource.folder){state.treeRestore=true;const saved=sessionStorage.getItem('crapcovers-tree-root');const root=state.collectionSource.tree_root||((saved&&(state.collectionSource.folder===saved||state.collectionSource.folder.startsWith(saved.replace(/[\\/]$/,'')+(saved.includes('\\')?'\\':'/'))))?saved:state.collectionSource.folder);openFolderTree(root).catch(e=>showFolderError(e.message));}
 $('empty-library').classList.toggle('hidden',data.items.length>0);
 if(!data.items.length&&data.library_total){$('empty-library').querySelector('h3').textContent='No matching files.';$('empty-library').querySelector('p').textContent='Try another filename, folder name, or format.';}else if(!data.items.length){$('empty-library').querySelector('h3').textContent='No files loaded.';$('empty-library').querySelector('p').textContent='Open a folder or choose music files.';}
 dismissible($('scan-warning'),data.warnings.join('\n'));
 $('file-list').replaceChildren();
 data.items.forEach((f,index)=>{
  const row=el('tr','file-row');row.dataset.id=f.id;row.classList.toggle('focused',state.focused===f.id);
  const checkCell=el('td','check-cell');const check=el('input');check.type='checkbox';check.checked=state.selected.has(f.id);check.setAttribute('aria-label','Select '+f.name);checkCell.append(check);
  check.addEventListener('click',e=>{e.stopPropagation();if(e.shiftKey&&state.lastIndex!=null){const [a,b]=[state.lastIndex,index].sort((a,b)=>a-b);for(let i=a;i<=b;i++){if(check.checked)state.selected.add(state.page[i].id);else state.selected.delete(state.page[i].id);}}else{if(check.checked)state.selected.add(f.id);else state.selected.delete(f.id);}state.lastIndex=index;state.plan=null;selectionChanged();});
  const nameCell=el('td');const name=el('button','file-name',f.name);name.title=f.path;const line=el('div','file-name-line');const badge=artworkBadge(state.artwork.get(f.id));badge.dataset.fileId=f.id;badge.classList.add('file-artwork');line.append(badge,name);nameCell.append(line,el('span','file-folder',f.folder));
  const formatCell=el('td');formatCell.append(el('span','format-pill',f.format));row.append(checkCell,nameCell,formatCell,el('td','file-size',bytes(f.bytes)));
  row.addEventListener('click',()=>inspect(f.id));$('file-list').append(row);
 });
 $('page-info').textContent=data.total?`${(state.offset+1).toLocaleString()}–${Math.min(state.offset+state.limit,data.total).toLocaleString()} of ${data.total.toLocaleString()} files`:'No files loaded';
 $('prev-page').disabled=state.offset===0;$('next-page').disabled=state.offset+state.limit>=data.total;selectionChanged();scheduleArtworkBadges();autoInspectFirst();
}
async function loadSource(payload, endpoint='load'){
 if(state.activeJob)throw new Error('Wait for the current batch to finish.');
 if(state.sourceBusy)throw new Error('A workspace is already loading.');
 state.sourceBusy=true;state.badgeSequence++;updateControls();document.body.classList.add('busy');
 const changed=endpoint!=='reload'&&(payload.folder!==state.collectionSource.folder||!!payload.folder_selection||!!payload.paths);
 try{if(changed&&!await confirmSourceChange())return false;const data=await api(endpoint,payload);if(changed){state.sessionBackups.clear();rememberSessionBackups();}state.selected.clear();state.focused=null;state.offset=0;state.plan=null;state.inspected.clear();if(endpoint==='reload')invalidateArtworkBadges();++state.inspectSequence;state.imageURLs.forEach(URL.revokeObjectURL);state.imageURLs=[];$('inspector-content').replaceChildren(el('div','empty-message','Choose a file in Workspace to inspect its artwork.'));$('inspector-subtitle').textContent='Shows all existing artwork, across every supported tag';$('search').value='';$('format-filter').value='';if(data.source&&data.source.folder)$('folder-path').value=data.source.tree_root||data.source.folder;await listing();toast(`${data.count.toLocaleString()} music files loaded.`);return true;}finally{state.sourceBusy=false;updateControls();document.body.classList.remove('busy');}
}
async function pick(mode){
 if(state.activeJob||state.pickerBusy||state.sourceBusy)return;
 const button=$(mode==='folder'?'open-folder':'choose-files');const label=Array.from(button.childNodes).map(node=>node.cloneNode(true));state.pickerBusy=true;updateControls();button.textContent=mode==='folder'?'Waiting for folder…':'Waiting for files…';button.setAttribute('aria-busy','true');
 $('picker-status-text').textContent=`Choose ${mode==='folder'?'a folder':'music files'} in the separate dialog. If it is behind the browser, check the taskbar or press Alt+Tab. Cancel the dialog to return here; you can also enter its path in the folder panel.`;$('picker-status').classList.remove('hidden');
 try{const result=await api('pick',{mode});if(result.folder){$('folder-path').value=result.folder;await browseRoot(result.folder);}else if(result.paths&&result.paths.length){$('picker-status-text').textContent='Reading the selected music files…';await loadSource(result);}}catch(e){toast(e.message,true);$('folder-path').focus();}finally{state.pickerBusy=false;button.replaceChildren(...label);button.removeAttribute('aria-busy');hidePickerStatus();updateControls();}
}
$('open-folder').onclick=()=>pick('folder');$('choose-files').onclick=()=>pick('files');
$('picker-status-close').onclick=hidePickerStatus;
$('path-form').onsubmit=e=>{e.preventDefault();if(state.pickerBusy||state.sourceBusy)return;const folder=$('folder-path').value.trim();if(folder)browseRoot(folder).catch(e=>toast(e.message,true));};
$('refresh').onclick=()=>{if(state.page.length||$('source-label').title)loadSource({},'reload').catch(e=>toast(e.message,true));else listing().catch(e=>toast(e.message,true));};
let searchTimer;$('search').oninput=()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{state.offset=0;listing().catch(e=>toast(e.message,true));},180);};
$('format-filter').onchange=()=>{state.offset=0;listing().catch(e=>toast(e.message,true));};
$('prev-page').onclick=()=>{state.offset=Math.max(0,state.offset-state.limit);listing().catch(e=>toast(e.message,true));};$('next-page').onclick=()=>{state.offset+=state.limit;listing().catch(e=>toast(e.message,true));};
$('select-page').onchange=e=>{for(const f of state.page){if(e.target.checked)state.selected.add(f.id);else state.selected.delete(f.id);}state.plan=null;selectionChanged();};
$('clear-selection').onclick=()=>{state.selected.clear();state.plan=null;selectionChanged();};
$('select-filtered').onclick=async()=>{try{let offset=0,total=1;while(offset<total){const data=await api('library?'+new URLSearchParams({search:$('search').value,format:$('format-filter').value,limit:10000,offset}));data.items.forEach(f=>state.selected.add(f.id));total=data.total;offset+=10000;}state.plan=null;selectionChanged();}catch(e){toast(e.message,true);}};
try{$('nearby-mode').value=localStorage.getItem('crapcovers-nearby-mode')==='all'?'all':'default';}catch(_){}
$('nearby-mode').onchange=()=>{try{localStorage.setItem('crapcovers-nearby-mode',$('nearby-mode').value);}catch(_){}if(state.focused)inspect(state.focused);};
async function inspect(id,nearbyOffset=0){
 state.focused=id;const seq=++state.inspectSequence;document.querySelectorAll('.file-row').forEach(r=>r.classList.toggle('focused',r.dataset.id===id));
 $('inspector-content').replaceChildren(el('div','loading','Reading artwork stores…'));
 try{const data=await api('inspect?'+new URLSearchParams({id,nearby:$('nearby-mode').value,nearby_offset:nearbyOffset}));if(seq!==state.inspectSequence)return;state.inspected.set(id,data);renderInspector(data,seq);}catch(e){if(seq!==state.inspectSequence)return;$('inspector-content').replaceChildren(el('div','notice error',e.message));}
}
function renderInspector(data,seq){
 const nearbyCovers=data.nearby_cover_count==null?data.nearby_art_count:data.nearby_cover_count;
 const status={state:data.art_count||nearbyCovers?'present':'absent',source:data.art_count?'embedded':nearbyCovers?'nearby':'',embedded:!!data.art_count,nearby:!!nearbyCovers,reclaimable_bytes:data.reclaimable_bytes||0};cacheArtworkStatus(data.id,status);paintFileBadge(data.id,status);
 state.imageURLs.forEach(URL.revokeObjectURL);state.imageURLs=[];
 const embeddedStores=data.stores.filter(store=>store.family!=='external').length;
 const inspectionCounts=`${data.art_count} embedded image${data.art_count===1?'':'s'} across ${embeddedStores} store${embeddedStores===1?'':'s'}${data.nearby_art_count?' · '+data.nearby_art_count+' nearby image'+(data.nearby_art_count===1?'':'s'):''}`;
 const container=$('inspector-content');container.replaceChildren();
 const overview=el('div','file-overview');overview.append(el('h3',null,data.name),el('p',null,data.path));const badges=el('div','overview-badges');[data.format,bytes(data.bytes),duration(data.duration)].filter(Boolean).forEach(t=>badges.append(el('span',null,t)));if(data.reclaimable_bytes){const space=el('span','space-badge',bytes(data.reclaimable_bytes)+' unused space');space.title='Recognized tag padding. Enable Reclaim unused tag space, or choose Reclaim unused space only.';badges.append(space);}const counts=el('p','inspector-counts',inspectionCounts);counts.id='inspector-counts';overview.append(counts,badges);const diagnostics=el('button','text-button diagnostics-button','Export tag layout ↓');diagnostics.title='Save a diagnostic JSON with tag types and sizes, without audio, images, song text, or paths.';diagnostics.onclick=async()=>{try{const response=await fetch('/api/diagnostics?id='+encodeURIComponent(data.id),{headers:{'X-CrapCovers-Token':token},cache:'no-store'});if(!response.ok){let message='Could not export tag layout';try{message=(await response.json()).error;}catch(_){}throw new Error(message);}const url=URL.createObjectURL(await response.blob());const a=el('a');a.href=url;a.download='crap-covers-tag-layout.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(e){toast(e.message,true);}};overview.append(diagnostics);container.append(overview);
 if(!data.stores.length)container.append(el('p','note-item','No artwork-capable tag found. Adding artwork will create the default tag for this format.'));
 for(const store of data.stores){
  const card=el('section','store-card');const head=el('div','store-header');head.append(el('strong',null,store.label),el('span',null,store.writable?`${store.artwork.length} image${store.artwork.length===1?'':'s'}`:'INSPECT ONLY'));card.append(head);
  if(!store.writable)card.append(el('p','warning-text',store.reason));
  if(!store.artwork.length)card.append(el('div','store-empty',store.family==='external'?'No readable images on this page.':store.artwork_capable===false?'This tag contains text metadata; it has no standard embedded artwork.':'No embedded artwork in this store.'));
  if(store.linked_artwork&&store.linked_artwork.length){const links=el('div','linked-artwork');links.append(el('p','note-item','Image filenames referenced by this tag (not embedded artwork). These links are shown as text only and are never opened automatically.'));for(const link of store.linked_artwork){const entry=el('p','linked-artwork-entry');entry.append(el('strong',null,link.filename));if(link.description)entry.append(el('span',null,link.description));if(link.timestamp)entry.append(el('span',null,'Timestamp: '+link.timestamp));links.append(entry);}card.append(links);}
  for(const art of store.artwork){
   const artCard=el('article','art-card');const imageButton=el('button','art-preview');imageButton.setAttribute('aria-label','Enlarge '+art.type_name);const img=el('img');img.alt=art.description||art.type_name;imageButton.append(img);artCard.append(imageButton);
   if(!art.error){imageBlob(data.id,art).then(url=>{if(seq!==state.inspectSequence){URL.revokeObjectURL(url);return;}state.imageURLs.push(url);img.src=url;imageButton.onclick=()=>{$('large-image').src=url;$('large-caption').textContent=`${art.type_name} · ${art.width} × ${art.height} px · ${art.format} · ${bytes(art.bytes)}`;$('image-dialog').showModal();};}).catch(e=>artCard.prepend(el('p','warning-text',e.message)));}else{imageButton.remove();artCard.append(el('p','warning-text',art.error));}
   const type=el('div','art-type');type.append(el('strong',null,art.type_name),el('span',null,art.format));const facts=el('div','art-facts');[art.width?`${art.width} × ${art.height} px`:'Unknown dimensions',bytes(art.bytes),art.mode].filter(Boolean).forEach(t=>facts.append(el('span',null,t)));artCard.append(type,facts);
   if(art.description)artCard.append(el('p','art-desc',art.description));
   for(const warning of [art.mime_warning,art.compatibility_warning].filter(Boolean))artCard.append(el('p','warning-text',warning));
   const actions=el('div','art-actions');const download=el('button','text-button','Export original ↓');download.onclick=async()=>{try{const url=await imageBlob(data.id,art,true);const a=el('a');a.href=url;a.download='cover.'+({JPEG:'jpg',PNG:'png',GIF:'gif',WEBP:'webp',BMP:'bmp',TIFF:'tiff',ICO:'ico'}[art.format]||'bin');a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(e){toast(e.message,true);}};
   const use=el('button','text-button','Use for batch →');use.disabled=!['JPEG','PNG'].includes(art.format);if(use.disabled)use.title='Batch artwork must be JPEG or PNG. Export and convert this image first.';use.onclick=async()=>{try{const blob=await imageData(data.id,art,true);await chooseImage(blob);toast('Artwork selected for the batch.');}catch(e){toast(e.message,true);}};actions.append(download,use);artCard.append(actions);card.append(artCard);
  }
  if(store.family==='external'&&$('nearby-mode').value==='all'){const pages=el('div','art-actions');const previous=el('button','text-button','← Previous images');previous.disabled=!store.offset;previous.onclick=()=>inspect(data.id,Math.max(0,store.offset-store.page_size));const next=el('button','text-button','Next images →');next.disabled=!store.has_more;next.onclick=()=>inspect(data.id,store.offset+store.page_size);pages.append(previous,el('span',null,`Page ${Math.floor(store.offset/store.page_size)+1}`),next);card.append(pages);}
  container.append(card);
 }
 data.notes.forEach(n=>container.append(el('p','note-item',n)));
}
$('close-image').onclick=()=>$('image-dialog').close();
async function chooseImage(file){
 if(file.size>20*1024*1024)throw new Error('Image is larger than 20 MiB.');
 const sequence=++state.imageSequence;state.image=null;state.imageFile=file;state.rotation=0;state.plan=null;$('rotation-value').textContent='0° clockwise';clearImagePreview();updateControls();
 try{await uploadImage();}catch(e){if(sequence!==state.imageSequence)return;throw e;}
}
function clearImagePreview(){
 if(state.imageURL)URL.revokeObjectURL(state.imageURL);state.imageURL=null;$('new-image').removeAttribute('src');$('new-image').classList.add('hidden');$('upload-empty').classList.remove('hidden');$('image-warning').classList.add('hidden');
}
function imageSettings(){return new URLSearchParams({output:$('image-output').value,max_edge:$('max-edge').value||0,quality:$('jpeg-quality').value,rotation:state.rotation});}
function uploadImage(){
 if(!state.imageFile)return Promise.resolve();
 const q=imageSettings();const key=state.imageSequence+':'+q;
 if(key===state.uploadKey){if(state.uploadPromise)return state.uploadPromise;if(state.image)return Promise.resolve(state.image);}
 const sequence=++state.uploadSequence;const file=state.imageFile;state.pendingUploads++;state.uploadKey=key;state.image=null;state.plan=null;$('image-summary').textContent='Preparing image and preview…';$('image-warning').classList.add('hidden');$('dropzone').setAttribute('aria-busy','true');
 const promise=(async()=>{
  const data=await api('upload?'+q,file,true);if(sequence!==state.uploadSequence||file!==state.imageFile)return;
  const response=await fetch('/api/uploaded?id='+encodeURIComponent(data.id),{headers:{'X-CrapCovers-Token':token},cache:'no-store'});
  if(!response.ok){let message='Could not load prepared image preview';try{message=(await response.json()).error;}catch(_){}throw new Error(message);}
  const blob=await response.blob();if(sequence!==state.uploadSequence||file!==state.imageFile)return;
  clearImagePreview();state.imageURL=URL.createObjectURL(blob);$('new-image').src=state.imageURL;$('new-image').classList.remove('hidden');$('upload-empty').classList.add('hidden');state.image=data;
  $('image-summary').textContent=`${data.info.width} × ${data.info.height} px · ${data.info.format} · ${bytes(data.info.bytes)} (output)`;
  if(data.info.compatibility_warning){$('image-warning').textContent=data.info.compatibility_warning;$('image-warning').classList.remove('hidden');}
  return data;
 })().catch(e=>{if(sequence!==state.uploadSequence||file!==state.imageFile)return;state.image=null;state.uploadKey=null;clearImagePreview();$('image-summary').textContent='Image could not be prepared. Choose another image or change its encoding.';throw e;}).finally(()=>{state.pendingUploads--;if(sequence===state.uploadSequence){state.uploadPromise=null;$('dropzone').removeAttribute('aria-busy');}updateControls();});
 state.uploadPromise=promise;updateControls();return promise;
}
async function latestImage(){
 while(state.imageFile){const key=state.imageSequence+':'+imageSettings();await uploadImage();if(key===state.imageSequence+':'+imageSettings()&&state.image)return state.image;}
 throw new Error('Choose a JPEG or PNG cover first.');
}
$('image-input').onchange=e=>{if(e.target.files[0])chooseImage(e.target.files[0]).catch(e=>toast(e.message,true));};
$('dropzone').onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();$('image-input').click();}};
for(const type of ['dragenter','dragover'])$('dropzone').addEventListener(type,e=>{e.preventDefault();$('dropzone').classList.add('dragover');});
function transferredImage(transfer){
 if(!transfer)return null;
 const files=Array.from(transfer.files||[]);
 for(const item of Array.from(transfer.items||[]))if(item.kind==='file'){const file=item.getAsFile();if(file&&!files.includes(file))files.push(file);}
 const image=files.find(file=>file.type.startsWith('image/')||/\.(?:jpe?g|png)$/i.test(file.name||''));
 if(image)return image;
 // Accept image bytes, never dereference a supplied web/local URL.
 const uri=transfer.getData('text/uri-list')||transfer.getData('text/plain')||'';
 const html=transfer.getData('text/html')||'';
 if(uri.length>28*1024*1024||html.length>28*1024*1024)throw new Error('Image data is too large (20 MiB maximum).');
 const embedded=html.match(/\bsrc\s*=\s*["'](data:image\/(?:png|jpeg);base64,[A-Za-z0-9+/=\r\n]+)["']/i);
 const value=uri.trim().startsWith('data:image/')?uri.trim():embedded&&embedded[1];
 if(!value)return null;
 const match=value.match(/^data:image\/(png|jpeg);base64,([A-Za-z0-9+/=\r\n]+)$/i);
 if(!match)throw new Error('Paste or drop a JPEG or PNG image.');
 const decoded=atob(match[2]);if(decoded.length>20*1024*1024)throw new Error('Image is larger than 20 MiB.');
 const data=new Uint8Array(decoded.length);for(let i=0;i<decoded.length;i++)data[i]=decoded.charCodeAt(i);
 return new Blob([data],{type:'image/'+match[1].toLowerCase()});
}
function acceptTransferredImage(transfer){
 if(state.activeJob||state.restarting)throw new Error('Wait for the current operation to finish before choosing artwork.');
 const image=transferredImage(transfer);
 if(image){chooseImage(image).catch(error=>toast(error.message,true));return true;}
 return false;
}
const imageLinkHelp='The browser shared a link instead of image data. Use Copy image, then Ctrl+V here, or save the image and drop the file.';
$('dropzone').ondragleave=()=>$('dropzone').classList.remove('dragover');
$('dropzone').ondrop=event=>{
 event.preventDefault();$('dropzone').classList.remove('dragover');
 try{if(!acceptTransferredImage(event.dataTransfer))toast(imageLinkHelp,true);}catch(error){toast(error.message,true);}
};
document.addEventListener('paste',event=>{
 if($('collection-view').classList.contains('hidden')||document.querySelector('dialog[open]'))return;
 if(event.target.closest('input,textarea,select,[contenteditable]'))return;
 try{
  if(acceptTransferredImage(event.clipboardData))event.preventDefault();
  else if(/<img\b/i.test(event.clipboardData.getData('text/html'))){event.preventDefault();toast(imageLinkHelp,true);}
 }catch(error){event.preventDefault();toast(error.message,true);}
});
// Prevent an accidental file drop outside the image field from navigating away.
document.addEventListener('dragover',event=>{if(Array.from(event.dataTransfer.types).includes('Files'))event.preventDefault();});
document.addEventListener('drop',event=>{if(!event.target.closest('#dropzone')&&Array.from(event.dataTransfer.types).includes('Files')){event.preventDefault();toast('Drop the image in the New Artwork box.');}});
$('jpeg-quality').oninput=()=>{$('quality-value').textContent=$('jpeg-quality').value;state.plan=null;};
for(const id of ['image-output','max-edge','jpeg-quality'])$(id).addEventListener('change',()=>{state.plan=null;state.image=null;uploadImage().catch(e=>toast(e.message,true));});
$('rotate-image').onclick=()=>{if(!state.imageFile||state.activeJob)return;state.rotation=(state.rotation+90)%360;$('rotation-value').textContent=state.rotation+'° clockwise';state.plan=null;uploadImage().catch(e=>toast(e.message,true));};
for(const id of ['action','picture-type','description','policy','reclaim-space'])$(id).addEventListener('change',()=>{state.plan=null;});
$('policy').addEventListener('change',()=>{$('policy-help').textContent={existing:'Updates stores that already have artwork. If none do, uses existing tags; untagged MP3 defaults to ID3, MPC to APEv2.',all:'MP3/MPC: ID3 + APEv2. FLAC: native pictures plus existing outer and legacy artwork stores. Ogg and M4A: their native store.',native:'FLAC PICTURE blocks, Ogg comments or MP4 covr only. MP3 and MPC have no native image container; choose ID3 or APEv2.',id3:'Use or create ID3v2 on MP3 / MPC; existing ID3 wrappers on FLAC can also be edited.',ape:'Use or create APEv2 on MP3 / MPC; existing APE wrappers on FLAC can also be edited.'}[$('policy').value];});
$('action').addEventListener('change',()=>{const compact=$('action').value==='compact';$('picture-type').disabled=$('action').value==='remove_all'||compact;$('description').disabled=$('action').value.startsWith('remove')||compact;$('policy').disabled=compact;$('reclaim-space').disabled=compact;if(compact)$('reclaim-space').checked=true;});
$('inspect-selected').onclick=()=>runJob({operation:'inspect',ids:[...state.selected]}).catch(e=>toast(e.message,true));
$('preview').onclick=async()=>{
 try{const action=$('action').value;if(['replace','add'].includes(action))await latestImage();
  state.plan=null;await runJob({operation:'plan',ids:[...state.selected],image_id:state.image&&state.image.id,action,policy:$('policy').value,kind:Number($('picture-type').value),description:$('description').value,reclaim:$('reclaim-space').checked});
 }catch(e){toast(e.message,true);}
};
async function runJob(payload){
 if(state.activeJob)throw new Error('Wait for the current batch to finish.');
 if(state.pickerBusy||state.sourceBusy||state.backupBusy||state.restarting)throw new Error('Wait for the current operation to finish.');
 state.activeJob='starting';selectionChanged();
 $('apply-plan').disabled=true;$('apply-plan').classList.add('hidden');$('stop-job').disabled=true;$('stop-job').textContent='Starting…';
 let started;
 try{started=await api('jobs',payload);}catch(e){state.activeJob=null;selectionChanged();throw e;}
 state.activeJob=started.id;
 $('job-title').textContent={plan:'Review your batch',apply:'Applying verified changes',restore:'Restoring original files',inspect:'Inspecting artwork'}[payload.operation];
 $('job-description').textContent=payload.operation==='plan'?`${$('action').selectedOptions[0].text} · ${$('picture-type').selectedOptions[0].text} · ${$('policy').selectedOptions[0].text}. Building and verifying candidates; originals stay untouched.`:payload.operation==='apply'?'Each original is rechecked and replaced only after verification. Backups follow your settings.':payload.operation==='inspect'?'Read-only inventory of every selected file. Images are grouped by their actual tag stores.':'Restores refuse to overwrite files that have changed since the corresponding edit.';
 $('job-results').replaceChildren();$('job-summary').textContent='Working…';$('job-summary').className='notice';$('apply-plan').classList.add('hidden');$('apply-plan').disabled=true;$('stop-job').disabled=false;$('stop-job').textContent='Stop after current file';$('job-progress').value=0;$('job-counter').textContent='Starting…';
 if(!$('batch-dialog').open)$('batch-dialog').showModal();
 let rendered=0;
 try{
  while(true){
   const job=await api('job?id='+started.id+'&since='+rendered);$('job-progress').max=job.total||1;$('job-progress').value=job.done;$('job-counter').textContent=`${job.done} / ${job.total} files`;
   for(const r of job.results){if(payload.operation==='apply'&&r.backup_id){state.sessionBackups.add(r.backup_id);rememberSessionBackups();}const tr=el('tr');const name=el('td',null,r.name||r.id);const result=el('td',r.status==='error'?'job-error':'job-ok',r.error||(r.status==='verified'?`${r.targets.length?r.targets.join(' + '):'Artwork / padding'} · ${r.saved_bytes>0?'shrinks '+bytes(r.saved_bytes):r.saved_bytes<0?'grows '+bytes(-r.saved_bytes):'same size'} · ${r.backup_enabled?'backup on':'NO UNDO BACKUP'}`:r.status==='saved'?(r.warning||(r.changed?`Saved · ${r.backup_id?'backup created':'no undo backup'}${r.saved_bytes>0?' · freed '+bytes(r.saved_bytes):''}`:'Already matches; unchanged')):r.status==='inspected'?`${r.art_count} images · ${r.stores.map(s=>s.label+': '+s.artwork.map(a=>`${a.type_name}, ${a.width||'?'}×${a.height||'?'}, ${a.format}, ${bytes(a.bytes)}`).join('; ')).join(' / ')}`:r.status));tr.append(name,result);$('job-results').append(tr);}rendered=job.result_count;
   const errors=job.errors;const ok=job.result_count-errors;
   $('job-summary').textContent=`${ok} ${payload.operation==='plan'?'verified':payload.operation==='apply'?'completed':'restored'} · ${errors} failed${job.state==='running'?' · working…':job.state==='cancelled'?' · stopped':''}${job.error?' · '+job.error:''}`;$('job-summary').classList.toggle('error',!!errors||!!job.error);
   if(job.state!=='running'){
    if(job.plan_id&&ok){state.plan={id:job.plan_id,count:ok};$('apply-plan').textContent=`Apply to ${ok} file${ok===1?'':'s'} →`;$('apply-plan').classList.remove('hidden');$('apply-plan').disabled=false;}
    state.activeJob=null;$('stop-job').textContent='Close';$('stop-job').disabled=false;
    if(job.state==='error')toast(job.error,true);
    if(payload.operation!=='plan'){state.plan=null;if(['apply','restore'].includes(payload.operation)){invalidateArtworkBadges();}if(state.focused)inspect(state.focused);await listing();}
    break;
   }
   await new Promise(resolve=>setTimeout(resolve,450));
  }
 }catch(e){$('job-summary').textContent='Connection interrupted. The server may still be finishing the current file. Do not start another edit until you reconnect. '+e.message;$('job-summary').classList.add('error');throw e;}finally{state.activeJob=null;selectionChanged();}
}
$('apply-plan').onclick=async()=>{if(!state.plan)return;const plan=state.plan;state.plan=null;try{await runJob({operation:'apply',plan_id:plan.id});}catch(e){toast(e.message,true);}};
$('stop-job').onclick=async()=>{if(state.activeJob){$('stop-job').disabled=true;await api('cancel',{id:state.activeJob}).catch(e=>toast(e.message,true));}else{$('batch-dialog').close();}};
$('close-dialog').onclick=()=>{if(state.activeJob)toast('Use Stop to finish the current file safely.');else $('batch-dialog').close();};
$('batch-dialog').addEventListener('cancel',e=>{if(state.activeJob){e.preventDefault();toast('Use Stop to finish the current file safely.');}});
async function loadHistory(){
 const sequence=++state.historySequence;const data=await api('history');await loadPreferences();if(sequence!==state.historySequence)return;state.history=data.items;$('backup-directory').textContent='Backups: '+data.directory;$('history-list').replaceChildren();$('backup-total').textContent=`${data.items.length.toLocaleString()} backup${data.items.length===1?'':'s'} · ${bytes(data.items.reduce((sum,item)=>sum+item.size,0))}`;
 if(!data.items.length){$('history-list').append(el('div','empty-message','No backups saved. Original files appear here after an edit.'));updateControls();return;}
 for(const item of data.items){const row=el('div','history-row');const detail=el('div','history-detail');detail.append(el('strong',null,item.name),el('p',null,item.path),el('p',null,`${new Date(item.created*1000).toLocaleString()} · ${bytes(item.size)} · ${item.restored?'Restored':item.state==='prepared'?'Recovery backup (interrupted operation)':'Original saved'}`));const actions=el('div','history-actions');const button=el('button','button secondary',item.restored?'Restored':'Restore original ↶');button.dataset.backupAction='restore';button.dataset.restored=String(!!item.restored);button.onclick=async()=>{try{await runJob({operation:'restore',backups:[item.id]});await loadHistory();}catch(e){toast(e.message,true);}};const remove=el('button','button secondary danger-button','Delete backup…');remove.dataset.backupAction='delete';remove.setAttribute('aria-label','Delete backup of '+item.name);remove.onclick=()=>confirmBackupDeletion([item]);actions.append(button,remove);row.append(detail,actions);$('history-list').append(row);}
 updateControls();
}
$('refresh-history').onclick=()=>loadHistory().catch(e=>toast(e.message,true));
$('cleanup-backups').onclick=()=>confirmBackupDeletion(state.history);
function confirmBackupDeletion(items){
 if(state.activeJob||state.backupBusy||state.restarting){toast('Wait for the current operation to finish.');return;}
 if(!items.length)return;
 state.pendingBackupDeletion=items.slice();const total=items.reduce((sum,item)=>sum+item.size,0);$('delete-backups-title').textContent=items.length===1?'Delete this backup?':'Clean up backups?';$('delete-backups-summary').textContent=`Permanently delete ${items.length.toLocaleString()} backup${items.length===1?' of '+items[0].name:''}${items.length===1?'':'s'} (${bytes(total)}) from the backup folder?`;$('confirm-delete-backups').textContent=`Delete ${items.length===1?'backup':items.length.toLocaleString()+' backups'}`;$('delete-backups-error').classList.add('hidden');$('delete-backups-dialog').showModal();
}
$('cancel-delete-backups').onclick=()=>{if(state.backupBusy)return;state.pendingBackupDeletion=[];$('delete-backups-dialog').close();};
$('delete-backups-dialog').addEventListener('cancel',e=>{if(state.backupBusy)e.preventDefault();else state.pendingBackupDeletion=[];});
$('confirm-delete-backups').onclick=async()=>{
 if(state.activeJob||state.backupBusy||!state.pendingBackupDeletion.length)return;
 const items=state.pendingBackupDeletion.slice();state.backupBusy=true;updateControls();$('confirm-delete-backups').disabled=true;$('cancel-delete-backups').disabled=true;$('confirm-delete-backups').textContent='Deleting…';
 try{
  const result=await api('backups/delete',{ids:items.map(item=>item.id)});state.pendingBackupDeletion=[];for(const id of result.deleted)state.sessionBackups.delete(id);rememberSessionBackups();const errors=result.errors||[];
  $('backup-errors').classList.toggle('hidden',!errors.length);$('backup-errors').textContent=errors.map(item=>`${(items.find(backup=>backup.id===item.id)||{}).name||item.id}: ${item.error}`).join('\n');
  await loadHistory();$('delete-backups-dialog').close();const count=result.deleted.length;toast(`${count.toLocaleString()} backup${count===1?'':'s'} deleted${result.freed_bytes!=null?' · '+bytes(result.freed_bytes)+' freed':''}.${errors.length?' '+errors.length+' could not be deleted; see details above.':''}`,!!errors.length);
 }catch(e){$('delete-backups-error').textContent=e.message;$('delete-backups-error').classList.remove('hidden');$('confirm-delete-backups').textContent='Retry deletion';}
 finally{state.backupBusy=false;$('confirm-delete-backups').disabled=false;$('cancel-delete-backups').disabled=false;updateControls();}
};
$('open-backups').onclick=async()=>{if(state.activeJob||state.backupBusy)return;try{await api('backups/open',{});toast('Backup folder opened in your file manager.');}catch(e){toast(e.message,true);}};
$('restart-workspace').onclick=async()=>{
 if(state.activeJob||state.pickerBusy||state.sourceBusy||state.backupBusy||state.restarting||state.pendingUploads)return;
 state.restarting=true;updateControls();$('restart-workspace').textContent='Restarting…';
 try{await api('restart',{});toast('Restarting workspace. Your workspace and backups are kept.');setTimeout(()=>location.reload(),350);}catch(e){state.restarting=false;$('restart-workspace').textContent='↻ Restart';updateControls();toast(e.message,true);}
};
function paintArtworkBadge(badge, status){
 status=status||{state:'checking'};badge.className='artwork-indicators'+(badge.dataset.fileId?' file-artwork':'');badge.dataset.status=status.state;badge.replaceChildren();
 const labels=[];const folder=badge.dataset.scope==='folder';
 function icon(kind,glyph,label){const child=el('span','artwork-badge '+kind,glyph);if(kind==='reclaimable'){child.textContent='';const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 16 16');svg.setAttribute('aria-hidden','true');const path=document.createElementNS('http://www.w3.org/2000/svg','path');path.setAttribute('d','M8 2v8M5 7l3 3 3-3M3 12v2h10v-2');svg.append(path);child.append(svg);}child.title=label;child.setAttribute('aria-label',label);child.setAttribute('role','img');badge.append(child);labels.push(label);}
 if(status.embedded||status.source==='embedded')icon('present','▧','Embedded artwork found'+(folder?' in this folder or a subfolder.':'.'));
 if(status.nearby||status.source==='nearby')icon('nearby','▧','Nearby cover image found'+(folder?' in this folder or a subfolder.':'.'));
 if(status.reclaimable_bytes>0)icon('reclaimable','↧',(folder?'At least one file has ':'')+bytes(status.reclaimable_bytes)+' of recognized unused tag space. Review reclamation before applying.');
 if(status.state==='checking')icon('checking','◌','Checking artwork and unused tag space…');
 else if(status.state==='unavailable')icon('unavailable','?','Check unavailable: '+(status.error||'inspect this file for details'));
 else if(!labels.length)icon('absent','◇','No recognized artwork or unused tag space found'+(folder?' in this folder or a subfolder.':'.'));
 badge.title=labels.join(' ');
}
function artworkBadge(status){const badge=el('span','artwork-indicators');paintArtworkBadge(badge,status);return badge;}
function paintFileBadge(id,status){for(const badge of document.querySelectorAll('.file-artwork'))if(badge.dataset.fileId===id)paintArtworkBadge(badge,status);}
function cacheArtworkStatus(id,status){state.artwork.delete(id);state.artwork.set(id,status);while(state.artwork.size>8192)state.artwork.delete(state.artwork.keys().next().value);}
function invalidateArtworkBadges(){state.artwork.clear();state.badgeSequence++;if(state.tree)for(const node of state.tree.nodes.values()){node.artworkStatus=null;paintArtworkBadge(node.badge);}}
let badgeTimer,badgeBusy=false,badgeAgain=false;
function scheduleArtworkBadges(){clearTimeout(badgeTimer);if(badgeBusy){badgeAgain=true;return;}badgeTimer=setTimeout(refreshArtworkBadges,60);}
function cancelFolderBadges(){state.badgeSequence++;api('artwork/status',{folders:[]}).catch(()=>{});scheduleArtworkBadges();}
async function refreshArtworkBadges(){
 if(badgeBusy)return;
 if(state.activeJob||state.sourceBusy){badgeTimer=setTimeout(refreshArtworkBadges,500);return;}
 const ids=$('collection-view').classList.contains('hidden')?[]:state.page.map(file=>file.id).filter(id=>!state.artwork.has(id)||state.artwork.get(id).state==='checking');
 const tree=!$('collection-view').classList.contains('hidden')&&state.tree?state.tree:null;
 const paths=tree?[...tree.nodes.values()].filter(node=>node.row.getClientRects().length&&(!node.artworkStatus||node.artworkStatus.state==='checking')).map(node=>node.path):[];
 if(!ids.length&&!paths.length)return;
 const sequence=state.badgeSequence;badgeBusy=true;badgeAgain=false;let checking=false;
 try{
  const batches=Math.max(1,Math.ceil(paths.length/200));
  for(let index=0;index<batches;index++){
   if(sequence!==state.badgeSequence)break;
   const body={ids:index?[]:ids};if(tree&&paths.length){body.root=tree.root;body.folders=paths.slice(index*200,(index+1)*200);}
   const result=await api('artwork/status',body);if(sequence!==state.badgeSequence)break;
   for(const [id,status] of Object.entries(result.files)){cacheArtworkStatus(id,status);paintFileBadge(id,status);checking=checking||status.state==='checking';}
   if(tree===state.tree)for(const [path,status] of Object.entries(result.folders)){const node=tree.nodes.get(path);if(node){node.artworkStatus=status;paintArtworkBadge(node.badge,status);checking=checking||status.state==='checking';}}
  }
 }catch(e){
  if(sequence===state.badgeSequence){const status={state:'unavailable',error:e.message};for(const id of ids)paintFileBadge(id,status);if(tree===state.tree)for(const path of paths)paintArtworkBadge(tree.nodes.get(path).badge,status);}
 }finally{badgeBusy=false;if(badgeAgain||sequence!==state.badgeSequence)scheduleArtworkBadges();else if(checking)badgeTimer=setTimeout(refreshArtworkBadges,1000);}
}
listing().catch(e=>toast(e.message,true));
loadPreferences().catch(e=>toast(e.message,true));
api('info').then(data=>{$('app-version').textContent=data.version;$('info-settings').textContent=data.preferences_file;document.title='C.R.A.P. Covers '+data.version;}).catch(()=>{});

$('quit-app').onclick=async()=>{try{await api('quit',{});sessionStorage.removeItem('crapcovers-token');$('quit-app').disabled=true;document.body.classList.remove('service-running');document.body.classList.add('service-stopped');toast('C.R.A.P. Covers has stopped. You can close this tab.');}catch(e){toast(e.message,true);}};

async function loadPreferences(){
 const data=await api('preferences');state.preferences=data;$('info-backups').textContent=data.backup_directory;renderWorkspacePreferences(data.workspace);
 $('automatic-backups').checked=data.automatic_backups;$('prompt-cleanup').checked=data.prompt_cleanup;$('backup-folder-path').value=data.backup_directory;
 $('backup-directory').textContent='Active backup folder: '+data.backup_directory+(data.backup_error?' · Unavailable: '+data.backup_error:'');
 $('backup-status-title').textContent=data.automatic_backups?'Automatic backups enabled':'Automatic backups disabled';
 $('backup-status-copy').textContent=data.automatic_backups?'Every write is verified. Changed files get a full backup.':'Audio and metadata are still verified. Changes have no C.R.A.P. Covers undo backup.';
 return data;
}
async function savePreferences(values){
 if(state.activeJob||state.backupBusy||state.pickerBusy||state.sourceBusy)return;
 state.backupBusy=true;state.plan=null;updateControls();
 try{await api('preferences',values);await loadHistory();toast('Backup settings saved. Existing backups have been kept.');}
 catch(e){await loadPreferences().catch(()=>{});toast(e.message,true);}
 finally{state.backupBusy=false;updateControls();}
}
$('automatic-backups').onchange=()=>savePreferences({automatic_backups:$('automatic-backups').checked});
$('prompt-cleanup').onchange=()=>savePreferences({prompt_cleanup:$('prompt-cleanup').checked});
$('save-backup-folder').onclick=()=>savePreferences({backup_directory:$('backup-folder-path').value.trim()});
$('choose-backup-folder').onclick=async()=>{
 if(state.activeJob||state.pickerBusy||state.sourceBusy||state.backupBusy)return;
 state.pickerBusy=true;updateControls();
 try{const result=await api('pick',{mode:'folder',initial_dir:state.preferences.backup_directory,purpose:'backup'});state.pickerBusy=false;if(result.folder)await savePreferences({backup_directory:result.folder});}
 catch(e){toast(e.message,true);}finally{state.pickerBusy=false;updateControls();}
};
async function confirmSourceChange(){
 if(!state.preferences.prompt_cleanup||!state.sessionBackups.size)return true;
 const data=await api('history');const items=data.items.filter(item=>state.sessionBackups.has(item.id));
 if(!items.length)return true;
 $('switch-folder-summary').textContent=`You created ${items.length} backup${items.length===1?'':'s'} (${bytes(items.reduce((sum,item)=>sum+item.size,0))}) while editing this workspace. Keep them, or delete them before switching folders?`;
 $('switch-folder-error').classList.add('hidden');$('switch-folder-dialog').showModal();
 return new Promise(resolve=>{state.switchResolver={resolve,items};});
}
function finishSourceSwitch(proceed){if(!state.switchResolver)return;const {resolve}=state.switchResolver;state.switchResolver=null;$('switch-folder-dialog').close();resolve(proceed);}
$('cancel-switch-folder').onclick=()=>finishSourceSwitch(false);
$('keep-switch-backups').onclick=()=>finishSourceSwitch(true);
$('switch-folder-dialog').addEventListener('cancel',e=>{e.preventDefault();if(!state.backupBusy)finishSourceSwitch(false);});
$('delete-switch-backups').onclick=async()=>{
 if(!state.switchResolver||state.backupBusy)return;
 state.backupBusy=true;for(const id of ['cancel-switch-folder','keep-switch-backups','delete-switch-backups'])$(id).disabled=true;
 try{const result=await api('backups/delete',{ids:state.switchResolver.items.map(item=>item.id)});for(const id of result.deleted)state.sessionBackups.delete(id);rememberSessionBackups();if(result.errors.length)throw new Error(result.errors.map(item=>item.error).join('\n'));finishSourceSwitch(true);}
 catch(e){$('switch-folder-error').textContent=e.message;$('switch-folder-error').classList.remove('hidden');}
 finally{state.backupBusy=false;for(const id of ['cancel-switch-folder','keep-switch-backups','delete-switch-backups'])$(id).disabled=false;updateControls();}
};
