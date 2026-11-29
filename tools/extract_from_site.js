// One-off migration helper: dumps the sample data embedded in the old site into JSON.
// Usage: node tools/extract_from_site.js <old-repo-dir> > extracted.json
const fs=require('fs'), vm=require('vm'), path=require('path');
const dir=process.argv[2];
const html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const ctx={}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(dir,'people-data.js'),'utf8').replace(/^var PEOPLE/m,'PEOPLE'),ctx);
const start=html.indexOf('<script src="people-data.js"></script>');
const body=html.slice(start);
function grab(name){
  const m=new RegExp('^var '+name+'\\s*=','m').exec(body);
  if(!m) throw new Error('missing '+name);
  const next=/\n(?:var |function |\/\*)/.exec(body.slice(m.index+m[0].length));
  const end=m.index+m[0].length+(next?next.index:body.length);
  return body.slice(m.index,end);
}
for (const n of ['EXTERNAL','POS','EDGES','BIOS','LINKS','PH','FOC']) vm.runInContext(grab(n).replace(/^var /,''),ctx);
const out={}; for (const k of ['PEOPLE','EXTERNAL','POS','EDGES','BIOS','LINKS','PH','FOC']) out[k]=ctx[k];
process.stdout.write(JSON.stringify(out));
