const test=require('node:test'),assert=require('node:assert/strict');
const backup=require('../shared/web/backup.js'), config=require('../shared/web/config.js');
test('envelopes preserve data and refuse another app',()=>{
 const raw=backup.encode('one',{favorites:['money']});assert.deepEqual(backup.decode(raw,'one',x=>x),{favorites:['money']});assert.throws(()=>backup.decode(raw,'two',x=>x));
});
test('dangerous keys and invalid numbers are rejected',()=>{
 assert.throws(()=>backup.decode('{"app":"one","schemaVersion":1,"state":{"__proto__":{}}}','one',x=>x));assert.throws(()=>backup.encode('one',{n:Infinity}));
});
test('invalid remote config keeps valid cached settings',async()=>{
 const fallback={schemaVersion:1,configVersion:1,title:'Default'},saved={...fallback,configVersion:2,title:'Saved'};
 let writes=0;const storage={getItem:()=>JSON.stringify(saved),setItem:()=>writes++};
 const value=await config.load('url',{app:'test',fallback,validate:x=>{if(typeof x.title!=='string')throw Error();return x},storage,fetcher:async()=>({ok:true,text:async()=>JSON.stringify({...fallback,configVersion:3,title:12})})});
 assert.deepEqual(value,saved);assert.equal(writes,0);
});
test('older config cannot roll back current settings',async()=>{
 const saved={schemaVersion:1,configVersion:2,title:'Saved'};
 const result=await config.load('url',{app:'test',fallback:saved,validate:x=>x,storage:{getItem:()=>null,setItem:()=>assert.fail()},fetcher:async()=>({ok:true,text:async()=>JSON.stringify({...saved,configVersion:1})})});assert.deepEqual(result,saved);
});
