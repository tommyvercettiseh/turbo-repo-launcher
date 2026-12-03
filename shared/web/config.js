/* Validated configuration with per-app cache and a bundled fallback. */
(function(root){
  'use strict';
  async function load(url,{app,fallback,validate,storage,fetcher=globalThis.fetch}={}){
    if(storage===undefined)try{storage=globalThis.localStorage}catch{storage=null}
    const key=`turbo-config:${app}`;
    let previous=fallback;
    function checked(value){
      if(!value || value.schemaVersion!==1 || !Number.isInteger(value.configVersion) || value.configVersion<1)throw new Error('Ongeldige configuratieversie');
      return validate(value);
    }
    try{const saved=storage?.getItem(key);if(saved)previous=checked(JSON.parse(saved));}catch{}
    try{
      const response=await fetcher(url,{cache:'no-store',signal:AbortSignal.timeout(8000)});
      if(!response.ok)throw new Error('Configuratie niet bereikbaar');
      const text=await response.text();if(text.length>65536)throw new Error('Configuratie te groot');
      const next=checked(JSON.parse(text));
      if(next.configVersion<previous.configVersion)throw new Error('Oudere configuratie');
      try{storage?.setItem(key,JSON.stringify(next));}catch{}
      return next;
    }catch{return previous;}
  }
  const api={load};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TurboConfig=api;
})(globalThis);
