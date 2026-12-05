// Holds iPhone emulation on the promo Brave tab for as long as it runs.
const [t]=await (await fetch('http://localhost:9222/json')).json();
const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;
const send=(m,p={})=>ws.send(JSON.stringify({id:++id,method:m,params:p}));
ws.onopen=()=>{send('Emulation.setDeviceMetricsOverride',{width:393,height:852,deviceScaleFactor:2,mobile:true});
send('Emulation.setUserAgentOverride',{userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'});
send('Emulation.setTouchEmulationEnabled',{enabled:true});console.log('emulating')};
ws.onclose=()=>process.exit(0);
