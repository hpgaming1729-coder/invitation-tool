// Usage: node lock.js <card.json> <login.txt> <card.bin>
// login.txt has two lines: "Username: ..." and "Password: ...". Never commit it.
const fs=require('fs'),c=require('crypto');
const [,,src,login,out]=process.argv,t=fs.readFileSync(login,'utf8');
const get=k=>{const m=t.match(new RegExp('^'+k+':[ \\t]*(.+?)[ \\t]*\\r?$','m'));if(!m)throw Error(k+' missing');return m[1]};
const salt=c.randomBytes(16),iv=c.randomBytes(12);
const key=c.pbkdf2Sync(get('Username').toLowerCase()+'\n'+get('Password'),salt,600000,32,'sha256');
const a=c.createCipheriv('aes-256-gcm',key,iv);
fs.writeFileSync(out,Buffer.concat([salt,iv,a.update(fs.readFileSync(src)),a.final(),a.getAuthTag()]));
