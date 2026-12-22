'use strict';

function belowFolder(path, parent){return path!==parent&&(!parent||path.startsWith(parent+'/'));}
function includedFolder(path){
 const rules=state.tree.rules;
 while(!rules.has(path)){if(!path)return false;path=path.slice(0,Math.max(0,path.lastIndexOf('/')));}
 return rules.get(path);
}
function folderCheckState(path){
 const included=includedFolder(path);
 for(const [child,value] of state.tree.rules)if(belowFolder(child,path)&&value!==included)return 'mixed';
 return included?'true':'false';
}
function updateFolderChecks(){
 if(!state.tree)return;
 for(const node of state.tree.nodes.values()){
  const value=folderCheckState(node.path);node.check.checked=value==='true';node.check.indeterminate=value==='mixed';node.item.setAttribute('aria-checked',value);
 }
 const values=[...state.tree.rules.values()];const included=values.filter(Boolean).length,excluded=values.length-included;
 $('folder-selection-summary').textContent=included?(state.tree.rules.size===1&&state.tree.rules.get('')?'All folders and subfolders included.':`${included} included branch${included===1?'':'es'}${excluded?' · '+excluded+' excluded branch'+(excluded===1?'':'es'):''}. Files directly in unchecked parents stay out.`):'No folders selected.';
 const busy=state.treeLoading||state.sourceBusy||state.pickerBusy||!!state.activeJob||state.backupBusy;
 $('load-folders').disabled=!included||busy;for(const node of state.tree.nodes.values()){node.check.disabled=busy;node.nameButton.disabled=busy;node.row.classList.toggle('active',state.collectionSource.folder===folderPath(node.path));}
}
function setFolderRule(path, included){
 for(const key of [...state.tree.rules.keys()])if(key===path||belowFolder(key,path))state.tree.rules.delete(key);
 if(!path||included!==includedFolder(path))state.tree.rules.set(path,included);
 updateFolderChecks();
}
function showFolderError(message){dismissible($('folder-error'),message);}
function folderNode(path, name){
 const tree=state.tree;const item=el('div','folder-node');item.setAttribute('role','treeitem');item.dataset.path=path;
 const row=el('div','folder-row');const toggle=el('button','folder-toggle','▸');toggle.type='button';toggle.setAttribute('aria-label','Expand '+name);
 const label=el('label','folder-label');const check=el('input');check.type='checkbox';check.setAttribute('aria-label','Include '+name+' and its subfolders');
 const icon=el('span','folder-glyph','▱');icon.setAttribute('aria-hidden','true');const text=el('button','folder-name',name);text.type='button';text.title='Browse '+name;
 const badge=artworkBadge();badge.dataset.scope='folder';const count=el('span','folder-count');label.append(check,icon);row.append(toggle,label,text,badge,count);item.append(row);
 const children=el('div','folder-children hidden');children.setAttribute('role','group');item.append(children);
 const node={path,name,item,row,toggle,check,children,count,badge,nameButton:text,loaded:false,expanded:false,busy:false,offset:0};tree.nodes.set(path,node);
 toggle.onclick=()=>expandFolder(node).catch(e=>showFolderError(e.message));check.onchange=()=>setFolderRule(path,check.checked);text.onclick=()=>browseFolder(path).catch(e=>showFolderError(e.message));
 row.onkeydown=e=>{
  const visible=[...$('folder-tree').querySelectorAll('.folder-row')].filter(row=>row.getClientRects().length);
  const index=visible.indexOf(row);let target;
  if(e.key==='ArrowDown')target=visible[Math.min(visible.length-1,index+1)];
  else if(e.key==='ArrowUp')target=visible[Math.max(0,index-1)];
  else if(e.key==='Home')target=visible[0];else if(e.key==='End')target=visible[visible.length-1];
  else if(e.key==='ArrowRight'){if(!node.expanded)expandFolder(node).catch(e=>showFolderError(e.message));else target=visible[index+1];}
  else if(e.key==='ArrowLeft'){if(node.expanded)collapseFolder(node);else{const parent=path.slice(0,Math.max(0,path.lastIndexOf('/')));if(path&&tree.nodes.has(parent))target=tree.nodes.get(parent).row;}}
  else return;
  e.preventDefault();if(target)target.querySelector('input').focus();
 };
 item.setAttribute('aria-expanded','false');return node;
}
function collapseFolder(node){node.expanded=false;node.children.classList.add('hidden');node.item.setAttribute('aria-expanded','false');node.toggle.textContent=node.toggle.disabled?'':'▸';node.toggle.setAttribute('aria-label','Expand '+node.name);scheduleArtworkBadges();}
function applyFolderPage(node, data){
 for(const folder of data.folders){const child=folderNode(folder.path,folder.name);node.children.append(child.item);}
 node.offset=data.offset+data.folders.length;node.loaded=true;
 node.count.textContent=`${data.direct_files} file${data.direct_files===1?'':'s'} here${data.total_folders?' · '+data.total_folders+' folder'+(data.total_folders===1?'':'s'):''}`;
 if(node.more)node.more.remove();node.more=null;
 if(data.has_more){const more=el('button','text-button folder-more','Show more folders…');more.onclick=()=>loadFolderPage(node).catch(e=>showFolderError(e.message));node.children.append(more);node.more=more;}
 if(!data.total_folders){node.toggle.disabled=true;node.toggle.textContent='';node.item.removeAttribute('aria-expanded');}
 else{node.expanded=true;node.children.classList.remove('hidden');node.item.setAttribute('aria-expanded','true');node.toggle.textContent='▾';node.toggle.setAttribute('aria-label','Collapse '+node.name);}
 if(data.warnings.length)showFolderError(data.warnings.join('\n'));
 updateFolderChecks();scheduleArtworkBadges();
}
async function loadFolderPage(node){
 if(node.busy)return;const tree=state.tree;node.busy=true;node.toggle.setAttribute('aria-busy','true');if(node.more)node.more.disabled=true;
 try{const data=await api('folders/tree',{root:tree.root,path:node.path,offset:node.offset});if(state.tree!==tree)return;applyFolderPage(node,data);}
 finally{node.busy=false;node.toggle.removeAttribute('aria-busy');if(node.more)node.more.disabled=false;}
}
async function expandFolder(node){
 if(node.busy||node.toggle.disabled)return;
 if(node.expanded){collapseFolder(node);return;}
 if(!node.loaded){await loadFolderPage(node);return;}
 node.expanded=true;node.children.classList.remove('hidden');node.item.setAttribute('aria-expanded','true');node.toggle.textContent='▾';node.toggle.setAttribute('aria-label','Collapse '+node.name);scheduleArtworkBadges();
}
async function openFolderTree(root, refresh=false){
 const sequence=++state.treeSequence;
 showFolderError('');
 if(refresh)invalidateArtworkBadges();
 if(!refresh&&state.tree&&state.tree.root===root){updateFolderChecks();scheduleArtworkBadges();return;}
 const old=state.tree;state.badgeSequence++;state.tree=null;state.treeLoading=true;$('load-folders').disabled=true;$('folder-root').textContent=root;$('folder-tree').replaceChildren(el('p','loading','Reading folders…'));
 try{
  const data=await api('folders/tree',{root,refresh});if(sequence!==state.treeSequence)return;
  const previous=old&&old.root===data.root?old.rules:null;
  const saved=state.collectionSource.folder===data.root&&state.collectionSource.folder_selection;
  state.tree={root:data.root,nodes:new Map(),rules:previous||new Map(saved?saved.map(rule=>[rule.path,rule.included]):[['',true]])};
  $('folder-path').value=data.root;$('folder-root').textContent=data.root;sessionStorage.setItem('crapcovers-tree-root',data.root);$('folder-tree').replaceChildren();const node=folderNode('',data.name);$('folder-tree').append(node.item);applyFolderPage(node,data);
 }catch(e){if(sequence===state.treeSequence){$('folder-tree').replaceChildren();showFolderError(e.message);}}
 finally{if(sequence===state.treeSequence){state.treeLoading=false;updateFolderChecks();}}
}
function folderPath(path){const root=state.tree.root;return path?root.replace(/[\\/]$/,'')+(root.includes('\\')?'\\':'/')+path.split('/').join(root.includes('\\')?'\\':'/'):root;}
async function browseRoot(root){
 if(state.sourceBusy||state.activeJob||state.backupBusy)return;
 state.treeRestore=true;const loaded=await loadSource({folder:root,recursive:$('recursive').checked});
 if(loaded)await openFolderTree(root,true);else if(state.tree)$('folder-path').value=state.tree.root;
}
async function browseFolder(path){
 if(!state.tree||state.sourceBusy||state.activeJob||state.pickerBusy||state.backupBusy)return;
 showFolderError('');await loadSource({folder:folderPath(path),recursive:$('recursive').checked,tree_root:state.tree.root});updateFolderChecks();
}
$('recursive').onchange=()=>{if(state.tree){const current=state.collectionSource.folder;const node=[...state.tree.nodes.values()].find(node=>folderPath(node.path)===current);if(node)browseFolder(node.path).catch(e=>showFolderError(e.message));}};
$('include-all-folders').onclick=()=>{if(state.tree){state.tree.rules=new Map([['',true]]);updateFolderChecks();}};
$('clear-folders').onclick=()=>{if(state.tree){state.tree.rules=new Map([['',false]]);updateFolderChecks();}};
$('collapse-folders').onclick=()=>{if(state.tree)for(const node of state.tree.nodes.values())if(node.path)collapseFolder(node);};
$('refresh-folders').onclick=()=>{if(state.tree)openFolderTree(state.tree.root,true);};
$('load-folders').onclick=async()=>{
 if(!state.tree||state.sourceBusy||state.treeLoading||state.activeJob||state.pickerBusy)return;const tree=state.tree;
 const selection=[...tree.rules].map(([path,included])=>({path,included}));
 try{await loadSource({folder:tree.root,recursive:true,folder_selection:selection});updateFolderChecks();}
 catch(e){showFolderError(e.message);}
};
