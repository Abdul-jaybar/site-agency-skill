// Check each lead on Google Maps: website button, rating, review count.
// Usage: node maps_check.js in.csv out.csv [limit]   (in.csv needs columns #,business,address,phone)
// Needs Playwright (npm install playwright && npx playwright install chromium).
// For small, hand-picked lists only: it stops after 25 leads per run. Google's terms bar mass downloads
// and bulk feeds of Maps content, so read them first, and check by hand if in doubt.
const {chromium}=require('playwright');const fs=require('fs');
function parse(t){const rows=[];let r=[],f='',q=false;for(let i=0;i<t.length;i++){const c=t[i];
 if(q){if(c=='"'){if(t[i+1]=='"'){f+='"';i++}else q=false}else f+=c}
 else if(c=='"')q=true;else if(c==','){r.push(f);f=''}else if(c=='\n'){r.push(f);rows.push(r);r=[];f=''}else if(c!='\r')f+=c}
 if(f||r.length){r.push(f);rows.push(r)}return rows}
const SOCIAL=/facebook\.com|instagram\.com|linktr\.ee|dashbooking\.com|bellebooking\.com|fresha\.com|booksy\.com|vagaro\.com|squ\.re|square\.site\/book|google\.com|yelp\.|yellowpages\./i;
const esc=v=>/[",\n]/.test(v)?'"'+String(v).replace(/"/g,'""')+'"':String(v);
(async()=>{const [inp,out,lim]=process.argv.slice(2);if(!inp||!out){console.log('Usage: node maps_check.js in.csv out.csv [limit]');process.exit(1)}
 const LIMIT=Math.min(Number(lim)||25,25);const rows=parse(fs.readFileSync(inp,'utf8'));const h=rows[0];
 const ix=n=>h.indexOf(n);const done=new Set();
 if(fs.existsSync(out)){for(const r of parse(fs.readFileSync(out,'utf8')).slice(1))done.add(r[0])}
 else fs.writeFileSync(out,['#','business','phone','maps_name','website','rating','reviews','category','maps_address','status'].join(',')+'\n');
 let b,p,n=0,fails=0;
 const open=async()=>{if(b)await b.close().catch(()=>{});b=await chromium.launch(process.env.HTTPS_PROXY?{proxy:{server:process.env.HTTPS_PROXY}}:{});p=await b.newPage({locale:'en-US'})};
 await open();
 for(const r of rows.slice(1)){if(!r[ix('business')]||done.has(r[ix('#')]))continue;
  if(n++>=LIMIT){console.log('Stopped after '+LIMIT+' leads. Run it again later for the rest.');break}
  const q=`${r[ix('business')]} ${r[ix('address')]}`;let name='',site='',rating='',rev='',cat='',addr='',status='';
  try{await p.goto('https://www.google.com/maps/search/'+encodeURIComponent(q),{waitUntil:'domcontentloaded',timeout:30000});
   await p.waitForTimeout(4000);
   if(!(await p.$('h1.DUwDvf'))){const first=await p.$('a.hfpxzc');if(first){await first.click();await p.waitForTimeout(3500)}}
   name=(await p.$eval('h1.DUwDvf',e=>e.textContent).catch(()=>''))||'';
   site=(await p.$$eval('a[data-item-id="authority"]',a=>a.map(x=>x.href).join(' ')))||'';
   await p.waitForSelector('div.F7nice',{timeout:2500}).catch(()=>{});
   const st=await p.$eval('div.F7nice',e=>e.innerText).catch(()=>'');const r1=st.match(/^\s*([\d.]+)/);if(r1)rating=r1[1];const m=st.match(/([\d.]+)[\s\S]*?\(([\d,]+)\)/);
   cat=await p.$eval('button.DkEaL',e=>e.textContent).catch(()=>'');
   addr=await p.$eval('button[data-item-id="address"]',e=>(e.getAttribute('aria-label')||'').replace(/^Address:\s*/,'').trim()).catch(()=>'');
   if(m){rating=m[1];rev=m[2].replace(/,/g,'')}
   // no address on Maps = service-area business, usually run from home
   status=!name?'not found':site&&!SOCIAL.test(site)?'HAS WEBSITE':!addr?'no storefront':site?'social/booking only':'no website';
   if(/permanently closed/i.test(await p.content()))status='closed';
    fails=0;}catch(e){console.log(r[ix('#')],'error, will retry next run:',e.message.split('\n')[0]);if(++fails>=5){console.log('5 errors in a row, stopping');break}await open();continue}
  fs.appendFileSync(out,[r[ix('#')],r[ix('business')],r[ix('phone')],name,site,rating,rev,cat,addr,status].map(esc).join(',')+'\n');
  console.log(r[ix('#')],r[ix('business')],'->',status,rating,rev);
 }await b.close()})();
