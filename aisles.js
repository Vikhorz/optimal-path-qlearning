// Geometry is independent of the scientific graph and its edge weights.
const nodes=[null,[-13.3,0],[-6.4,9],[-6.4,-9],[0,0],[6.4,9],[6.4,-9],[13.3,0]];
for(const x of [-8.7,-4.1,4.1,8.7])for(let j=0;j<5;j++)nodes.push([x,5.6-2.8*j]);

const distance=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];

function approach(n){
 if(n<8)return nodes[n];
 return [[-12.6,-.8,.8,12.6][Math.floor((n-8)/5)],nodes[n][1]];
}

function smooth(points){
 const line=[points[0]];
 for(let k=1;k<points.length-1;k++){
  const a=points[k-1],b=points[k],c=points[k+1];
  const radius=Math.min(1.15,distance(a,b)*.45,distance(b,c)*.45);
  const p=mix(b,a,radius/distance(a,b)),q=mix(b,c,radius/distance(b,c));
  for(let i=0;i<=10;i++){
   const t=i/10;
   line.push(mix(mix(p,b,t),mix(b,q,t),t));
  }
 }
 line.push(points.at(-1));
 return line.filter((p,i)=>!i||distance(p,line[i-1])>1e-8);
}

function aisleHop(u,v,departBay,park){
 const a=approach(u),b=approach(v);
 const points=departBay&&u>=8?[nodes[u],a]:[a];
 const horizontal=n=>[2,3,5,6].includes(n);
 if(horizontal(u))points.push([b[0],a[1]]);
 else if(horizontal(v))points.push([a[0],b[1]]);
 else if(Math.abs(a[0]-b[0])>4){
  // Opposite sides of a parking island connect only via a cross aisle.
  const y=a[1]+b[1]>=0?9:-9;
  points.push([a[0],y],[b[0],y]);
 }else if(a[0]!==b[0]&&a[1]!==b[1]){
  // Stay inside the same longitudinal aisle.
  if(departBay&&u>=8)points.push([a[0],b[1]]);
  else points.push([b[0],a[1]]);
 }
 points.push(b);
 if(park&&v>=8)points.push(nodes[v]);
 const line=smooth(points.filter((p,i)=>!i||distance(p,points[i-1])>1e-8));
 const lengths=line.slice(1).map((p,j)=>distance(line[j],p));
 return {line,lengths,total:lengths.reduce((a,b)=>a+b,0)};
}

function drivePlan(row){
 return row.path.slice(1).map((v,j)=>aisleHop(row.path[j],v,j===0,
  row.reached && j===row.path.length-2));
}

function along(hop,t){
 let remaining=hop.total*t;
 for(let j=0;j<hop.lengths.length;j++){
  const length=hop.lengths[j];
  if(remaining<=length||j===hop.lengths.length-1){
   const a=hop.line[j],b=hop.line[j+1];
   return {line:[...hop.line.slice(0,j+1),mix(a,b,Math.min(1,remaining/length))],
           heading:Math.atan2(b[1]-a[1],b[0]-a[0])};
  }
  remaining-=length;
 }
 throw new Error('Empty driving segment');
}
