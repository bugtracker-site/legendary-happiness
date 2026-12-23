const {chromium}=require("playwright");
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),{pathToFileURL}=require("node:url");
const root=JSON.parse(fs.readFileSync("graph.json")),fixture=JSON.parse(fs.readFileSync("tests/layout_graph.json"));
const dir="evidence/screens";fs.mkdirSync(dir,{recursive:true});
const shot=async(p,n)=>{await p.screenshot({path:dir+"/"+n+".png"});console.log("SCREEN",n+".png");};
const node=(p,n)=>p.locator('[data-id="node:'+n+'"]');
const crumb=(p,parts)=>p.locator("#crumb").getByText(parts.join(" / "),{exact:true});
function expected(g,parts){let c={nodes:g.nodes,inputs:g.root.inputs,exports:g.root.outputs};for(const k of parts)c=g.composites[c.nodes[k].use];return c;}
async function checkLevel(p,g,parts){
 const c=expected(g,parts),ids=[...Object.keys(c.inputs).map(x=>"in:"+x),...Object.keys(c.nodes).map(x=>"node:"+x),...Object.keys(c.exports).map(x=>"out:"+x)].sort();
 const edges=[];for(const [n,v] of Object.entries(c.nodes))for(const [port,src] of Object.entries(v.inputs)){const [a,b]=src.split(".");edges.push([a==="root"?"in:"+b+"."+b:"node:"+src,"node:"+n+"."+port]);}
 for(const [k,src] of Object.entries(c.exports)){const [a,b]=src.split(".");edges.push([a==="root"?"in:"+b+"."+b:"node:"+src,"out:"+k+"."+k]);}
 const data=await p.evaluate(()=>({boxes:[...document.querySelectorAll(".box")].map(e=>({id:e.dataset.id,kind:e.dataset.kind,x:e.offsetLeft,y:e.offsetTop,w:e.offsetWidth,h:e.offsetHeight,status:e.dataset.status})),edges:[...document.querySelectorAll(".edge")].map(e=>[e.dataset.from,e.dataset.to]),arrows:[...document.querySelectorAll(".edge")].every(e=>e.getAttribute("marker-end")==="url(#arrow)"),viewport:[innerWidth,innerHeight],touch:navigator.maxTouchPoints}));
 assert.deepEqual(data.viewport,[390,844]);assert.ok(data.touch>0);assert.deepEqual(data.boxes.map(x=>x.id).sort(),ids);assert.deepEqual(data.edges.sort(),edges.sort());assert.ok(data.arrows);
 for(let i=0;i<data.boxes.length;i++){const a=data.boxes[i];if(a.kind==="node")assert.ok(a.w>=44&&a.h>=44);for(let j=i+1;j<data.boxes.length;j++){const b=data.boxes[j];assert.ok(a.x+a.w<=b.x||b.x+b.w<=a.x||a.y+a.h<=b.y||b.y+b.h<=a.y,"overlap "+a.id+" "+b.id);}}
 assert.equal(await p.locator("#crumb").textContent(),["root",...parts].join(" / "));
 console.log("LEVEL",["root",...parts].join("/"),"boxes",ids.length,"edges",edges.length,"no overlap");
 return data;
}
async function enter(p,name){await node(p,name).tap();await p.waitForFunction(n=>document.querySelector("#crumb").textContent.endsWith(" / "+n),name);}
async function back(p){await p.locator("#back").tap();await p.waitForTimeout(80);}
async function panel(p,n){await node(p,n).tap();await p.locator("#panel[open]").waitFor();assert.ok(await p.locator("#plain").textContent());assert.equal(await p.locator("#panel details[open]").count(),0);}
async function close(p){await p.locator("#close").tap();await p.locator("#panel[open]").waitFor({state:"hidden"});}
async function inspectAll(p,g,parts=[]){const c=expected(g,parts);await checkLevel(p,g,parts);for(const [k,n] of Object.entries(c.nodes)){if(g.composites?.[n.use]){await enter(p,k);await inspectAll(p,g,[...parts,k]);await back(p);await checkLevel(p,g,parts);}}}
async function gestures(p){
 const c=await p.context().newCDPSession(p),r=await p.locator("#viewport").boundingBox(),x=Math.round(r.x+r.width/2),y=Math.round(r.y+r.height/2);
 const event=(type,pts)=>c.send("Input.dispatchTouchEvent",{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))});
 await event("touchStart",[[x-25,y],[x+25,y]]);
 await event("touchMove",[[x-75,y],[x+75,y]]);
 await event("touchEnd",[]);
 await p.waitForTimeout(100);
 const scale=Number((await p.locator("#reset").textContent()).replace("%",""));assert.ok(scale>100,"pinch did not zoom");
 await p.locator("#reset").tap();await p.locator("#viewport").evaluate(el=>el.scrollTo(0,0));
 await event("touchStart",[[x+100,y]]);
 for(let i=1;i<=6;i++){await event("touchMove",[[x+100-i*35,y]]);await p.waitForTimeout(25);}
 await event("touchEnd",[]);await p.waitForTimeout(200);
 assert.ok(await p.locator("#viewport").evaluate(el=>el.scrollLeft)>0,"swipe did not pan");
 console.log("TOUCH pinch",scale,"percent and native swipe PASS");
}
(async()=>{const b=await chromium.launch({headless:true});try{
 const context=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
 const p=await context.newPage();let errors=[];p.on("pageerror",e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.resolve("site/index.html")).href);await checkLevel(p,root,[]);
 assert.ok(await node(p,"s").getAttribute("data-status")==="pass");
 await shot(p,"01-correct-root");await gestures(p);await shot(p,"02-correct-panned");await inspectAll(p,root);
 await enter(p,"first");await checkLevel(p,root,["first"]);await shot(p,"03-compound");await enter(p,"layer");await checkLevel(p,root,["first","layer"]);await shot(p,"04-inner");
 await panel(p,"cell");assert.match(await p.locator("#panel-status").textContent(),/Pasa/);await shot(p,"05-node-panel");await p.locator("#panel summary").first().tap();assert.equal(await p.locator("#panel details[open]").count(),1);await close(p);await p.goBack();await checkLevel(p,root,["first"]);await back(p);await checkLevel(p,root,[]);
 console.log("HISTORY Android-style back and button PASS");
 await p.goto(pathToFileURL(path.resolve("site/demo.html")).href);await inspectAll(p,root);assert.equal(await node(p,"s").getAttribute("data-status"),"fail");await shot(p,"06-demo-root");await panel(p,"s");assert.match(await p.locator("#witness").textContent(),/n = 2/);assert.match(await p.locator("#witness").textContent(),/a = 2.*b = 0/);assert.match(await p.locator("#witness").textContent(),/a - b <= 1/);await shot(p,"07-demo-counterexample");await close(p);
 await p.goto(pathToFileURL(path.resolve("layout-test/fixture.html")).href);await inspectAll(p,fixture);
 assert.equal(await node(p,"west").getAttribute("data-status"),"fail");assert.equal(await node(p,"east").getAttribute("data-status"),"unknown");await shot(p,"08-fixture-root");await enter(p,"west");assert.equal(await node(p,"middle").getAttribute("data-status"),"fail");await enter(p,"middle");assert.equal(await node(p,"deep").getAttribute("data-status"),"fail");await enter(p,"deep");assert.equal(await node(p,"leaf_01").getAttribute("data-status"),"fail");assert.equal(await node(p,"leaf_02").getAttribute("data-status"),"unknown");await shot(p,"09-fixture-fanout");await panel(p,"leaf_01");assert.match(await p.locator("#witness").textContent(),/a - b <= 1/);await shot(p,"10-fixture-failure");await close(p);assert.deepEqual(errors,[]);
 console.log("RESULT F4-BROWSER PASA 390x844 touch, 2 published views + 13 leaf fixture, 3 composite levels, failure propagation, exact counts, no overlapping boxes");
 }finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
