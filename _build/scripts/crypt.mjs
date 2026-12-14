import fs from 'fs';
const C=(await import('./node_modules/staticrypt/lib/cryptoEngine.js')).default; const D=(await import('./node_modules/staticrypt/lib/codec.js')).default.init(C);
const [mode,src,plain,dest]=process.argv.slice(2); const PW=process.env.SITE_PW; if(!PW){console.error('set SITE_PW');process.exit(1)}
const s=fs.readFileSync(src,'utf8'); const m=s.match(/staticryptConfig = (\{.*?\});/s); const cfg=JSON.parse(m[1]); const salt=cfg.staticryptSaltUniqueVariableName;
if(mode==='d'){const r=await D.decode(cfg.staticryptEncryptedMsgUniqueVariableName,await C.hashPassword(PW,salt),salt);fs.writeFileSync(plain,r.decoded);console.log('decoded',r.success)}
else{cfg.staticryptEncryptedMsgUniqueVariableName=await D.encode(fs.readFileSync(plain,'utf8'),PW,salt);const out=s.replace(m[1],JSON.stringify(cfg));fs.writeFileSync(dest,out);
 const c2=JSON.parse(out.match(/staticryptConfig = (\{.*?\});/s)[1]);const r=await D.decode(c2.staticryptEncryptedMsgUniqueVariableName,await C.hashPassword(PW,salt),salt);console.log('roundtrip',r.success&&r.decoded===fs.readFileSync(plain,'utf8'))}
