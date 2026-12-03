/* Shared backup envelope. App-specific validation runs before any state is replaced. */
(function(root){
  'use strict';
  const LIMIT=1024*1024, forbidden=new Set(['__proto__','prototype','constructor']);
  function inspect(value, depth=0){
    if(depth>30)throw new Error('Back-up bevat te veel niveaus.');
    if(value===null || typeof value==='string' || typeof value==='boolean')return;
    if(typeof value==='number' && Number.isFinite(value))return;
    if(typeof value!=='object')throw new Error('Ongeldige back-upwaarde.');
    for(const key of Object.keys(value)){
      if(forbidden.has(key))throw new Error('Ongeldige back-upsleutel.');
      inspect(value[key],depth+1);
    }
  }
  function encode(app,state){
    inspect(state);
    const text=JSON.stringify({app,schemaVersion:1,exportedAt:new Date().toISOString(),state},null,2);
    if(new TextEncoder().encode(text).length>LIMIT)throw new Error('Back-up is te groot.');
    return text;
  }
  function decode(text,app,validate){
    if(typeof text!=='string' || text.length>LIMIT || new TextEncoder().encode(text).length>LIMIT)throw new Error('Back-up is te groot.');
    const data=JSON.parse(text);inspect(data);
    if(!data || data.app!==app || data.schemaVersion!==1)throw new Error('Deze back-up wordt niet ondersteund.');
    return validate(data.state);
  }
  function download(text,name){
    const url=URL.createObjectURL(new Blob([text],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  const api={encode,decode,download};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TurboBackup=api;
})(globalThis);
