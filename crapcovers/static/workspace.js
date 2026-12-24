'use strict';

// Loaded before app.js; existing panel nodes are moved, never recreated.
const rowHeightMin=220, rowHeightMax=10000;
const workspaceSpace=Math.max(570,window.innerHeight-132);
const workspaceDefaults={top_split:32,bottom_split:50,top_height:Math.min(rowHeightMax,Math.round(workspaceSpace*.42)),bottom_height:Math.min(rowHeightMax,Math.round(workspaceSpace*.58)),auto_inspect:false,layout:null,page_scroll_enabled:false,page_scroll_width:48,page_scroll_side:'right',page_scroll_left_width:48,layout_presets:[],ui_scale:100};
const workspaceSettings={...workspaceDefaults};
const workspacePanels={folders:'Folders',collection:'Workspace',inspector:'Artwork inspector',editor:'New Artwork'};
const workspaceElement=document.getElementById('workspace');
const rowDragDistance=120, rowDragSlack=60; // Viewport pixels from the press point to full speed.
workspaceElement.style.setProperty('--row-drag-distance',rowDragDistance+'px');
const workspaceNodes={folders:document.getElementById('folder-panel'),collection:document.getElementById('library-panel'),inspector:document.getElementById('inspector-panel'),editor:document.getElementById('editor-panel')};
const clampWorkspace=(value,low,high)=>Math.max(low,Math.min(high,value));
const cloneLayout=layout=>layout.map(row=>({panels:[...row.panels],sizes:[...row.sizes],height:row.height}));
const clonePresets=presets=>presets.map(preset=>({id:preset.id,name:preset.name,layout:cloneLayout(preset.layout),ui_scale:preset.ui_scale}));
let workspaceLoaded=false,workspaceDirty=false,workspaceSave=Promise.resolve(),layoutEditing=false,layoutSnapshot=null,layoutSaving=false;
let workspaceRows=[],layoutDrag=null,dragSpaceReturn=null;
function uiScaleFactor(){return clampWorkspace(Number(workspaceSettings.ui_scale)||100,80,150)/100;}
function applyUiScale(){
 const factor=uiScaleFactor();
 document.documentElement.style.setProperty('--ui-scale',String(factor));
 document.body.classList.toggle('ui-scaled',Math.abs(factor-1)>.0001);
 const control=document.getElementById('ui-scale');
 if(control&&document.activeElement!==control)control.value=String(Math.round(factor*100));
}
function sameLayout(a,b){
 if(!Array.isArray(a)||!Array.isArray(b)||a.length!==b.length)return false;
 for(let index=0;index<a.length;index++){
  const left=a[index],right=b[index];
  if(left.height!==right.height||left.panels.length!==right.panels.length||left.sizes.length!==right.sizes.length)return false;
  for(let column=0;column<left.panels.length;column++)if(left.panels[column]!==right.panels[column]||Math.abs(left.sizes[column]-right.sizes[column])>.0001)return false;
 }
 return true;
}
function normalizePresets(values){
 if(!Array.isArray(values))return [];
 const result=[],seen=new Set();
 for(const preset of values){
  if(!preset||typeof preset!=='object')continue;
  const id=typeof preset.id==='string'&&preset.id.length&&preset.id.length<=64?preset.id:'';
  const name=typeof preset.name==='string'?preset.name.trim():'';
  if(!id||!name||seen.has(id)||!Array.isArray(preset.layout))continue;
  const scale=clampWorkspace(Number(preset.ui_scale)||100,80,150);
  result.push({id,name:name.slice(0,64),layout:cloneLayout(preset.layout),ui_scale:Math.round(scale/10)*10});
  seen.add(id);
  if(result.length>=40)break;
 }
 return result;
}
function selectedSavedPreset(){
 const selected=document.getElementById('layout-preset').value;
 if(!selected.startsWith('saved:'))return null;
 const id=selected.slice(6);
 return workspaceSettings.layout_presets.find(preset=>preset.id===id)||null;
}
function updatePresetDeleteButton(){
 document.getElementById('layout-delete-preset').disabled=!selectedSavedPreset();
}
function updateSaveCustomButton(){
 const button=document.getElementById('layout-save-current');
 button.disabled=activePresetValue()!=='custom';
}
function presetLayout(kind, sourceLayout=workspaceSettings.layout){
 const panels=sourceLayout.flatMap(row=>row.panels);
 const height=sourceLayout[0]?.height||workspaceDefaults.top_height;
 const groups=kind==='builtin:single'?[panels]:kind==='builtin:stack'?panels.map(panel=>[panel]):[panels.slice(0,2),panels.slice(2)];
 return groups.map((names,index)=>({panels:names,sizes:names.map(()=>100/names.length),height:sourceLayout[index]?.height||height}));
}
function builtinLayout(kind){return presetLayout(kind,legacyLayout(workspaceDefaults));}
function activePresetValue(){
 for(const saved of workspaceSettings.layout_presets){
  if(sameLayout(workspaceSettings.layout,saved.layout)&&(saved.ui_scale||100)===workspaceSettings.ui_scale)return 'saved:'+saved.id;
 }
 for(const kind of ['builtin:pairs','builtin:single','builtin:stack']){
  if(workspaceSettings.ui_scale===100&&sameLayout(workspaceSettings.layout,builtinLayout(kind)))return kind;
 }
 return 'custom';
}
function syncPresetSelection(){
 const preset=document.getElementById('layout-preset');
 if(!preset)return;
 const value=activePresetValue();
 const custom=Array.from(preset.options).find(option=>option.value==='custom');
 if(value==='custom'){
  if(!custom){
   const option=new Option('Custom (unsaved)','custom',true,true);
   option.disabled=true;
   preset.insertBefore(option,preset.firstChild);
  }else custom.selected=true;
 }else{
  if(custom)custom.remove();
  if(preset.value!==value)preset.value=value;
 }
 updatePresetDeleteButton();
 updateSaveCustomButton();
}
function legacyLayout(settings){return [
 {panels:['folders','collection'],sizes:[settings.top_split,100-settings.top_split],height:settings.top_height||workspaceDefaults.top_height},
 {panels:['inspector','editor'],sizes:[settings.bottom_split,100-settings.bottom_split],height:settings.bottom_height||workspaceDefaults.bottom_height}
];}
workspaceSettings.layout=legacyLayout(workspaceDefaults);
function normalizeSizes(row){const total=row.sizes.reduce((sum,size)=>sum+size,0);row.sizes=row.sizes.map(size=>size/total*100);}
function layoutElement(tag,cls,text){const node=document.createElement(tag);if(cls)node.className=cls;if(text!=null)node.textContent=text;return node;}
function renderWorkspaceRows(){
 if(layoutDrag)layoutDrag();
 // Reparent before discarding old row containers to retain uploads, tree state,
 // batch selections, event handlers and inspector image URLs.
 const fragment=document.createDocumentFragment();workspaceRows=[];
 workspaceSettings.layout.forEach((row,index)=>{
  const box=layoutElement('div','workspace-row'+(index===0?' browser-row':index===1?' details-row':''));
  box.id=index===0?'browser-row':index===1?'details-row':'workspace-row-'+index;
  const columns=[];
  row.panels.forEach((panel,column)=>{
   if(column){
    const handle=layoutElement('div','splitter column-splitter');handle.id=column===1&&index<2?(index===0?'browser-split':'details-split'):`column-split-${index}-${column}`;
    handle.setAttribute('role','separator');handle.setAttribute('aria-orientation','vertical');handle.setAttribute('aria-label','Resize '+workspacePanels[row.panels[column-1]]+' and '+workspacePanels[panel]);
    handle.setAttribute('aria-controls',workspaceNodes[row.panels[column-1]].id+' '+workspaceNodes[panel].id);
    connectLayoutSizer(handle,row,column-1);box.append(handle);columns.push(handle);
   }
   box.append(workspaceNodes[panel]);
  });
  const height=layoutElement('div','splitter row-splitter');height.id=index===0?'rows-split':index===1?'workspace-height':'row-height-'+index;
  height.setAttribute('role','separator');height.setAttribute('aria-orientation','horizontal');height.setAttribute('aria-label','Resize row '+(index+1)+' height');height.setAttribute('aria-controls',box.id);
  connectLayoutSizer(height,row);fragment.append(box,height);workspaceRows.push({row,box,columns,height});
 });
 fragment.append(layoutElement('div','row-drag-space','Drag the divider above toward the bottom edge to extend the last row.'));
 workspaceElement.replaceChildren(fragment);applyWorkspaceLayout();
}
function applyWorkspaceLayout(){
 if(dragSpaceReturn){dragSpaceReturn.cancel();dragSpaceReturn=null;}
 applyPageScrollStrip();
 workspaceRows.forEach(({row,box,columns,height},index)=>{
  const stacked=window.innerWidth<=760||row.panels.length>1&&((workspaceElement.clientWidth-9*(row.panels.length-1))/row.panels.length<220||row.sizes.some(size=>(workspaceElement.clientWidth-9*(row.panels.length-1))*size/100<180));
  box.classList.toggle('stacked',stacked);box.style.height=stacked?'auto':row.height+'px';box.style.setProperty('--row-height',row.height+'px');
  const tracks=[];row.sizes.forEach((size,column)=>{if(column)tracks.push('9px');tracks.push(`minmax(0,${size}fr)`);});box.style.gridTemplateColumns=stacked?'minmax(0,1fr)':tracks.join(' ');
  columns.forEach((handle,column)=>{
   const pair=row.sizes[column]+row.sizes[column+1],minimum=Math.min(pair/2,220/Math.max(1,workspaceElement.clientWidth)*100);
   handle.setAttribute('aria-valuemin',Math.ceil(minimum));handle.setAttribute('aria-valuemax',Math.floor(pair-minimum));handle.setAttribute('aria-valuenow',Math.round(row.sizes[column]));handle.setAttribute('aria-valuetext',Math.round(row.sizes[column])+' percent of row');
   handle.tabIndex=layoutEditing&&!stacked?0:-1;handle.setAttribute('aria-disabled',String(!layoutEditing||stacked));
  });
  height.setAttribute('aria-valuemin',rowHeightMin);height.setAttribute('aria-valuemax',rowHeightMax);height.setAttribute('aria-valuenow',row.height);height.setAttribute('aria-valuetext',Math.round(row.height)+' pixels');height.tabIndex=layoutEditing?0:-1;height.setAttribute('aria-disabled',String(!layoutEditing));
  const input=document.getElementById('layout-height-'+index);if(input&&document.activeElement!==input)input.value=row.height;
 });
 if(layoutEditing)syncPresetSelection();
}
function renderWorkspacePreferences(saved){
 if(workspaceLoaded)return;
 if(!workspaceDirty&&saved){
  for(const key of Object.keys(workspaceDefaults))if(saved[key]!=null)workspaceSettings[key]=saved[key];
  workspaceSettings.layout_presets=normalizePresets(saved.layout_presets);
  workspaceSettings.ui_scale=clampWorkspace(Number(saved.ui_scale)||100,80,150);
  workspaceSettings.layout=saved.layout?cloneLayout(saved.layout):legacyLayout(workspaceSettings);
 }
 workspaceLoaded=true;document.getElementById('auto-inspect').checked=workspaceSettings.auto_inspect;document.getElementById('edit-layout').disabled=false;
 applyUiScale();
 renderWorkspaceRows();autoInspectFirst();
}
function saveWorkspace(values){
 workspaceDirty=true;
 // Resizing/rearranging stays a draft until Save layout. Non-layout options
 // can still be saved while editing without publishing that draft.
 if(!values&&layoutEditing)return Promise.resolve();
 const saved=values||{...workspaceSettings,layout:cloneLayout(workspaceSettings.layout)};
 workspaceSave=workspaceSave.catch(()=>{}).then(()=>api('workspace',saved));
 return workspaceSave;
}
function autoInspectFirst(force=false){if(workspaceSettings.auto_inspect&&state.page.length&&(force||!state.page.some(file=>file.id===state.focused)))inspect(state.page[0].id);}
document.getElementById('auto-inspect').onchange=event=>{
 workspaceSettings.auto_inspect=event.target.checked;saveWorkspace({auto_inspect:workspaceSettings.auto_inspect}).catch(error=>toast('Could not save option: '+error.message,true));autoInspectFirst(true);
};
function setLayoutEditing(enabled){
 layoutEditing=enabled;workspaceElement.classList.toggle('layout-editing',enabled);document.body.classList.toggle('layout-editing',enabled);document.getElementById('layout-editor').classList.toggle('hidden',!enabled);
 const button=document.getElementById('edit-layout');button.textContent=enabled?'Save layout':'Edit layout';button.setAttribute('aria-pressed',String(enabled));
 if(enabled)renderLayoutControls();applyWorkspaceLayout();
}
document.getElementById('edit-layout').onclick=async()=>{
 if(layoutSaving)return;if(typeof view==='function')view('collection');
 if(!layoutEditing){layoutSnapshot={layout:cloneLayout(workspaceSettings.layout),layout_presets:clonePresets(workspaceSettings.layout_presets),ui_scale:workspaceSettings.ui_scale,page_scroll_enabled:workspaceSettings.page_scroll_enabled,page_scroll_width:workspaceSettings.page_scroll_width,page_scroll_side:workspaceSettings.page_scroll_side,page_scroll_left_width:workspaceSettings.page_scroll_left_width};setLayoutEditing(true);return;}
 if(layoutDrag)layoutDrag();layoutSaving=true;document.getElementById('layout-editor').inert=true;document.getElementById('edit-layout').disabled=true;document.getElementById('layout-cancel').disabled=true;
 try{
  await saveWorkspace({...workspaceSettings,layout:cloneLayout(workspaceSettings.layout)});setLayoutEditing(false);layoutSnapshot=null;document.getElementById('layout-error').classList.add('hidden');
 }catch(error){const message='Could not save layout: '+error.message;document.getElementById('layout-error').textContent=message;document.getElementById('layout-error').classList.remove('hidden');toast(message,true);}
 finally{layoutSaving=false;document.getElementById('layout-editor').inert=false;document.getElementById('edit-layout').disabled=false;document.getElementById('layout-cancel').disabled=false;}
};
document.getElementById('layout-cancel').onclick=()=>{
 if(layoutSaving)return;workspaceSettings.layout=cloneLayout(layoutSnapshot.layout);workspaceSettings.layout_presets=clonePresets(layoutSnapshot.layout_presets);workspaceSettings.ui_scale=layoutSnapshot.ui_scale;workspaceSettings.page_scroll_enabled=layoutSnapshot.page_scroll_enabled;workspaceSettings.page_scroll_width=layoutSnapshot.page_scroll_width;workspaceSettings.page_scroll_side=layoutSnapshot.page_scroll_side;workspaceSettings.page_scroll_left_width=layoutSnapshot.page_scroll_left_width;applyUiScale();renderWorkspaceRows();setLayoutEditing(false);layoutSnapshot=null;document.getElementById('layout-error').classList.add('hidden');
};
function moveLayoutPanel(panel,target,position){
 const rows=workspaceSettings.layout,source=rows.find(row=>row.panels.includes(panel)),column=source.panels.indexOf(panel);
 const destination=target<rows.length?rows[target]:{panels:[],sizes:[],height:source.height};
 if(!rows.includes(destination))rows.push(destination);
 const oldWeight=source.sizes[column];source.panels.splice(column,1);source.sizes.splice(column,1);if(source!==destination&&source.sizes.length)normalizeSizes(source);
 const insert=position==null?destination.panels.length:clampWorkspace(position,0,destination.panels.length);
 const weight=source===destination?oldWeight:destination.sizes.length?100/destination.sizes.length:100;
 destination.panels.splice(insert,0,panel);destination.sizes.splice(insert,0,weight);normalizeSizes(destination);
 workspaceSettings.layout=rows.filter(row=>row.panels.length);workspaceDirty=true;renderWorkspaceRows();renderLayoutControls();
}
function renderLayoutControls(){
 const controls=document.getElementById('layout-panel-settings');controls.replaceChildren();
 for(const [panel,name] of Object.entries(workspacePanels)){
  const rowIndex=workspaceSettings.layout.findIndex(row=>row.panels.includes(panel)),row=workspaceSettings.layout[rowIndex];
  const card=layoutElement('div','layout-panel-setting');card.append(layoutElement('strong',null,name));
  const label=layoutElement('label',null,'Row '),select=layoutElement('select');select.id='layout-row-'+panel;select.setAttribute('aria-label','Row for '+name);
  workspaceSettings.layout.forEach((unused,index)=>select.add(new Option('Row '+(index+1),index)));if(workspaceSettings.layout.length<4)select.add(new Option('New row',workspaceSettings.layout.length));select.value=rowIndex;
  select.onchange=()=>moveLayoutPanel(panel,Number(select.value));label.append(select);
  const orderLabel=layoutElement('label',null,'Position '),order=layoutElement('select');order.id='layout-position-'+panel;order.setAttribute('aria-label','Position of '+name);
  row.panels.forEach((unused,index)=>order.add(new Option(String(index+1),String(index+1))));order.value=row.panels.indexOf(panel)+1;order.disabled=row.panels.length<2;
  order.onchange=()=>moveLayoutPanel(panel,rowIndex,Number(order.value)-1);orderLabel.append(order);card.append(label,orderLabel);controls.append(card);
 }
 const heights=document.getElementById('layout-row-settings');heights.replaceChildren();
 workspaceSettings.layout.forEach((row,index)=>{
  const label=layoutElement('label',null,'Row '+(index+1)+' height (px) '),input=layoutElement('input');input.id='layout-height-'+index;input.type='number';input.min=rowHeightMin;input.max=rowHeightMax;input.step=10;input.value=row.height;
  input.onchange=()=>{const height=Number(input.value);if(!Number.isFinite(height)||height<rowHeightMin||height>rowHeightMax){input.value=row.height;toast(`Enter a row height between ${rowHeightMin} and ${rowHeightMax} pixels.`,true);return;}row.height=height;workspaceDirty=true;applyWorkspaceLayout();};
  input.onkeydown=event=>{if(event.key==='Enter'){event.preventDefault();input.blur();}};label.append(input);heights.append(label);
 });
 const preset=document.getElementById('layout-preset');
 preset.replaceChildren(
  new Option('Two rows of two','builtin:pairs'),
  new Option('All in one row','builtin:single'),
  new Option('One panel per row','builtin:stack')
 );
 for(const saved of workspaceSettings.layout_presets)preset.add(new Option(saved.name,'saved:'+saved.id));
 syncPresetSelection();
 const scale=document.getElementById('ui-scale');
 if(document.activeElement!==scale)scale.value=String(clampWorkspace(Number(workspaceSettings.ui_scale)||100,80,150));
 renderScrollOptions();
}
document.getElementById('layout-default').onclick=()=>{workspaceSettings.layout=legacyLayout(workspaceDefaults);renderWorkspaceRows();renderLayoutControls();workspaceDirty=true;};
document.getElementById('layout-preset').onchange=event=>{
 const kind=event.target.value;
 if(kind.startsWith('saved:')){
  const saved=workspaceSettings.layout_presets.find(preset=>preset.id===kind.slice(6));
  if(saved){workspaceSettings.layout=cloneLayout(saved.layout);workspaceSettings.ui_scale=saved.ui_scale||100;workspaceDirty=true;applyUiScale();renderWorkspaceRows();renderLayoutControls();}
  else syncPresetSelection();
  updatePresetDeleteButton();
  return;
 }
 workspaceSettings.layout=builtinLayout(kind);workspaceSettings.ui_scale=100;workspaceDirty=true;applyUiScale();renderWorkspaceRows();renderLayoutControls();
};
document.getElementById('layout-delete-preset').onclick=()=>{
 const saved=selectedSavedPreset();
 if(!saved||!confirm('Delete preset "'+saved.name+'"?'))return;
 workspaceSettings.layout_presets=workspaceSettings.layout_presets.filter(preset=>preset.id!==saved.id);
 workspaceDirty=true;
 renderLayoutControls();
};
const saveLayoutDialog=document.getElementById('layout-save-dialog');
const presetName=document.getElementById('layout-preset-name');
const presetError=document.getElementById('layout-preset-error');
function presetWarning(message){
 presetError.textContent=message;
 presetError.classList.toggle('hidden',!message);
 presetName.setAttribute('aria-invalid',String(!!message));
 if(message)presetName.focus();
}
document.getElementById('layout-save-current').onclick=()=>{
 const selected=selectedSavedPreset();
 presetName.value=selected?selected.name:'';
 presetWarning('');
 saveLayoutDialog.showModal();
 presetName.focus();
};
presetName.oninput=()=>presetWarning('');
document.getElementById('layout-save-close').onclick=()=>saveLayoutDialog.close();
document.getElementById('layout-save-cancel').onclick=()=>saveLayoutDialog.close();
document.getElementById('layout-save-form').onsubmit=event=>{
 event.preventDefault();
 const name=presetName.value.trim().slice(0,64);
 if(!name)return presetWarning('Enter a preset name.');
 const byName=workspaceSettings.layout_presets.some(preset=>preset.name.toLowerCase()===name.toLowerCase());
 if(byName)return presetWarning('A preset with this name already exists. Choose a different name.');
 const preset={id:Date.now().toString(36)+Math.random().toString(36).slice(2,8),name,layout:cloneLayout(workspaceSettings.layout),ui_scale:workspaceSettings.ui_scale};
 workspaceSettings.layout_presets=[preset,...workspaceSettings.layout_presets].slice(0,40);
 workspaceDirty=true;
 saveLayoutDialog.close();
 renderLayoutControls();
};
document.getElementById('ui-scale').onchange=event=>{
 const value=Number(event.target.value);
 if(!Number.isFinite(value)||value<80||value>150){event.target.value=String(workspaceSettings.ui_scale);toast('Choose a window scale between 80% and 150%.',true);return;}
 workspaceSettings.ui_scale=value;
 workspaceDirty=true;
 applyUiScale();
 applyWorkspaceLayout();
};
function connectLayoutSizer(handle,row,column){
 const horizontal=column!=null;let start=null,frame=null,lastY=0;
 function change(delta){
  if(horizontal){
   const pair=start.sizes[column]+start.sizes[column+1],minimum=Math.min(pair/2,220/start.width*100),left=clampWorkspace(start.sizes[column]+delta/start.width*100,minimum,pair-minimum);
   row.sizes[column]=left;row.sizes[column+1]=pair-left;
  }else row.height=Math.round(clampWorkspace(start.height+delta,rowHeightMin,rowHeightMax));
  workspaceDirty=true;applyWorkspaceLayout();
 }
 function resizeRow(){
  // Shrinking a page at its end can force scrollY upwards. Only count
  // deliberate edge scrolling, never feed that correction back into height.
  const travel=lastY-start.y+start.scrolled;
  // Give small corrections room to follow the pointer. Once the first
  // 60px are used, let the page actually contract under the viewport.
  const excess=Math.min(0,lastY-start.y+rowDragSlack);
  workspaceElement.style.minHeight=Math.max(0,(start.viewportBottom+start.scrolled+excess)/start.scale)+'px';
  change(travel/(start.scale*start.panels));
  window.scrollTo(0,start.scrollTop+start.scrolled);
 }
 function edgeScroll(now){
  if(!start||horizontal)return;
  const margin=72,bottom=window.innerHeight-margin;
  // 45% of the former 10/6 pixels per frame at 60 Hz. Limit jumps
  // after a stalled frame and carry fractional pixels between frames.
  const elapsed=clampWorkspace(now-start.time,0,32)/1000;
  start.time=now;
  // Leave the last few pixels at full speed so it is reachable even
  // with the browser maximized. Reversing pulls the divider off the edge.
  const travel=lastY-start.y,ramp=margin-6;
  // At the last divider a new upward drag can start at the very
  // bottom. Begin shrinking continuously within easy reach of that grip.
  const upward=Math.max((margin-lastY)/ramp,start.last?(-travel-rowDragSlack)/(rowDragDistance-rowDragSlack):0);
  const speed=lastY>bottom && travel>0 && start.direction>0 && row.height<rowHeightMax
   ? 270*Math.min(1,travel/rowDragDistance,(lastY-bottom)/ramp)
   : upward>0 && travel<0 && start.direction<0 && row.height>rowHeightMin && start.scrollTop+start.scrolled>0
    ? -162*Math.min(1,-travel/rowDragDistance,upward) : 0;
  if(speed){
   const distance=speed*elapsed+start.remainder;
   const pixels=Math.round(distance);
   start.remainder=distance-pixels;
   if(pixels){
    // Use an absolute scroll target to avoid accumulating rounding at
    // fractional display scales.
    start.scrolled=Math.max(-start.scrollTop,start.scrolled+pixels);
    resizeRow();
   }
  }else start.remainder=0;
  frame=requestAnimationFrame(edgeScroll);
 }
 handle.onpointerdown=event=>{
  if(!layoutEditing||layoutSaving||event.button!==0||start||horizontal&&handle.parentElement.classList.contains('stacked'))return;
  event.preventDefault();handle.focus({preventScroll:true});handle.setPointerCapture(event.pointerId);lastY=event.clientY;
  start={pointer:event.pointerId,scale:uiScaleFactor(),time:performance.now(),remainder:0,y:event.clientY,x:event.clientX,width:Math.max(1,workspaceElement.clientWidth-9*(row.panels.length-1)),sizes:[...row.sizes],height:row.height};
  document.body.classList.add('resizing',horizontal?'resizing-columns':'resizing-rows');
  handle.classList.add('dragging');layoutDrag=()=>finish({pointerId:start?.pointer});
  if(!horizontal){
   start.scrollTop=window.scrollY;start.scrolled=0;start.direction=0;
   start.last=row===workspaceSettings.layout[workspaceSettings.layout.length-1];
   start.panels=handle.previousElementSibling.classList.contains('stacked')?row.panels.length:1;
   const bounds=workspaceElement.getBoundingClientRect();
   start.viewportBottom=Math.min(bounds.bottom,window.innerHeight)-bounds.top;
   if(dragSpaceReturn)dragSpaceReturn.pause();
   frame=requestAnimationFrame(edgeScroll);
  }
 };
 handle.onpointermove=event=>{
  if(!start||event.pointerId!==start.pointer)return;
  if(horizontal){change((event.clientX-start.x)/start.scale);return;}
  if(event.clientY===lastY)return;
  start.direction=Math.sign(event.clientY-lastY);
  lastY=event.clientY;resizeRow();
 };
 function finish(event){
  if(!start||event.pointerId!==start.pointer)return;
  start=null;if(frame)cancelAnimationFrame(frame);frame=null;layoutDrag=null;
  if(!horizontal){
   // Ease the extra space away on release if the page would otherwise
   // jump back to its new end. Any new layout change takes precedence.
   const held=workspaceElement.offsetHeight;
   workspaceElement.style.minHeight='';
   if(dragSpaceReturn){dragSpaceReturn.cancel();dragSpaceReturn=null;}
   const resting=workspaceElement.offsetHeight;
   if(held>resting+1&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
    dragSpaceReturn=workspaceElement.animate({minHeight:[held+'px',resting+'px']},{duration:240,easing:'ease-out'});
   }
   requestAnimationFrame(updatePageScrollStrip);
  }
  document.body.classList.remove('resizing','resizing-columns','resizing-rows');handle.classList.remove('dragging');
 }
 handle.onpointerup=finish;handle.onpointercancel=finish;handle.onlostpointercapture=finish;
 handle.onkeydown=event=>{
  if(!layoutEditing||layoutSaving)return;
  const backwards=horizontal?'ArrowLeft':'ArrowUp',forwards=horizontal?'ArrowRight':'ArrowDown';if(![backwards,forwards,'Home','End'].includes(event.key))return;
  event.preventDefault();const step=horizontal?(event.shiftKey?5:1):(event.shiftKey?64:16),value=horizontal?row.sizes[column]:row.height,minimum=Number(handle.getAttribute('aria-valuemin')),maximum=Number(handle.getAttribute('aria-valuemax'));
  const next=event.key==='Home'?minimum:event.key==='End'?maximum:value+(event.key===backwards?-step:step);
  start={sizes:[...row.sizes],height:row.height,width:Math.max(1,workspaceElement.clientWidth-9*(row.panels.length-1))};change(horizontal?(next-value)*start.width/100:next-value);start=null;
 };
 handle.ondblclick=()=>{
  if(!layoutEditing||layoutSaving)return;
  if(horizontal){const average=(row.sizes[column]+row.sizes[column+1])/2;row.sizes[column]=average;row.sizes[column+1]=average;}else row.height=workspaceDefaults.top_height;
  workspaceDirty=true;applyWorkspaceLayout();
 };
 handle.title='Drag to resize. Arrow keys adjust; double-click resets.';
}
const pageScrollFields=['left','right'].map(side=>{
 const suffix=side==='left'?'-left':'';
 return {side,widthKey:side==='left'?'page_scroll_left_width':'page_scroll_width',inputId:side==='left'?'page-scroll-left-width':'page-scroll-width',field:document.getElementById('page-scroll-field'+suffix),track:document.getElementById('page-scroll-track'+suffix),thumb:document.getElementById('page-scroll-thumb'+suffix),resize:document.getElementById('page-scroll-resize'+suffix),drag:null,widthDrag:null};
});
function scrollSideActive(side){return workspaceSettings.page_scroll_enabled&&(workspaceSettings.page_scroll_side==='both'||workspaceSettings.page_scroll_side===side);}
function renderScrollOptions(){
 document.getElementById('page-scroll-enabled').checked=workspaceSettings.page_scroll_enabled;
 const side=document.getElementById('page-scroll-side');side.value=workspaceSettings.page_scroll_side;side.disabled=!workspaceSettings.page_scroll_enabled;
 for(const strip of pageScrollFields){
  const input=document.getElementById(strip.inputId);input.value=workspaceSettings[strip.widthKey];input.disabled=!scrollSideActive(strip.side);
  document.getElementById('page-scroll-'+strip.side+'-width-label').classList.toggle('hidden',workspaceSettings.page_scroll_side!=='both'&&workspaceSettings.page_scroll_side!==strip.side);
 }
}
function applyPageScrollStrip(){
 const active=pageScrollFields.filter(strip=>scrollSideActive(strip.side));
 const budget=Math.max(24*active.length,document.documentElement.clientWidth-320),desired=active.reduce((sum,strip)=>sum+workspaceSettings[strip.widthKey],0),extra=desired-24*active.length;
 for(const strip of pageScrollFields){
  const visible=active.includes(strip),wanted=workspaceSettings[strip.widthKey];
  const width=desired>budget&&extra>0?24+(wanted-24)*(budget-24*active.length)/extra:wanted;
  document.body.classList.toggle('page-scroll-'+strip.side,visible);strip.field.classList.toggle('hidden',!visible);
  document.documentElement.style.setProperty(strip.side==='left'?'--page-scroll-left-width':'--page-scroll-width',width+'px');
  strip.resize.tabIndex=visible&&layoutEditing?0:-1;strip.resize.setAttribute('aria-disabled',String(!visible||!layoutEditing));
  strip.resize.setAttribute('aria-valuemin','24');strip.resize.setAttribute('aria-valuemax','240');strip.resize.setAttribute('aria-valuenow',wanted);
 }
 requestAnimationFrame(updatePageScrollStrip);
}
function updatePageScrollStrip(){
 const maximum=Math.max(0,document.documentElement.scrollHeight-window.innerHeight);
 for(const strip of pageScrollFields){
  if(!scrollSideActive(strip.side))continue;
  const track=strip.track.clientHeight,size=Math.min(track,Math.max(24,track*window.innerHeight/Math.max(window.innerHeight,document.documentElement.scrollHeight)));
  strip.thumb.style.height=size+'px';strip.thumb.style.top=(maximum?(track-size)*window.scrollY/maximum:0)+'px';
  strip.track.setAttribute('aria-valuemin','0');strip.track.setAttribute('aria-valuemax',Math.round(maximum));strip.track.setAttribute('aria-valuenow',Math.round(window.scrollY));strip.track.setAttribute('aria-disabled',String(!maximum));
  strip.track.setAttribute('aria-valuetext',Math.round(window.scrollY/Math.max(1,maximum)*100)+' percent');
 }
}
document.getElementById('page-scroll-enabled').onchange=event=>{workspaceSettings.page_scroll_enabled=event.target.checked;workspaceDirty=true;renderScrollOptions();applyWorkspaceLayout();};
document.getElementById('page-scroll-side').onchange=event=>{workspaceSettings.page_scroll_side=event.target.value;workspaceDirty=true;renderScrollOptions();applyWorkspaceLayout();};
for(const strip of pageScrollFields){
 const input=document.getElementById(strip.inputId);
 input.onchange=()=>{
  const width=Number(input.value);if(!Number.isFinite(width)||width<24||width>240){input.value=workspaceSettings[strip.widthKey];toast('Enter a scroll strip width between 24 and 240 pixels.',true);return;}
  workspaceSettings[strip.widthKey]=width;workspaceDirty=true;applyWorkspaceLayout();
 };
 input.onkeydown=event=>{if(event.key==='Enter'){event.preventDefault();input.blur();}};
 strip.field.addEventListener('wheel',event=>{
  if(event.ctrlKey)return;event.preventDefault();const scale=event.deltaMode===1?16:event.deltaMode===2?window.innerHeight:1;window.scrollBy(0,event.deltaY*scale);
 },{passive:false});
 function scrollAt(clientY){
  const box=strip.track.getBoundingClientRect(),travel=box.height-strip.thumb.offsetHeight,maximum=document.documentElement.scrollHeight-window.innerHeight;
  if(travel>0)window.scrollTo(0,clampWorkspace((clientY-box.top-strip.drag.offset)/travel,0,1)*maximum);
 }
 strip.track.onpointerdown=event=>{
  if(event.button!==0||strip.drag)return;event.preventDefault();strip.track.focus();strip.track.setPointerCapture(event.pointerId);
  const thumb=strip.thumb.getBoundingClientRect();strip.drag={pointer:event.pointerId,offset:event.target===strip.thumb?event.clientY-thumb.top:thumb.height/2};scrollAt(event.clientY);
 };
 strip.track.onpointermove=event=>{if(strip.drag?.pointer===event.pointerId)scrollAt(event.clientY);};
 const finish=event=>{if(strip.drag?.pointer===event.pointerId)strip.drag=null;};
 strip.track.onpointerup=finish;strip.track.onpointercancel=finish;strip.track.onlostpointercapture=finish;
 strip.track.onkeydown=event=>{
  const maximum=document.documentElement.scrollHeight-window.innerHeight,delta={ArrowUp:-64,ArrowDown:64,PageUp:-window.innerHeight*.9,PageDown:window.innerHeight*.9};
  if(event.key==='Home'||event.key==='End'){event.preventDefault();window.scrollTo(0,event.key==='Home'?0:maximum);}
  else if(event.key in delta){event.preventDefault();window.scrollBy(0,delta[event.key]);}
 };
 function changeWidth(width){
  workspaceSettings[strip.widthKey]=Math.round(clampWorkspace(width,24,240));input.value=workspaceSettings[strip.widthKey];workspaceDirty=true;applyWorkspaceLayout();
 }
 strip.resize.title='Resize the '+strip.side+' page-scroll strip while Edit layout is active.';
 strip.resize.onpointerdown=event=>{
  if(!layoutEditing||layoutSaving||event.button!==0)return;
  event.preventDefault();strip.resize.focus();strip.resize.setPointerCapture(event.pointerId);strip.widthDrag={pointer:event.pointerId,x:event.clientX,width:workspaceSettings[strip.widthKey]};
  document.body.classList.add('resizing','resizing-columns');
 };
 strip.resize.onpointermove=event=>{if(strip.widthDrag?.pointer===event.pointerId)changeWidth(strip.widthDrag.width+(event.clientX-strip.widthDrag.x)*(strip.side==='left'?1:-1));};
 const finishWidth=event=>{if(strip.widthDrag?.pointer===event.pointerId){strip.widthDrag=null;document.body.classList.remove('resizing','resizing-columns');}};
 strip.resize.onpointerup=finishWidth;strip.resize.onpointercancel=finishWidth;strip.resize.onlostpointercapture=finishWidth;
 strip.resize.onkeydown=event=>{
  if(!layoutEditing||layoutSaving||!['Home','End','ArrowLeft','ArrowRight'].includes(event.key))return;
  event.preventDefault();const delta=(event.key==='ArrowRight'?1:-1)*(strip.side==='left'?1:-1)*(event.shiftKey?16:4);
  changeWidth(event.key==='Home'?24:event.key==='End'?240:workspaceSettings[strip.widthKey]+delta);
 };
}
window.addEventListener('scroll',updatePageScrollStrip,{passive:true});
new ResizeObserver(updatePageScrollStrip).observe(document.body);

