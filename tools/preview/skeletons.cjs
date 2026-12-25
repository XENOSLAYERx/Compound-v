// The three changed skeletons, large: front, side, back, walking and attacking.
const shot=require('./shot.cjs'),out=process.argv[2];
const fn=async({w,h,rows})=>{const {r,s}=stage(w,h);const c=new THREE.PerspectiveCamera(24,w/h,1,4000);c.position.set(0,18,300);c.lookAt(0,0,0);
 for(const q of rows){let P={};for(const [a,t] of q.a){const an=(await J(`/resource_pack/animations/skel.animation.json`)).animations['animation.hh.'+a]||(await J(`/resource_pack/animations/npc.animation.json`)).animations['animation.hh.'+a];if(!an){console.log('missing',a);continue}P={...P,...sample(an,t)}}
  const b=build(await J(`/resource_pack/models/entity/subject_skeleton_${q.k}.geo.json`),await loadTex(`/resource_pack/textures/hh/entity/subject_skeleton_${q.k}.png`));b.pose(P);const G=new THREE.Group();G.add(b.root);G.rotation.y=Math.PI+q.r;G.position.set(q.x,q.y,0);s.add(G)}r.render(s,c)};
const rows=[];['perennial','wildtype','daylily'].forEach((k,j)=>{const more={wildtype:'skel.extra',daylily:'skel.crown',perennial:'skel.core'}[k];
 [[['skel.idle',.6],0],[['skel.idle',.6],.7],[['skel.idle',.6],Math.PI-.5],[['npc.walk',0],-.7],[[k==='perennial'?'skel.aim':'skel.strike',k==='perennial'?0:.2],-.5]].forEach(([a,r],i)=>rows.push({k,a:[[more,.3],a],r,x:(i-2)*40,y:26-j*43}))});
shot([{w:2000,h:1300,fn,arg:{w:2000,h:1300,rows},out:out+'/skeletons.png'}]);
