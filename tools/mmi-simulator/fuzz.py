import asyncio, json
from playwright.async_api import async_playwright
names=json.load(open('typenames.json'))
JS = r"""
async (names) => {
  const out = {}; let req = null;
  window.webpackJsonp.push([['__fz'], {'__fz_mod': function(m,e,r){ req = r; }}, [['__fz_mod']]]);
  const S = req('yGhc').SerializerHelper;
  const setPath=(o,path,val)=>{const p=path.split('.');let c=o;for(let i=0;i<p.length-1;i++){const k=p[i];if(c[k]==null||typeof c[k]!=='object')c[k]={};c=c[k];}c[p[p.length-1]]=val;};
  const getPath=(o,path)=>path.split('.').reduce((c,k)=>c==null?undefined:c[k],o);
  const defFor=(t)=>({string:'x',number:0,boolean:false,array:[],object:{},integer:0}[t]);
  const fill=(name)=>{
    let ser; try{ser=S.getTypeSerializer(name);}catch(e){return {__err:'no serializer'};}
    const obj={};
    for(let i=0;i<300;i++){
      try{ ser.deserialize(obj,undefined); return obj; }
      catch(e){
        const msg=String(e.message||e);
        let m=msg.match(/Expected type '(\w+)' but got '(\w+)' for property '([^']*)'/);
        if(m){ const v=defFor(m[1]); if(v===undefined) return {__err:msg}; setPath(obj,m[3].replace(/^\.+/,''),JSON.parse(JSON.stringify(v))); continue; }
        m=msg.match(/Object is undefined for property '([^']*)'/);
        if(m){ const full=m[1]; let done=false;
          for(let k=full.length-1;k>0;k--){ const ch=full[k];
            if(ch>='A'&&ch<='Z'){ const path=full.slice(0,k); if(/^[a-z][A-Za-z0-9_.]*$/.test(path)&&getPath(obj,path)===undefined){ setPath(obj,path,{}); done=true; break; } } }
          if(!done) return {__err:msg}; continue; }
        return {__err:msg};
      }
    }
    return {__err:'too many iterations'};
  };
  for(const n of names){ out[n.replace(/Serializer$/,'')]=fill(n); }
  return out;
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':1920,'height':720})
        await pg.goto('http://localhost:8765/#/main', wait_until='load')
        await pg.wait_for_timeout(25000)
        res=await pg.evaluate(JS, names)
        json.dump(res, open('minimal_bodies.json','w'))
        print('total',len(res),'ok',sum(1 for v in res.values() if '__err' not in v))
        await b.close()
asyncio.run(main())
