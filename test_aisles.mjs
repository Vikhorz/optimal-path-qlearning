import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const html=readFileSync('index.html','utf8');
const data=JSON.parse(html.split('const data=')[1].split(';')[0]);
const code=readFileSync('aisles.js','utf8');
assert.ok(html.replaceAll('\r','').includes(code.replaceAll('\r','')));
const {aisleHop,along,approach,nodes}=runInNewContext(code+'\n;({aisleHop,along,approach,nodes})');
let cases=0;
for(const [from,edges] of Object.entries(data.cost)){
 for(const to of Object.keys(edges)){
  const u=Number(from),v=Number(to);
  for(const depart of [true,false])for(const park of [true,false]){
   const hop=aisleHop(u,v,depart,park);
   const id=[u,v,depart,park].join('/');
   assert.ok(hop.total>0,id);
   assert.deepEqual(hop.line[0],depart?nodes[u]:approach(u),id);
   assert.deepEqual(hop.line.at(-1),park?nodes[v]:approach(v),id);
   for(let i=0;i<=200;i++){
    const {line,heading}=along(hop,i/200);
    const [x,y]=line.at(-1);
    assert.ok([x,y,heading].every(Number.isFinite),id);
    if(Math.abs(y)>7)continue;
    assert.ok(Math.abs(Math.abs(x)-6.4)>.3,id+' divider');
    for(let n=8;n<=27;n++){
     if((n===u&&depart)||(n===v&&park))continue;
     const [a,b]=nodes[n];
     assert.ok(Math.abs(x-a)>2.25||Math.abs(y-b)>1.39,id+' crosses bay '+n);
    }
   }
   cases++;
  }
 }
}
console.log(cases+' aisle transitions checked, including start and destination variants.');