renderWorkspaceRows();window.addEventListener('resize',applyWorkspaceLayout);

// Two-pixel indicators remain the same size in Chromium and Firefox.
for(const frame of document.querySelectorAll('.scroll-frame')){
 const content=frame.querySelector('.panel-scroll'),vertical=document.createElement('div'),horizontal=document.createElement('div');
 vertical.className='scroll-indicator';horizontal.className='scroll-indicator horizontal';
 for(const bar of [vertical,horizontal]){
  bar.setAttribute('aria-hidden','true');
  const thumb=document.createElement('span');
  bar.append(thumb);frame.append(bar);
  const isY=bar===vertical,axis=isY?'clientY':'clientX';
  const origin=isY?'top':'left',length=isY?'height':'width';
  let drag=null;
  function move(event){
   if(!drag||drag.id!==event.pointerId)return;
   // Use screen rectangles for both the pointer and travel, including CSS scale.
   const track=bar.getBoundingClientRect();
   const travel=track[length]-thumb.getBoundingClientRect()[length];
   if(travel<=0)return;
   const fraction=clampWorkspace((event[axis]-track[origin]-drag.offset)/travel,0,1);
   if(isY)content.scrollTop=fraction*(content.scrollHeight-content.clientHeight);
   else content.scrollLeft=fraction*(content.scrollWidth-content.clientWidth);
  }
  bar.onpointerdown=event=>{
   if(event.button!==0||drag)return;
   event.preventDefault();
   const box=thumb.getBoundingClientRect();
   drag={id:event.pointerId,offset:event.target===thumb?event[axis]-box[origin]:box[length]/2};
   bar.setPointerCapture(event.pointerId);
   if(event.target!==thumb)move(event);
  };
  bar.onpointermove=move;
  bar.onpointerup=bar.onpointercancel=bar.onlostpointercapture=event=>{
   if(drag&&event.pointerId===drag.id)drag=null;
  };
 }
 let queued=false;
 function update(){
  queued=false;
  for(const [bar,client,extent,position,length,offset] of [
   [vertical,content.clientHeight,content.scrollHeight,content.scrollTop,'height','top'],
   [horizontal,content.clientWidth,content.scrollWidth,content.scrollLeft,'width','left']]){
   bar.classList.toggle('hidden',extent<=client+1||!client);
   const track=Math.max(0,client-4),size=Math.min(track,Math.max(18,track*client/Math.max(1,extent)));
   bar.firstChild.style[length]=size+'px';bar.firstChild.style[offset]=((track-size)*position/Math.max(1,extent-client))+'px';
  }
 }
 function schedule(){if(!queued){queued=true;requestAnimationFrame(update);}}
 content.addEventListener('scroll',schedule,{passive:true});
 new ResizeObserver(schedule).observe(content);
 new MutationObserver(schedule).observe(content,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['class','open','hidden']});
 schedule();
}
