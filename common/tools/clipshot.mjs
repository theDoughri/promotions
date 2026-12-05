import fs from 'fs';
const [t]=await (await fetch('http://localhost:9222/json')).json();
const ws=new WebSocket(t.webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id===1){fs.writeFileSync(process.argv[2],Buffer.from(d.result.data,'base64'));process.exit(0)}};
ws.send(JSON.stringify({id:1,method:'Page.captureScreenshot',params:{format:'png',clip:{x:0,y:0,width:393,height:852,scale:3}}}));
