import fs from 'fs';
// usage: node drive.mjs <json steps>   steps: {tap:[x,y]} {wait:ms} {eval:"js"} {shot:"file"} {save:"file.png", expr:"js returning dataURL"}
const [t]=await (await fetch('http://localhost:9222/json')).json();
const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;
const send=(m,p={})=>new Promise(r=>{const i=++id;const h=e=>{const d=JSON.parse(e.data);if(d.id===i){ws.removeEventListener('message',h);r(d)}};ws.addEventListener('message',h);ws.send(JSON.stringify({id:i,method:m,params:p}))});
await new Promise(r=>ws.onopen=r);
for(const s of JSON.parse(process.argv[2])){
 if(s.tap){const [x,y]=s.tap;for(const type of ['mousePressed','mouseReleased'])await send('Input.dispatchMouseEvent',{type,x,y,button:'left',clickCount:1});}
 if(s.wait)await new Promise(r=>setTimeout(r,s.wait));
 if(s.eval){const r=await send('Runtime.evaluate',{expression:s.eval,awaitPromise:true,returnByValue:true});console.log(JSON.stringify(r.result.result.value??r.result.exceptionDetails?.exception?.description??r.result).slice(0,500))}
 if(s.save){const r=await send('Runtime.evaluate',{expression:s.expr,awaitPromise:true,returnByValue:true});const v=r.result.result.value;if(!v){console.log('ERR',JSON.stringify(r.result).slice(0,400))}else fs.writeFileSync(s.save,Buffer.from(v.split(',')[1],'base64'))}
 if(s.shot){const r=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(s.shot,Buffer.from(r.result.data,'base64'))}
}
process.exit(0)
