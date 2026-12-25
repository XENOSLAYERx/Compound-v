// Knocked-out poses and the changed citizens: base citizen plus the sap overlay on the same pose.
const shot=require('./shot.cjs'),out=process.argv[2];
const fn=async({w,h,rows,z})=>{const {r,s}=stage(w,h);const c=new THREE.PerspectiveCamera(24,w/h,1,4000);c.position.set(0,16,z||205);c.lookAt(0,5,0);
 for(const q of rows){const G=new THREE.Group();let P={};for(const [f,a,t] of q.a){const an=(await J(`/resource_pack/animations/${f}.animation.json`)).animations['animation.hh.'+a];if(!an){console.log('missing',a);continue}P={...P,...sample(an,t)}}
  for(const m of q.m){const f=m.replace(/\./g,'_'),b=build(await J(`/resource_pack/models/entity/${f}.geo.json`),await loadTex(`/resource_pack/textures/hh/entity/${f}.png`));b.pose(P);G.add(b.root)}G.rotation.y=Math.PI+(q.r||0);G.position.set(q.x,q.y,q.z||0);s.add(G)}r.render(s,c)};
const J0=['police','builder','reporter','cook'];const rows=[];
[['perennial',['oak','oak.idle',.4],['oak','oak.slam',.5],['oak','oak.walk',0]],['wildtype',['shatter','shatter.idle',.4],['shatter','shatter.slash',.24],['shatter','shatter.walk',0]],['daylily',['candle','candle.idle',.4],['candle','candle.strike',.24],['candle','candle.run',0]]].forEach(([k,...A],j)=>A.forEach((a,i)=>rows.push({m:['bare.'+J0[(i+j)%4],'graft.'+k],a:[a],x:-72+j*72+(i-1)*22.5,y:-14,r:[.25,.75,-.6][i]})));
// every job in every suit, to catch hair poking through a hood
const JOBS=['paramedic','firefighter','police','reporter','cook','courier','builder','clerk'],all=[];
[['perennial','oak'],['wildtype','shatter'],['daylily','candle']].forEach(([k,f],j)=>JOBS.forEach((n,i)=>all.push({m:['bare.'+n,'graft.'+k],a:[[f,f+'.idle',.2]],x:(i-3.5)*24,y:36-j*54,r:i%2?.5:-.4})));
shot([{w:2000,h:720,fn,arg:{w:2000,h:720,rows},out:out+'/grafts.png'},{w:2000,h:1700,fn,arg:{w:2000,h:1700,rows:all,z:420},out:out+'/grafts_all.png'}]);
