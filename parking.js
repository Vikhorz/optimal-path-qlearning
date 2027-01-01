// Orthographic scene in blueprint coordinates, with height along the z axis.
const canvas=el('lot'), ctx=canvas.getContext('2d');
/*AISLES*/
let angle=-.19, pitch=.82, drag=null, marks=[], frame=0;
function setView(on){
 lotMode=on;
 el('lotNote').hidden=!on;
 el('scene').hidden=!on;
 el('network').toggleAttribute('hidden',on);
 el('parking').setAttribute('aria-pressed',on);
 el('diagram').setAttribute('aria-pressed',!on);
 compare();
}
el('parking').onclick=()=>setView(true);
el('diagram').onclick=()=>setView(false);
function paintLot(position){
 if(!lotMode)return;
 frame=position;
 const w=canvas.clientWidth,h=canvas.clientHeight;
 if(!w||!h)return;
 const dpr=Math.min(3,window.devicePixelRatio||1);
 if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
 }
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
 const c=Math.cos(angle),s=Math.sin(angle),ca=Math.abs(c),sa=Math.abs(s);
 const scale=Math.min(w/(37*ca+26*sa),h/((37*sa+26*ca)*pitch+4.7));
 const depth=(x,y)=>s*x+c*y;
 function proj([x,y,z=0]){
  return [w/2+scale*(c*x-s*y),h*.49+scale*(depth(x,y)*pitch-z*Math.sqrt(1-pitch*pitch))];
 }
 function poly(points,color){
  ctx.beginPath();
  points.forEach((p,j)=>j?ctx.lineTo(...proj(p)):ctx.moveTo(...proj(p)));
  ctx.closePath();ctx.fillStyle=color;ctx.fill();
 }
 function rect(x,y,z,a,b,color){
  poly([[x-a/2,y-b/2,z],[x+a/2,y-b/2,z],[x+a/2,y+b/2,z],[x-a/2,y+b/2,z]],color);
 }
 function box(x,y,z,a,b,d,top,side,front){
  const u=x+Math.sign(s)*a/2,v=y+Math.sign(c)*b/2;
  poly([[u,y-b/2,z],[u,y+b/2,z],[u,y+b/2,z+d],[u,y-b/2,z+d]],side);
  poly([[x-a/2,v,z],[x+a/2,v,z],[x+a/2,v,z+d],[x-a/2,v,z+d]],front);
  rect(x,y,z+d,a,b,top);
 }
 function ellipse(x,y,z,rx,ry,color){
  ctx.fillStyle=color;ctx.beginPath();ctx.ellipse(...proj([x,y,z]),rx*scale,ry*scale,0,0,Math.PI*2);ctx.fill();
 }
 function label(x,y,z,text,bg,fg,size){
  const [px,py]=proj([x,y,z]);
  const r=Math.max(8,scale*size);
  ctx.font='bold '+Math.max(10,r*1.12)+'px Segoe UI, sans-serif';
  const a=Math.max(r,ctx.measureText(text).width/2+3);
  ctx.fillStyle='#172d4133';ctx.beginPath();ctx.roundRect(px-a,py-r+2,2*a,2*r,r*.7);ctx.fill();
  ctx.fillStyle=bg;ctx.beginPath();ctx.roundRect(px-a,py-r,2*a,2*r,r*.7);ctx.fill();
  ctx.fillStyle=fg;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,px,py+.5);
  return [px,py,a,r];
 }
 // Floating base, asphalt, concrete edges and the entrance/exit gaps.
 rect(.3,.45,-.8,34.3,24.2,'#50726338');
 box(0,0,-.92,34,24,.68,'#9cb4b0','#608280','#779893');
 box(0,0,-.24,33.5,23.5,.24,'#445361','#7d9297','#92a3a9');
 for(const side of [-1,1]){
  box(0,side*11.58,0,33.5,.34,.25,'#e1e8e2','#98aba9','#b4c4c0');
  box(side*16.5,-side*2,0,.42,19,.25,'#e1e8e2','#98aba9','#b4c4c0');
  for(const y of [-9,9])for(let x=-13.5;x<14;x+=1.6)rect(x,y,.01,.85,.09,'#c9d3d6');
  for(let j=0;j<7;j++)rect(side*15.95,-side*(7.75+j*.41),.02,1.25,.21,'#edf1e7');
  for(let j=0;j<4;j++)rect(side*15.8,-side*(6.1+j*.32),.04,1.25,.26,j%2?'#f4c258':'#161e2a');
 }
 for(const x of [-13.3,0,13.3])for(let y=-7.2;y<8;y+=1.6)rect(x,y,.01,.1,.84,'#bdcacf');
 for(const x of [-6.4,6.4]){
  rect(x,0,.01,9.4,14,'#566777');
  for(let j=0;j<=5;j++)rect(x,j*2.8-7,.03,9.4,.095,'#e8eff0');
  box(x,0,.04,.28,14,.1,'#bbc8c9','#758c95','#84999f');
  for(const k of [-1,1])for(let j=-2;j<=2;j++)rect(x+k*.43,j*2.8,.06,.18,1.8,'#f6c458');
 }
 const [start,goal]=inputs();
 for(const [n,tint] of [[start,'#8beaff77'],[goal,'#ffcb4e9c']]){
  const [x,y]=nodes[n];
  if(n>=8)rect(x,y,.08,4.35,2.6,tint);
  else ellipse(x,y,.08,1.52,1.25,tint);
 }
 const objects=[];
 function add(x,y,fn){objects.push({depth:depth(x,y),fn})}
 for(const k of [-1,1]){
  for(const y of [-4.8,0,4.8]){
   const x=k*15.62;
   box(x,y,0,1.25,3.95,.22,'#b6ccba','#859890','#9aaead');
   rect(x,y,.23,1.12,3.78,'#639d74');
   for(const dy of [-.94,.94]){
    ellipse(x+.23,y+dy+.4,.05,.95,.82,'#122b3144');
    add(x,y+dy,()=>{
     box(x,y+dy,.2,.22,.22,1.2,'#906c49','#614634','#735033');
     ellipse(x,y+dy,1.33,.87,.84,'#256a52');
     ellipse(x-.06,y+dy,1.63,.77,.69,'#379565');
     ellipse(x-.2,y+dy-.16,1.86,.55,.47,'#74ba72');
    });
   }
  }
 }
 const palette=['#e4eaf1','#7eb3d1','#f07855','#f2bc53','#c1d6e5','#8b9bd0','#c2d0d8','#d8e6f2','#4bb9a5','#fc916a'];
 function car(x,y,heading,paint,ratio=1){
  const p=(l,b,z)=>[x+ratio*(l*Math.cos(heading)-b*Math.sin(heading)),y+ratio*(l*Math.sin(heading)+b*Math.cos(heading)),ratio*z];
  function layer(l,b,z,a,d,top,side){
   const points=[[l,b],[l,-b],[-l,-b],[-l,b]];
   const roof=points.map(([u,v])=>p(u*a,v*a,z+d));
   for(let j=0;j<4;j++){
    const [u,v]=points[j], [k,m]=points[(j+1)%4];
    if(depth(...p(u+k,v+m,0))>depth(x,y))poly([p(u,v,z),p(k,m,z),roof[(j+1)%4],roof[j]],side);
   }
   poly(roof,top);
  }
  layer(1.88,.95,.04,.94,.2,'#172e40','#182835');
  layer(1.88,.91,.24,.96,.5,paint,'#516377');
  layer(1.17,.83,.73,.7,.56,paint,'#233b51');
  for(const k of [-1,1]){
   poly([p(1.54,k*.49,.76),p(1.78,k*.49,.76),p(1.78,k*.81,.76),p(1.54,k*.81,.76)],'#fffdda');
   poly([p(-1.58,k*.45,.76),p(-1.8,k*.45,.76),p(-1.8,k*.81,.76),p(-1.58,k*.81,.76)],'#ce3d42');
   poly([p(.16,k*.83,.74),p(.22,k*.83,.74),p(.22,k*.58,1.3),p(.16,k*.58,1.3)],paint);
  }
 }
 const used=new Set();
 rows.forEach((r,i)=>{if(focusIndex===-1||focusIndex===i)r.path.forEach(v=>used.add(v))});
 [9,10,12,13,14,15,20,22,24,27].forEach((n,j)=>{
  if(n===start||n===goal)return;
  const [x,y]=nodes[n];
  rect(x+.14,y+.14,.1,3.92,2.04,'#17263588');
  add(x,y,()=>car(x,y,Math.floor((n-8)/5)%2?Math.PI:0,palette[j]));
 });
 objects.sort((a,b)=>a.depth-b.depth).forEach(o=>o.fn());

 const cars=[];
 const bright=['#ff9654','#39e6c4','#b6a2ff'];
 rows.forEach((r,i)=>{
  if(focusIndex!==-1&&focusIndex!==i)return;
  const offset=focusIndex===-1?(i-1)*.4:0;
  const path=[nodes[start]];
  let heading=0;
  for(let j=1;j<r.path.length&&j-1<position;j++){
   const part=along(r.plan[j-1],Math.min(1,position-j+1));
   path.push(...part.line.slice(1));heading=part.heading;
  }
  ctx.beginPath();ctx.lineJoin='round';ctx.lineCap='round';
  path.forEach(([x,y],j)=>{
   const p=proj([x+offset,y+offset,.15]);
   if(j)ctx.lineTo(...p);else ctx.moveTo(...p);
  });
  ctx.lineWidth=Math.max(3,scale*.42);ctx.strokeStyle='#18233690';ctx.stroke();
  ctx.lineWidth=Math.max(2.1,scale*.27);ctx.strokeStyle=bright[i];
  ctx.setLineDash([[scale*.55,scale*.33],[],[.01,scale*.42]][i]);ctx.stroke();ctx.setLineDash([]);
  const [x,y]=path.at(-1);
  if(position>0&&position<r.hops)cars.push(()=>car(x+offset,y+offset,heading,bright[i],.52));
  if(r.reached&&position>=r.hops&&goal>=8&&r.hops&&
     (focusIndex===i||focusIndex===-1&&i===1))car(x,y,heading,bright[i],.94);
  if(!r.reached&&position>=r.hops)ellipse(x,y,.2,1.1,1.02,'#ff9654');
 });
 marks=[];
 nodes.forEach((p,i)=>{
  if(!i)return;
  const [x,y]=p;
  const bg=i===goal?'#ffcf64':i===start?'#0d3046':used.has(i)?'#f6ffff':i<8?'#203448':'#263744d9';
  const fg=i===goal||i!==start&&used.has(i)?'#102638':'white';
  const dims=label(x,y,.32,i<8?'D'+i:String(i),bg,fg,i<8?.85:.68);
  marks.push([i,...dims]);
 });
 cars.forEach(fn=>fn());
 label(-14.7,11.85,.55,'IN','#115d50','white',.61);
 label(14.7,-11.85,.55,'OUT','#34495f','white',.61);
}
function rotate(delta){angle+=delta;paintLot(frame)}
el('left').onclick=()=>rotate(-Math.PI/6);
el('right').onclick=()=>rotate(Math.PI/6);
el('home').onclick=()=>{angle=-.19;pitch=.82;paintLot(frame)};
canvas.onpointerdown=e=>{
 canvas.setPointerCapture(e.pointerId);
 drag={x:e.clientX,y:e.clientY,angle,pitch,moved:false};
};
canvas.onpointermove=e=>{
 if(!drag)return;
 const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
 if(!drag.moved&&Math.hypot(dx,dy)<5)return;
 drag.moved=true;angle=drag.angle+dx*.009;pitch=Math.max(.57,Math.min(.99,drag.pitch-dy*.003));
 paintLot(frame);
};
canvas.onpointerup=e=>{
 const click=drag&&!drag.moved;drag=null;
 if(!click)return;
 const bounds=canvas.getBoundingClientRect();
 const hit=marks.map(([id,x,y,a,b])=>[id,Math.hypot((e.clientX-bounds.left-x)/a,(e.clientY-bounds.top-y)/b)])
 .sort((a,b)=>a[1]-b[1])[0];
 if(hit&&hit[1]<1.38){el('goal').value=hit[0];compare()}
};
canvas.onpointercancel=()=>{drag=null};
new ResizeObserver(()=>paintLot(frame)).observe(canvas);
