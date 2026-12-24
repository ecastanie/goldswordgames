// Public réaliste : 40 personnes photographiées à partir des modèles humains, assises ou debout bras levés.
// Chaque place est un panneau qui regarde la caméra ; les hauts prennent les couleurs des clubs.
window.Crowd=(()=>{
'use strict';
const W=1.533,H=2.3;let mesh=null,tint=null,last=null;
const MISC=['#e8e2d4','#2a3340','#7a8796','#3b4a5a','#c9c1ad','#1d2530','#5b2a2a','#2f4f3a','#8a6d4a','#f2f2ee'];
function setup({scene,seats,uniforms,maxAniso,onReady}){
  const L=n=>new Promise((ok,no)=>new THREE.TextureLoader().load('models/'+n,ok,undefined,no));
  return Promise.all([L('crowd.webp'),L('crowd_m.jpg')]).then(([A,M])=>{
    A.encoding=THREE.sRGBEncoding;A.anisotropy=Math.min(4,maxAniso);
    const n=seats.length,g=new THREE.InstancedBufferGeometry();
    g.setAttribute('position',new THREE.Float32BufferAttribute([-W/2,0,0,W/2,0,0,W/2,H,0,-W/2,H,0],3));g.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));g.setIndex([0,1,2,0,2,3]);g.instanceCount=n;
    const P=new Float32Array(n*3),Q=new Float32Array(n*4);tint=new Float32Array(n*3);
    seats.forEach((s,i)=>{P.set([s.x,s.y,s.z],i*3);Q.set([Math.floor(Math.random()*40),Math.random(),.93+Math.random()*.12,Math.random()<.5?-1:1],i*4);});
    g.setAttribute('iPos',new THREE.InstancedBufferAttribute(P,3));g.setAttribute('iRnd',new THREE.InstancedBufferAttribute(Q,4));g.setAttribute('iTint',new THREE.InstancedBufferAttribute(tint,3));
    const m=new THREE.ShaderMaterial({uniforms:{uA:{value:A},uM:{value:M},uTime:uniforms.uTime,uHype:uniforms.uHype,uFog:{value:scene.fog.color},uNear:{value:scene.fog.near},uFar:{value:scene.fog.far}},side:THREE.DoubleSide,
      vertexShader:`attribute vec3 iPos;attribute vec4 iRnd;attribute vec3 iTint;uniform float uTime,uHype;varying vec2 vUv;varying vec3 vTint;varying float vD,vL;
void main(){
 float ph=iRnd.y*6.283,fan=step(uHype>.02?1.0-min(.92,uHype*1.6+.15):.965,fract(iRnd.y*7.31));
 float beat=step(.5,fract(uTime*(1.5+iRnd.y*.5)+iRnd.y));
 float calm=step(.55,fract(uTime*.05+iRnd.y*3.7));
 float f=fan>.5?2.0+beat:calm;
 float jump=fan*abs(sin(uTime*7.0+ph))*(.05+.2*uHype);
 vec3 d=cameraPosition-iPos;vec2 r=normalize(vec2(d.z,-d.x));
 vec2 p=position.xy*iRnd.z;p.x*=iRnd.w;p.x+=sin(uTime*.9+ph)*.02*position.y;
 vec4 mv=viewMatrix*vec4(iPos+vec3(r.x*p.x,p.y+jump,r.y*p.x),1.0);
 float k=iRnd.x*4.0+f;vec2 cell=vec2(mod(k,16.0),floor(k/16.0));
 vec2 u=mix(vec2(.012),vec2(.988),uv);vUv=vec2((cell.x+u.x)/16.0,1.0-(cell.y+1.0-u.y)/10.0);
 vTint=iTint;vD=-mv.z;vL=.46+.16*fract(iRnd.y*13.7);gl_Position=projectionMatrix*mv;}`,
      fragmentShader:`uniform sampler2D uA,uM;uniform vec3 uFog;uniform float uNear,uFar;varying vec2 vUv;varying vec3 vTint;varying float vD,vL;
void main(){vec4 c=texture2D(uA,vUv);if(c.a<.42)discard;c.rgb/=max(c.a,.6);
 float m=smoothstep(.25,.6,texture2D(uM,vUv).r);vec3 a=pow(c.rgb,vec3(2.2));
 a=mix(a,a*a*vTint*1.15,m)*vL;a=mix(a,uFog,smoothstep(uNear,uFar,vD));
 gl_FragColor=vec4(a,1.0);
 #include <tonemapping_fragment>
 #include <encodings_fragment>
}`});
    A.encoding=THREE.LinearEncoding;
    mesh=new THREE.Mesh(g,m);mesh.frustumCulled=false;scene.add(mesh);if(last)paint(...last);onReady&&onReady();});}
function paint(home,away){last=[home,away];if(!mesh)return;const c=new THREE.Color();
  for(let i=0;i<tint.length/3;i++){const r=Math.random();c.set(r<.55?home:r<.66?away:MISC[Math.floor(Math.random()*MISC.length)]).convertSRGBToLinear();tint.set([c.r,c.g,c.b],i*3);}
  mesh.geometry.attributes.iTint.needsUpdate=true;}
return {setup,paint};
})();
