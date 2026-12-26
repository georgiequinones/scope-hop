const H={Authorization:'Bearer LAB-FAKE',Cookie:'sid=LAB-FAKE','X-Api-Key':'LAB-FAKE','X-Lab-Client':'node-fetch'};
for (const [m,p] of [['GET','/login'],['POST','/api/session']]) { const r = await fetch('http://127.0.0.1:18001'+p,{method:m,headers:H,body:m==='POST'?'u=lab':undefined}); console.log(m, r.url, r.status); }
