// Knocked-out poses and the changed citizens: base citizen plus the sap overlay on the same pose.
const shot=require('./shot.cjs'),out=process.argv[2];
const fn=async({w,h,rows})=>{const {r,s}=stage(w,h);const c=new THREE.PerspectiveCamera(24,w/h,1,4000);c.position.set(0,120,560);c.lookAt(0,-6,0);
 for(const q of rows){const G=new THREE.Group();let P={};for(const [f,a,t] of q.a){const an=(await J(`/resource_pack/animations/${f}.animation.json`)).animations['animation.hh.'+a];if(!an){console.log('missing',a);continue}P={...P,...sample(an,t)}}
  for(const m of q.m){const f=m.replace(/\./g,'_'),b=build(await J(`/resource_pack/models/entity/${f}.geo.json`),await loadTex(`/resource_pack/textures/hh/entity/${f}.png`));b.pose(P);G.add(b.root)}G.rotation.y=Math.PI+(q.r||0);G.position.set(q.x,q.y,q.z||0);s.add(G)}r.render(s,c)};
const J0=['citizen.police','citizen.builder','citizen.reporter','citizen.cook'];const rows=[];
[['perennial',['oak','oak.idle',.4],['oak','oak.slam',.5]],['wildtype',['shatter','shatter.idle',.4],['shatter','shatter.slash',.24]],['daylily',['candle','candle.idle',.4],['candle','candle.strike',.24]]].forEach(([k,a,b],i)=>{rows.push({m:[J0[i],'graft.'+k],a:[a],x:-125+i*88,y:34,r:.5},{m:[J0[(i+1)%4],'graft.'+k],a:[b],x:-85+i*88,y:34,r:.7})});
[['npc','npc.out',1],['npc','npc.drag',1],['npc','npc.table',.6],['npc','npc.change',1.2],['npc','npc.ride',1]].forEach((a,i)=>rows.push({m:[J0[i%4]],a:[a],x:-112+i*56,y:-62,r:1.2}));
shot([{w:1300,h:860,fn,arg:{w:1300,h:860,rows},out:out+'/grafts.png'}]);
