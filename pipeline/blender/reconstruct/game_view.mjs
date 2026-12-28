// Photograph the buildings inside the running game from each reference photograph's solved camera. node game_view.mjs [base url] [photo,...]
import {createRequire} from 'module'
import {fileURLToPath} from 'url'
import path from 'path'
import fs from 'fs'
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..'),{chromium}=createRequire(root+'/')('@playwright/test')
const run=root+'/runs/kasaragod/reconstruction/',base=process.argv[2]||'http://127.0.0.1:8194',only=process.argv[3]?.split(',');fs.mkdirSync(run+'game',{recursive:true})
const C=JSON.parse(fs.readFileSync(run+'cameras.json')),sites=path.dirname(fileURLToPath(import.meta.url))+'/sites/',at={malabar:[12.50462,74.99338],krishna:[12.50516,74.99368],outfit:[12.504,74.99305],bismi:[12.50315,74.9927],sbi:[12.50483,74.99352],cycle:[12.50534,74.99382],reflex:[12.50612,74.99425]}
for(const n of fs.readdirSync(sites))if(at[n]&&fs.existsSync(sites+n+'/cameras.json'))C[n]=JSON.parse(fs.readFileSync(sites+n+'/cameras.json'))
const jobs=Object.entries(C).flatMap(([s,v])=>Object.entries(v.photos).map(([k,p])=>[s.replace('1',''),k,p.camera])).filter(j=>!only||only.includes(j[1]))
const b=await chromium.launch({headless:true,channel:'chrome',args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']})
await Promise.all([0,1,2].map(async()=>{while(jobs.length){const [name,k,cam]=jobs.shift(),p=await b.newPage({viewport:{width:1211,height:908}}),e=[]
  p.on('pageerror',x=>e.push(x.message));p.on('console',m=>m.type()==='error'&&e.push(m.text().slice(0,300)));let i={}
  try{await p.goto(`${base}/roam.html?lat=${at[name][0]}&lon=${at[name][1]}&bearing=0&day=1&clear=1`);await p.waitForFunction(()=>window.__ROAM_DEBUG__?.ready,null,{timeout:45000})
    await p.waitForFunction(([n,c])=>__ROAM_DEBUG__.setPhotoCamera(n,c),[name,cam],{timeout:20000});await p.addStyleTag({content:'body *:not(canvas){visibility:hidden!important} canvas{visibility:hidden} canvas[style*="width: 1211px"],#view{visibility:visible!important}'})
    await p.waitForTimeout(5000);i=await p.evaluate(()=>__ROAM_DEBUG__.getState().info)}catch(x){e.push(x.message.slice(0,300))}
  await p.screenshot({path:run+`game/${k}.png`});console.log(k,'errors',e.slice(0,3),'triangles',i.triangles,'draws',i.drawCalls);await p.close()}}))
await b.close()
