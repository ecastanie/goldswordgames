// Joueurs réalistes : modèles humains MakeHuman (CC0), peau photo, maillot en tissu, squelette de 19 os.
// Le jeu continue d'animer les anciens joueurs (groupes jambes / genoux / bras / coudes) ; ici on recopie leurs mouvements sur les vrais corps.
window.People=(()=>{
'use strict';
const DIR='models/',list=[],cache={};
let AO={},HD=null,BIN=null,ready=false,TEX={},ENV=null,maxA=4;
const HAIRC=['#1b1512','#33231a','#4a3427','#705136','#b98f50','#a85a30','#9a9a9a','#cfbd94'];
// teint continu de 0 (très clair) à 5 (très foncé) : couleur visée, en sRVB
const TONE=[[0,236,190,166],[1,231,178,147],[1.7,202,145,110],[2.2,186,130,98],[2.75,163,110,80],[3.2,150,99,72],[4,130,85,62],[5,106,70,53]];
function skinOf(v){let i=0;while(i<TONE.length-2&&v>TONE[i+1][0])i++;const a=TONE[i],b=TONE[i+1],k=Math.max(0,Math.min(1,(v-a[0])/(b[0]-a[0])));return [1,2,3].map(j=>Math.pow((a[j]+(b[j]-a[j])*k)/255,2.2));}
const v3=a=>new THREE.Vector3(a[0],a[1],a[2]);
function tex(n,ext,srgb=true){const t=new THREE.TextureLoader().load(DIR+n+ext);if(srgb)t.encoding=THREE.sRGBEncoding;t.anisotropy=maxA;return t;}
function arr(T,o,n){return new T(BIN,o,n);}
function geo(name){
  if(cache[name])return cache[name];
  const p=HD.parts[name],g=new THREE.BufferGeometry(),n=p.n,P=new Float32Array(n*3),s=arr(Int16Array,p.pos,n*3);
  for(let i=0;i<n*3;i++)P[i]=s[i]/1e4;
  // maillot moins bouffant à la taille
  if(name.startsWith('shirt')||name==='shorts')for(let i=0;i<n*3;i+=3){const y=P[i+1],x=Math.abs(P[i]),b=Math.max(0,1-Math.abs(y-1.0)/.2)*(x<.24?1:0),k=(name==='shorts'&&y>.93?.955:1)-.11*b*b*(3-2*b);P[i]*=k;P[i+2]*=k;}
  g.setAttribute('position',new THREE.BufferAttribute(P,3));
  if(name.startsWith('body'))g.setAttribute('aBase',g.attributes.position);
  g.setAttribute('normal',new THREE.BufferAttribute(arr(Int8Array,p.nor,n*3),3,true));
  g.setAttribute('uv',new THREE.BufferAttribute(arr(Uint16Array,p.uv,n*2),2,true));
  g.setAttribute('skinIndex',new THREE.BufferAttribute(arr(Uint8Array,p.si,n*4),4));
  g.setAttribute('skinWeight',new THREE.BufferAttribute(arr(Uint8Array,p.sw,n*4),4,true));
  if(p.x!==undefined)g.setAttribute('aHair',new THREE.BufferAttribute(arr(Uint8Array,p.x,n*2),2,true));
  const ao=new Uint8Array(n).fill(255);if(AO[name]){const t=atob(AO[name]);for(let i=0;i<n;i++)ao[i]=t.charCodeAt(i);}
  g.setAttribute('aAO',new THREE.BufferAttribute(ao,1,true));
  g.setIndex(new THREE.BufferAttribute(arr(Uint16Array,p.idx,p.ni),1));
  return cache[name]=g;}
// visage propre à chaque joueur : mélange de 34 formes (mâchoire, nez, lèvres, front…), normales recalculées
function faceGeo(name,w){
  const b=geo(name),p=HD.parts[name],n=p.n,g=new THREE.BufferGeometry(),P=b.attributes.position.array.slice(),N=b.attributes.normal.array.slice(),ch=new Uint8Array(n);
  for(const k in w){const i=HD.morph.indexOf(k),v=w[k];if(i<0||!v)continue;const [c,a,d,sc]=p.var[i],I=arr(Uint16Array,a,c),D=arr(Int8Array,d,c*3),f=sc*v;for(let j=0;j<c;j++){const q=I[j]*3;P[q]+=D[j*3]*f;P[q+1]+=D[j*3+1]*f;P[q+2]+=D[j*3+2]*f;ch[I[j]]=1;}}
  const W=arr(Uint16Array,p.weld,n),X=b.index.array,A=new Float32Array(n*3);
  for(let i=0;i<X.length;i+=3){const a=X[i],c=X[i+1],d=X[i+2];if(!(ch[a]|ch[c]|ch[d]))continue;const ax=P[a*3],ay=P[a*3+1],az=P[a*3+2],ux=P[c*3]-ax,uy=P[c*3+1]-ay,uz=P[c*3+2]-az,vx=P[d*3]-ax,vy=P[d*3+1]-ay,vz=P[d*3+2]-az,x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const e of [a,c,d]){const q=W[e]*3;A[q]+=x;A[q+1]+=y;A[q+2]+=z;}}
  for(let i=0;i<n;i++)if(ch[i]){const q=W[i]*3,l=Math.hypot(A[q],A[q+1],A[q+2]);if(l>0){N[i*3]=A[q]/l*127;N[i*3+1]=A[q+1]/l*127;N[i*3+2]=A[q+2]/l*127;}}
  for(const k in b.attributes)g.setAttribute(k,b.attributes[k]);g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3,true));g.setIndex(b.index);return g;}
const SHAPE={o:'head-oval',r:'head-round',s:'head-square',l:'head-rectangular',t:'head-triangular',i:'head-invertedtriangular',d:'head-diamond'};
function faceOf(L,h){
  const w={},r=k=>{const x=Math.sin(h*.0137+k*78.233)*43758.5453;return (x-Math.floor(x))*2-1;},P=(up,dn,v)=>{if(v>0)w[up]=(w[up]||0)+v;else if(v<0&&dn)w[dn]=(w[dn]||0)-v;},v=(k,i,a)=>(L[k]!==undefined?L[k]:0)+r(i)*a;
  w.af=L.af!==undefined?L.af:L.skin>=4.2?.9:L.skin>=3.4?.6:L.skin>=2.6?.3:0;w.as=L.as||0;
  w[SHAPE[L.sh]||'head-oval']=L.sh?.6:.35;
  P('nose-scale-horiz-incr','nose-scale-horiz-decr',v('n',1,.22)*.7);P('nose-scale-vert-incr','nose-scale-vert-decr',v('nl',2,.2)*.7);P('nose-volume-incr','nose-volume-decr',r(3)*.25);
  w['nose-hump-incr']=Math.max(0,v('hu',4,.2));const lp=Math.max(0,v('lp',5,.12));w['mouth-lowerlip-volume-incr']=lp*.7;w['mouth-upperlip-volume-incr']=lp*.7;
  P('mouth-scale-horiz-incr','mouth-scale-horiz-decr',v('mw',6,.2)*.6);P('chin-height-incr','chin-height-decr',v('ch',7,.15)*.7);P('chin-width-incr','chin-width-decr',v('cw',8,.15)*.7);w['chin-prominent-incr']=Math.max(0,r(9)*.3);
  P('forehead-scale-vert-incr','forehead-scale-vert-decr',v('fh',10,.15)*.5);P('eyebrows-trans-up','eyebrows-trans-down',v('bh',11,.25)*.6);
  if(L.young)P('head-round','',.25);return w;}
// --- matières
// les creux (cou, aisselles, plis, sous le short) reçoivent moins de lumière : occultation calculée par sommet
const COMMON_V=(m,tint='vec3(1.0)')=>{m.vertexShader='attribute float aAO;varying float vAO;varying vec3 vRest;varying vec3 vRestN;\n'+m.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vRest=position;vRestN=normal;vAO=aAO;');
  m.fragmentShader='varying float vAO;varying vec3 vRest;varying vec3 vRestN;\n'+m.fragmentShader.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 float ao0=clamp(vAO*1.25,0.0,1.0);vec3 aoc=pow(vec3(max(ao0,.04)),${tint});
 reflectedLight.indirectDiffuse*=aoc;reflectedLight.indirectSpecular*=ao0*ao0;reflectedLight.directDiffuse*=mix(vec3(1.0),aoc,.55);reflectedLight.directSpecular*=ao0;`);};
const NOISE='float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n';
function skinMat(){
  const m=new THREE.MeshStandardMaterial({map:TEX.skin_c,bumpMap:TEX.skin_c,bumpScale:.0035,roughness:.56,metalness:0,envMap:ENV,envMapIntensity:.45,skinning:true});
  m.userData={mk:{value:0},ma:{value:TEX.skin_a},hair:{value:new THREE.Color()},amt:{value:new THREE.Vector2()},fd:{value:new THREE.Vector3(1,0,0)}};
  m.onBeforeCompile=s=>{COMMON_V(s,'vec3(.7,1.05,1.15)');s.uniforms.uHair=m.userData.hair;s.uniforms.uAmt=m.userData.amt;s.uniforms.uFd=m.userData.fd;s.uniforms.uMk=m.userData.mk;s.uniforms.uMA=m.userData.ma;
    s.vertexShader='attribute vec3 aBase;attribute vec2 aHair;varying vec2 vHair;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vHair=aHair;').replace('vRest=position;','vRest=aBase;');
    s.fragmentShader='varying vec2 vHair;uniform vec3 uHair;uniform vec2 uAmt;uniform vec3 uFd;uniform float uMk;uniform sampler2D uMA;\n'+NOISE+s.fragmentShader
      .replace('#include <map_fragment>',`vec3 tC=pow(texture2D(map,vUv).rgb,vec3(2.2))/vec3(.836,.465,.302),tA=pow(texture2D(uMA,vUv).rgb,vec3(2.2))/vec3(.106,.040,.018);
 diffuseColor.rgb*=mix(tC,min(tA,vec3(2.6)),uMk);
 float nz=h21(floor(vUv*1400.0))*.6+h21(floor(vUv*620.0))*.4;
 float tk=smoothstep(1.695,1.775,vRest.y);float sc=smoothstep(.3,.62,vHair.x+(nz-.5)*.1-uFd.y*smoothstep(.0,.06,vRest.z)*.55)*uAmt.x*mix(uFd.x,1.0,tk)*mix(1.0,smoothstep(1.672,1.735,vRest.y),step(uFd.x,.99)*.75);
 if(uFd.z>.5){float rw=abs(sin(3.14159*(abs(vRest.x)*tk+(1.0-tk)*vRest.y)/.0135));sc*=mix(.25,1.0,smoothstep(.1,.5,rw));}

 float fr=smoothstep(.125,.145,vRest.z),ax=abs(vRest.x);
 float mou=fr*smoothstep(1.650,1.654,vRest.y+ax*.12)*(1.0-smoothstep(1.664,1.669,vRest.y+ax*.22))*(1.0-smoothstep(.022,.030,ax))*smoothstep(.0,.004,ax+.0015);
 float lip=fr*(1.0-smoothstep(.75,1.1,length(vec2(vRest.x/.026,(vRest.y-1.6425)/.0125))));
 float chn=fr*(1.0-smoothstep(1.617,1.631,vRest.y))*(1.0-smoothstep(.024,.048,ax)),sd=smoothstep(.10,.125,vRest.z)*smoothstep(.025,.029,ax)*(1.0-smoothstep(.034,.042,ax))*(1.0-smoothstep(1.652,1.663,vRest.y));
 diffuseColor.rgb*=mix(vec3(1.0),vec3(.86,.70,.68),lip*uMk);
 float bz=h21(floor(vUv*vec2(2600.0,1500.0)))*.65+h21(floor(vUv*vec2(1500.0,900.0)+9.0))*.35;
 float bd=max(vHair.y*smoothstep(1.562,1.600,vRest.y),max(mou,max(chn,sd*.8))*.95)*(1.0-lip)*uAmt.y;
 float cover=clamp(sc*(.72+.5*nz)+bd*(.55+.65*bz)*.88,0.0,.96);
 diffuseColor.rgb*=.955+.09*nz;
 diffuseColor.rgb=mix(diffuseColor.rgb,uHair*(.55+.5*nz),cover);`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness+(.12*(nz-.5)),.9,cover);')
      // lumière qui traverse la peau : les ombres tirent vers le rouge
      .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 #if NUM_DIR_LIGHTS>0
  float wrap0=dot(geometry.normal,directionalLights[0].direction);
  float sss=smoothstep(-.35,.35,wrap0)*(1.0-smoothstep(.0,.75,wrap0));
  reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.34,.1,.05)*sss*(1.0-cover);
 #endif`);};
  return m;}
function clothMat(kit){
  const m=new THREE.MeshStandardMaterial({map:TEX.white,roughness:.82,metalness:0,envMap:ENV,envMapIntensity:.3,skinning:true,side:THREE.DoubleSide});
  m.userData={ao:{value:null},kit:{value:null},trim:{value:new THREE.Color()}};
  m.onBeforeCompile=s=>{COMMON_V(s);s.uniforms.uAO=m.userData.ao;s.uniforms.uKit=m.userData.kit;s.uniforms.uTrim=m.userData.trim;
    if(kit)s.vertexShader='attribute vec2 aHair;varying vec2 vTrim;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vTrim=aHair;');
    s.fragmentShader='uniform sampler2D uAO;uniform sampler2D uKit;uniform vec3 uTrim;'+(kit?'varying vec2 vTrim;':'')+'\n'+s.fragmentShader.replace('#include <map_fragment>',(kit?`
 vec2 ku=vec2(clamp(vRest.x/.36*.5*(vRestN.z>0.0?1.0:-1.0)+.5,0.01,.99)*.5+(vRestN.z>0.0?0.0:.5),clamp((vRest.y-.86)/.74,0.01,.99));
 vec4 kc=texture2D(uKit,ku);diffuseColor.rgb*=pow(kc.rgb,vec3(2.2));
 float tr=max(smoothstep(.66,.7,vTrim.x),smoothstep(.72,.76,vTrim.y));diffuseColor.rgb=mix(diffuseColor.rgb,uTrim,tr);`:'')+`
 float weave=.965+.035*sin(vUv.x*2600.0)*sin(vUv.y*2600.0);
 diffuseColor.rgb*=mix(1.0,texture2D(uAO,vUv).r,.75)*weave;`);};
  m.customProgramCacheKey=()=>'cloth'+!!kit;return m;}
function eyeMat(){const m=new THREE.MeshStandardMaterial({map:TEX.eye,color:0xd8cfc8,roughness:.07,envMap:ENV,envMapIntensity:.9,skinning:true});m.userData={eye:{value:new THREE.Vector4()}};m.onBeforeCompile=s=>{COMMON_V(s);s.uniforms.uEye=m.userData.eye;s.fragmentShader='uniform vec4 uEye;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n float mx=max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)),mn=min(diffuseColor.r,min(diffuseColor.g,diffuseColor.b));float ir=smoothstep(.35,.6,(mx-mn)/max(mx,.001));diffuseColor.rgb=mix(diffuseColor.rgb,uEye.rgb*(mx*2.6+.04),ir*uEye.a);');};return m;}
// --- vrais cheveux courts : 28 couches percées de milliers de mèches, plus courtes sur les côtés
const SHELLS=28,UV_M={};
function hairGeo(b,part){
  const x=b.attributes.aHair,ix=b.index.array,k='scalp'+part,I=cache[k]||[],g=new THREE.InstancedBufferGeometry();
  if(!cache[k])for(let i=0;i<ix.length;i+=3)if(Math.max(x.getX(ix[i]),x.getX(ix[i+1]),x.getX(ix[i+2]))>20)I.push(ix[i],ix[i+1],ix[i+2]);
  for(const n in b.attributes)g.setAttribute(n,b.attributes[n]);cache[k]=I;g.setIndex(I);
  if(!UV_M.v){let A=0,U=0;const P=b.attributes.position,T=b.attributes.uv,a=new THREE.Vector3(),c=new THREE.Vector3(),d=new THREE.Vector3();
    for(let i=0;i<I.length;i+=3){const [p,q,r]=[I[i],I[i+1],I[i+2]];a.fromBufferAttribute(P,p);c.fromBufferAttribute(P,q).sub(a);d.fromBufferAttribute(P,r).sub(a);A+=c.cross(d).length();U+=Math.abs((T.getX(q)-T.getX(p))*(T.getY(r)-T.getY(p))-(T.getX(r)-T.getX(p))*(T.getY(q)-T.getY(p)));}UV_M.v=Math.sqrt(U/A)/65535;}
  g.setAttribute('aL',new THREE.InstancedBufferAttribute(Float32Array.from([0,1,2].flatMap(o=>Array.from({length:SHELLS},(_,i)=>i).filter(i=>i%3===o)),i=>(i+.6)/SHELLS),1));g.instanceCount=SHELLS;return g;}
// longueur dessus, longueur côtés (m), coiffé vers (x,y,z), boucles, taille de mèche (mm), [densité de peau visible sur les côtés, tresses]
const CUT={buzz:[.005,.003,0,0,0,0,.9],crop:[.012,.004,.1,-.3,.6,.1,1.1,.75],fade:[.016,.002,.1,-.1,.4,.45,1.6,.5],curlfade:[.026,.003,0,0,.3,1,2.2,.5],curltop:[.042,.003,.1,-.15,.45,1.25,2.6,.4],
  short:[.030,.007,.25,-.4,.9,.18,1.4],fringe:[.042,.016,.2,-.75,1.15,.14,1.4],quiff:[.044,.006,.15,.2,-.55,.14,1.4,.7],slick:[.036,.009,.05,-.35,-1.6,.06,1.3],wavy:[.044,.020,.3,-.45,.35,.55,2.0],curly:[.046,.018,0,-.15,.45,1.05,2.8],
  afro:[.068,.050,0,0,0,.9,2.4],twists:[.030,.004,0,-.1,.3,.9,5,.5],dreads:[.075,.060,.1,-1.5,-.5,.5,7],braids:[.010,.008,0,-.2,-1.2,0,1.1,1,1],tied:[.009,.007,0,.1,-1.2,0,1,1,1],bun:[.011,.008,0,.1,-1.3,0,1.1],long:[.070,.065,.25,-1.6,-.7,.25,1.7]};
// à quel point les cheveux sont couchés sur le crâne
const LIE={long:.85,dreads:.8,slick:.6,fringe:.5,short:.4,wavy:.35,quiff:.3,tied:.5,bun:.5,braids:.3};
function shellMat(){
  const m=new THREE.MeshStandardMaterial({map:TEX.white,roughness:.78,metalness:0,envMap:ENV,envMapIntensity:.14,skinning:true});
  m.userData={len:{value:new THREE.Vector2()},comb:{value:new THREE.Vector3()},st:{value:new THREE.Vector2()},gray:{value:0},tip:{value:new THREE.Vector4()},row:{value:0},rec:{value:0},fade:{value:0},lie:{value:0}};
  m.onBeforeCompile=s=>{s.uniforms.uLen=m.userData.len;s.uniforms.uComb=m.userData.comb;s.uniforms.uSt=m.userData.st;s.uniforms.uTip=m.userData.tip;s.uniforms.uRow=m.userData.row;s.uniforms.uRec=m.userData.rec;s.uniforms.uFade=m.userData.fade;s.uniforms.uLie=m.userData.lie;
    s.vertexShader='attribute vec3 aBase;uniform float uLie;attribute float aL;attribute vec2 aHair;uniform vec2 uLen;uniform vec3 uComb;varying float vH;varying float vM;varying vec3 vT;varying vec3 vRest;varying float vTop;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 float topk=smoothstep(1.745,1.8,aBase.y);vTop=topk;float ln=mix(uLen.y,uLen.x,topk)*smoothstep(.22,1.0,aHair.x);
 vec3 cb=uComb-normal*min(0.0,dot(uComb,normal));cb*=mix(.45,1.0,topk);
 vec3 off=normal*mix(vec3(.7,1.0,.85),vec3(1.0),smoothstep(.15,.7,uLen.y/uLen.x))*aL+cb*aL*aL*.8;vec3 tp=uComb-normal*dot(uComb,normal);tp=tp/max(length(tp),.25);off=mix(off,normal*.30*sqrt(aL)+tp*aL*.95,uLie);transformed+=off*ln;vH=aL;vM=aHair.x;vRest=aBase;
 vec3 tg=normalize(mix(normal+cb*1.6*aL,tp+normal*.2,uLie));vT=normalize(normalMatrix*mat3(boneMatrices4())*tg);`)
      .replace('#include <skinning_pars_vertex>','#include <skinning_pars_vertex>\nmat4 boneMatrices4(){return getBoneMatrix(skinIndex.x);}');
    s.fragmentShader='uniform vec4 uTip;uniform float uRow;uniform float uRec;uniform float uFade;varying float vTop;uniform vec2 uSt;varying float vH;varying float vM;varying vec3 vT;varying vec3 vRest;float hs=0.0;\n'+NOISE+`
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
`+s.fragmentShader.replace('#include <map_fragment>',`
 vec2 c0=vUv*uSt.x;float lw=vn(c0*.09)*.6+vn(c0*.23)*.4;
 float ph=vn(c0*.17)*12.0;c0+=uSt.y*(vec2(sin(vH*7.0+ph),cos(vH*6.0+ph*1.3))*vH*1.5+(vec2(vn(c0*.3),vn(c0.yx*.3+7.0))-.5)*3.0*vH);
 vec2 ci=floor(c0),cf=fract(c0)-.5-(vec2(h21(ci),h21(ci+31.7))-.5)*.35;float fw=max(length(dFdx(c0)),length(dFdy(c0)));
 float hh=(.45+.55*h21(ci+3.1))*(.45+.95*lw);hs=h21(ci+9.4);
 hs=h21(floor(c0*.22+3.0))*.6+hs*.4;if(uRow>.5){float rw=abs(sin(3.14159*(vRest.x*sign(vRest.x)*vTop+(1.0-vTop)*vRest.y)/.0135));hh*=smoothstep(.12,.75,rw)*1.4;lw*=smoothstep(.1,.6,rw);}float far=smoothstep(.55,1.3,fw);float rad=mix(.62*sqrt(max(0.0,1.0-vH/hh)),vH<(.22+.95*lw)*(.72+.5*hs)?2.0:0.0,far);
 float rc=uRec*smoothstep(.0,.06,vRest.z)*.55+uFade*(1.0-smoothstep(1.71,1.772,vRest.y))*.8;if(length(cf)>rad||vM<.36+rc+(lw-.5)*.35+(h21(ci+17.0)-.5)*.2*(1.0-far*.5))discard;
 diffuseColor.rgb*=mix(.30,1.15,vH)*(.62+.76*hs)*(.7+.6*lw);
 diffuseColor.rgb=mix(diffuseColor.rgb,uTip.rgb*mix(.45,1.15,vH)*(.7+.6*hs)*(.75+.5*lw),uTip.a*smoothstep(.25,.9,vTop)*smoothstep(.34,.78,vH+.55*(hs-.5)+.5*(lw-.5)));`)
     .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 #if NUM_DIR_LIGHTS>0
 {vec3 T=normalize(vT+(hs-.5)*.35),L=directionalLights[0].direction,V=geometry.viewDir,H=normalize(L+V);float th=dot(T,H);float sp=pow(max(0.0,1.0-th*th),60.0)*max(0.0,dot(geometry.normal,L)+.25);
  reflectedLight.directSpecular+=directionalLights[0].color*sp*vH*(.035+diffuseColor.rgb*.5);}
 #endif`);};
  m.customProgramCacheKey=()=>'shellhair';return m;}
// --- squelette : rotation nulle = membres à la verticale, comme dans le jeu
const DOWN=new THREE.Vector3(0,-1,0);
function bones(){
  const J=HD.joints.map(v3),Q=J.map(()=>new THREE.Quaternion()),dir=(a,b)=>new THREE.Quaternion().setFromUnitVectors(DOWN,J[b].clone().sub(J[a]).normalize());
  [7,8].forEach(i=>{Q[i]=dir(i,i+2);Q[i+2]=dir(i+2,i+4);Q[i+4]=Q[i+2].clone();});[13,14].forEach(i=>{Q[i]=dir(i,i+2);Q[i+2]=dir(i+2,i+4);});
  const B=J.map((j,i)=>{const b=new THREE.Bone(),p=HD.parents[i];b.name=HD.names[i];
    if(p<0)b.position.copy(j);else b.position.copy(j).sub(J[p]).applyQuaternion(Q[p].clone().invert());b.userData.rest=b.position.clone();return b;});
  B.forEach((b,i)=>{if(HD.parents[i]>=0)B[HD.parents[i]].add(b);});
  const inv=J.map((j,i)=>new THREE.Matrix4().compose(j,Q[i],new THREE.Vector3(1,1,1)).invert());
  return {B,sk:new THREE.Skeleton(B,inv)};}
function build(p){
  const U=p.userData,keeper=U.keeper,{B,sk}=bones(),root=new THREE.Group();root.add(B[0]);const bun=new THREE.Mesh(new THREE.IcosahedronGeometry(.036,3),new THREE.MeshStandardMaterial({roughness:.75,bumpMap:TEX.short01,bumpScale:.004}));bun.scale.set(1,.92,.85);bun.position.set(0,.145,-.098);B[4].add(bun);
  const mats={skin:skinMat(),shirt:clothMat(true),shorts:clothMat(false),socks:clothMat(false),shell:shellMat(),
    boots:new THREE.MeshStandardMaterial({map:TEX.boots,color:keeper?0xffffff:0x2a2d33,roughness:.38,envMap:ENV,envMapIntensity:.6,skinning:true}),
    eyes:eyeMat(),
    brows:new THREE.MeshStandardMaterial({map:TEX.brows,roughness:.9,skinning:true,transparent:true,depthWrite:false,side:THREE.DoubleSide}),
    lashes:new THREE.MeshStandardMaterial({map:TEX.lashes,roughness:.9,skinning:true,transparent:true,depthWrite:false,side:THREE.DoubleSide}),
    gloves:new THREE.MeshStandardMaterial({color:0xf3f3ee,roughness:.7,envMap:ENV,envMapIntensity:.3,skinning:true})};
  const n=keeper?'02':'06';
  [[mats.shirt,n,1.7],[mats.shorts,'06',.6]].forEach(([m,s,k])=>{m.normalMap=TEX['cloth'+s+'_n'];m.normalScale=new THREE.Vector2(k*1.35,k*1.35);m.userData.ao.value=TEX['cloth'+s+'_ao'];});
  mats.socks.userData.ao.value=TEX.white;
  const kc=document.createElement('canvas');kc.width=1024;kc.height=512;const kt=new THREE.CanvasTexture(kc);kt.anisotropy=maxA;mats.shirt.userData.kit.value=kt;
  const mesh=(nm,mat,sh=true)=>{const m=new THREE.SkinnedMesh(geo(nm),mat);m.bind(sk,new THREE.Matrix4());m.bindMode='attached';m.frustumCulled=false;m.castShadow=sh;m.receiveShadow=sh;m.userData.part=nm;root.add(m);return m;};
  const R={bun,root,B,sk,mats,kc,kt,keeper,body:mesh(keeper?'bodyL':'body',mats.skin),shirt:mesh(keeper?'shirtL':'shirt',mats.shirt),shorts:mesh('shorts',mats.shorts),socks:mesh('socks',mats.socks),boots:mesh('boots',mats.boots),
    eyes:mesh('eyes',mats.eyes,false),brows:mesh('brows',mats.brows,false),lashes:mesh('lashes',mats.lashes,false),shell:Object.assign(mesh('body',mats.shell,false),{onBeforeRender(r,s,c,g){const e=c.matrixWorld.elements,q=this.parent.parent.position;g.instanceCount=Math.hypot(e[12]-q.x,e[14]-q.z)>12?10:SHELLS;}}),seed:Math.random()*10};
  if(keeper)R.gloves=mesh('gloves',mats.gloves);
  U.real=R;U.old=p.children.slice();U.old.forEach(c=>{c.visible=false;});p.add(root);
  if(U.dress)dress(p,U.dress);}
function lum(c){const k=new THREE.Color(c);return k.r*.3+k.g*.59+k.b*.11;}
function drawKit(R,d){
  const x=R.kc.getContext('2d'),W=1024,H=512,near=Math.abs(lum(d.c1)-lum(d.c2))<.22,ink=near?(lum(d.c1)>.5?'#15181d':'#ffffff'):d.c2;
  x.globalAlpha=1;x.fillStyle=d.c1;x.fillRect(0,0,W,H);if(window.Shop&&Shop.paint)Shop.paint(x,W,H,d); // tenues de la boutique
  const X=(s,v)=>(s?768:256)+v/.36*256,Y=y=>H-(y-.86)/.74*H,font=px=>`700 ${px}px "Barlow Condensed","Arial Narrow",sans-serif`;
  R.mats.shirt.userData.trim.value.set(ink).convertSRGBToLinear();
  // écusson et logo sur la poitrine
  const ex=X(0,.085),ey=Y(1.385);x.fillStyle=ink;x.beginPath();x.moveTo(ex-13,ey-15);x.lineTo(ex+13,ey-15);x.lineTo(ex+13,ey+4);x.quadraticCurveTo(ex+10,ey+16,ex,ey+21);x.quadraticCurveTo(ex-10,ey+16,ex-13,ey+4);x.fill();
  x.fillStyle=d.c1;x.beginPath();x.arc(ex,ey,6,0,7);x.fill();
  x.fillStyle=ink;x.textAlign='center';x.textBaseline='middle';
  if(d.num!=null){x.font=font(50);x.fillText(String(d.num),X(0,-.0),Y(1.2));}
  if(d.name){x.font=font(38);const w=x.measureText(d.name).width;x.save();x.translate(X(1,0),Y(1.425));x.scale(Math.min(1,190/w),1);x.fillText(d.name,0,0);x.restore();}
  if(d.num!=null){x.font=font(172);x.fillText(String(d.num),X(1,0),Y(1.235));}
  R.kt.needsUpdate=true;}
function dress(p,d){
  const U=p.userData;U.dress=d;const R=U.real;if(!R)return;
  drawKit(R,d);R.mats.shorts.color.set(d.c2).convertSRGBToLinear();R.mats.socks.color.set(R.keeper?d.c2:d.c1).convertSRGBToLinear();
  const L=d.look,sk=skinOf(L.skin),key=JSON.stringify(L)+d.h;
  R.mats.skin.color.setRGB(sk[0],sk[1],sk[2]);{const k=Math.max(0,Math.min(1,(L.skin-1.6)/2.6));R.mats.skin.userData.mk.value=k*k*(3-2*k);}R.mats.skin.roughness=.56-.1*Math.max(0,Math.min(1,(L.skin-2)/1.5));
  const col=i=>new THREE.Color(HAIRC[i]||HAIRC[0]).convertSRGBToLinear(),hc=col(L.col),C=CUT[L.hair],u=R.mats.shell.userData,S=R.mats.skin.userData,row=C&&C[8]?1:0,bc=L.col===7?col(0):hc;
  S.hair.value.copy(hc);S.amt.value.set(C?1:0,Math.max(.06,L.beard>1?.62+.38*(L.beard-1):L.beard*.62));S.fd.value.set(C&&C[7]!==undefined?C[7]:1,L.rec||0,row);
  if(R.key!==key){R.key=key;const w=faceOf(L,d.h);['body','eyes','brows','lashes'].forEach(k=>{const n=k==='body'&&R.keeper?'bodyL':k,o=R[k].geometry;R[k].geometry=faceGeo(n,w);if(o!==geo(n))o.dispose();});
    const o=R.shell.geometry;R.shell.geometry=hairGeo(R.body.geometry,R.keeper?'bodyL':'body');if(o.isInstancedBufferGeometry)o.dispose();}
  R.mats.brows.color.copy(bc).multiplyScalar(L.col===4||L.col===7?.55:.9);R.mats.lashes.color.set(0x111111);
  const EY=[[0,0,0,0],[.30,.46,.62,.85],[.34,.46,.26,.8],[.52,.36,.16,.6]][L.eye||0];R.mats.eyes.userData.eye.value.set(...EY);
  R.shell.visible=!!C;if(C){R.mats.shell.color.copy(hc).multiplyScalar(1.35);const k=L.sz||.92+(d.h%5)*.04;u.len.value.set(C[0]*k,C[1]*(L.sz?1:k));u.comb.value.set(C[2]*(d.h&1?1:-1),C[3],C[4]);u.st.value.set(1000/(C[6]*UV_M.v),C[5]);u.row.value=row;u.rec.value=L.rec||0;u.lie.value=LIE[L.hair]||0;u.fade.value=C[7]!==undefined&&!row?1.25-C[7]:0;
    const t=col(L.tip||0);u.tip.value.set(t.r*1.12,t.g*1.08,t.b*1.0,L.ta||0);}
  R.bun.visible=L.hair==='tied'||L.hair==='bun';R.bun.material.color.copy(hc).multiplyScalar(.9);
  if(R.gloves)R.mats.gloves.color.set(0xf3f3ee);}
// --- animation : mouvements du jeu + petits mouvements naturels
const E=new THREE.Euler(),q1=new THREE.Quaternion();
function sync(now,ballPos){
  if(!ready)return;const t=now/1000;
  for(const p of list){if(!p.visible)continue;if(!p.userData.real)build(p);
    const U=p.userData,{B,seed}=U.real,[lR,lL]=U.legs,[kR,kL]=U.knees,[aR,aL]=U.arms,[eR,eL]=U.elbows,br=Math.sin(t*1.7+seed);
    B[13].rotation.copy(lR.rotation);B[14].rotation.copy(lL.rotation);B[15].rotation.copy(kR.rotation);B[16].rotation.copy(kL.rotation);
    const swing=(lR.rotation.x-lL.rotation.x),run=Math.min(1,Math.abs(swing)*1.2+Math.max(kR.rotation.x,kL.rotation.x)*.35);
    // bassin, dos et épaules tournent à l'opposé
    B[0].rotation.set(.06*run,swing*.12,0);B[0].position.y=B[0].userData.rest.y-(Math.min(kR.rotation.x,kL.rotation.x)>.25?.05:0);
    B[1].rotation.set(.05*run+.02+br*.006,-swing*.1,0);B[2].rotation.set(.05*run+br*.012,-swing*.14,0);
    // posture au repos : appui sur une jambe, épaules relâchées ; le tireur écarte les jambes
    const still=Math.abs(lR.rotation.x)+Math.abs(lL.rotation.x)+kR.rotation.x+kL.rotation.x<.02,hero=U.hero?1:0,sv=Math.sin(seed*7)*.5+.5,sd=sv>.5?1:-1;
    U.rs=(U.rs===undefined?1:U.rs)+((still?1:0)-(U.rs===undefined?1:U.rs))*.14;const rest=U.rs<.01?0:U.rs,sw=Math.sin(t*.45+seed)*.4+.6;
    if(rest){const op=(.045+.15*hero)*rest,lean=sd*.035*rest*sw*(1-hero);B[0].rotation.z=lean;B[0].position.x=B[0].userData.rest.x-lean*.8;B[1].rotation.z=-lean*1.3;B[2].rotation.z=-lean*.5;B[2].rotation.y+=sd*.05*rest;
      B[13].rotation.z-=op+lean;B[14].rotation.z+=op-lean;B[sd>0?13:14].rotation.x-=.1*rest*(1-hero);B[sd>0?15:16].rotation.x+=.16*rest*(1-hero);B[0].position.y-=.5*op*op*1.8;}
    else B[0].position.x=B[0].userData.rest.x;
    U.foot=rest?[-B[13].rotation.z-B[0].rotation.z,-B[14].rotation.z-B[0].rotation.z,sd]:null;
    // frappe : intérieur du pied (a>0, pied ouvert, jambe qui croise) ou extérieur (a<0, pointe rentrée, jambe qui s'écarte)
    const K=U.kick&&U.kick.w>0?U.kick:null,mix=(a,b,k)=>a+(b-a)*k;
    if(K){const m=K.leg?1:-1,w=K.w,a=Math.abs(K.a)*w,q=K.t>0?Math.min(1,K.t/.18):0,th=B[13+K.leg].rotation;
      if(K.a>0){th.y+=m*.62*a;th.z+=m*a*(K.t>0?mix(.07,-.2,q):mix(.24,.07,K.k));B[0].rotation.y+=m*.06*a;B[1].rotation.z+=m*.025*a;B[2].rotation.y-=m*.14*a*q;}
      else if(K.a<0){th.y-=m*.4*a;th.z+=m*a*(K.t>0?mix(.01,.3,q):mix(-.07,.01,K.k));B[0].rotation.y-=m*.05*a;B[1].rotation.x+=.07*a;B[2].rotation.y+=m*.1*a*q;}}
    const arm=(b,s,f,e,k)=>{E.copy(s.rotation);const up=Math.abs(E.z);if(rest)E.z+=(k?1:-1)*rest*(.06+.16*hero);B[b].rotation.set(E.x+br*.01,0,E.z+(k?-1:1)*-.07*(up<.6?1:0));B[b-2].rotation.set(0,0,up>1?E.z*.16:0);B[f].rotation.set(e.rotation.x-.06-rest*(.12+.1*(k?sv:1-sv)+.12*hero),0,0);B[f+2].rotation.set(-.08,0,0);};
    arm(7,aR,9,eR,0);arm(8,aL,10,eL,1);
    // pieds à plat tant que la jambe est proche du sol
    [[17,lR,kR],[18,lL,kL]].forEach(([f,l,k])=>{const a=l.rotation.x+k.rotation.x;B[f].rotation.set(Math.max(-.5,Math.min(.75,-a*(k.rotation.x>.9?.25:.9)+(k.rotation.x>.5?.35:0))),0,0);if(U.foot){B[f].rotation.z=U.foot[f-17];B[f].rotation.y=(f===17?-1:1)*(.12+.08*hero)*rest;if((U.foot[2]>0)===(f===17)&&!hero)B[f].rotation.x-=.06*rest;}});
    if(K){const m=K.leg?1:-1,a=Math.abs(K.a)*K.w,r=B[17+K.leg].rotation;
      if(K.a>0){r.x=mix(r.x,-.12,a);r.y+=m*.6*a;}else if(K.a<0){r.x=mix(r.x,.6,a);r.y-=m*.5*a;r.z-=m*.25*a;}else r.x=mix(r.x,.55,K.w);}
    // le regard suit le ballon
    let yaw=Math.sin(t*.5+seed)*.1,pit=.04+br*.01;
    if(ballPos){const dx=ballPos.x-p.position.x,dz=ballPos.z-p.position.z,d=Math.hypot(dx,dz);let a=Math.atan2(dx,dz)-p.rotation.y;a=Math.atan2(Math.sin(a),Math.cos(a));
      if(Math.abs(a)<1.5){yaw+=Math.max(-.9,Math.min(.9,a));pit+=Math.max(-.35,Math.min(.6,Math.atan2(1.65-ballPos.y,Math.max(d,.8))*.8));}}
    const H=U.real;H.yaw=(H.yaw||0)+(yaw-(H.yaw||0))*.12;H.pit=(H.pit||0)+(pit-(H.pit||0))*.12;
    B[3].rotation.set(H.pit*.35,H.yaw*.4,0);B[4].rotation.set(H.pit*.6-.05*run,H.yaw*.55,0);
  }}
function makeEnv(renderer){
  const s=new THREE.Scene(),box=(x,y,z,w,h,d,c,i)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i)}));m.position.set(x,y,z);s.add(m);};
  const r=new THREE.Mesh(new THREE.SphereGeometry(50,16,12),new THREE.MeshBasicMaterial({color:0x1c2c40,side:THREE.BackSide}));s.add(r);
  box(0,-12,0,90,.5,90,0x1b3a22,1);[[-25,-20],[25,-20],[-25,20],[25,20]].forEach(([x,z])=>box(x,24,z,9,5,1.5,0xfff2dc,16));[-34,34].forEach(x=>box(x,0,0,1,14,60,0x5b6470,1));
  const g=new THREE.PMREMGenerator(renderer),t=g.fromScene(s,.03).texture;return t;}
function load(renderer){
  maxA=Math.min(8,renderer.capabilities.getMaxAnisotropy());ENV=makeEnv(renderer);
  const T=(n,e,c)=>new Promise((ok,no)=>{TEX[n]=new THREE.TextureLoader().load(DIR+n+e,ok,undefined,no);if(c)TEX[n].encoding=THREE.sRGBEncoding;TEX[n].anisotropy=maxA;});
  const c=document.createElement('canvas');c.width=c.height=2;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,2,2);TEX.white=new THREE.CanvasTexture(c);
  return Promise.all([fetch(DIR+'human_ao.json').then(r=>r.json()).then(a=>{AO=a;return fetch(DIR+'human.json');}).then(r=>r.json()),fetch(DIR+'human_geo.json').then(r=>r.json()).then(g=>{const t=atob(g.base64),u=new Uint8Array(g.octets);for(let i=0;i<u.length;i++)u[i]=t.charCodeAt(i);return u.buffer;}),T('skin_c','.jpg',1),T('skin_a','.jpg',1),T('cloth06_n','.jpg'),T('cloth06_ao','.jpg'),T('cloth02_n','.jpg'),T('cloth02_ao','.jpg'),T('boots','.jpg',1),
    ...['short01','brows','lashes','eye'].map(n=>T(n,'.webp',1))]).then(r=>{HD=r[0];BIN=r[1];ready=true;list.forEach(p=>{if(p.userData.dress)build(p);});return true;});}
return {list,load,dress,sync,register(p){list.push(p);},get ready(){return ready;},geo,bones,TEX,get HD(){return HD;},get ENV(){return ENV;},skinMat,clothMat,HAIRC,CUT};
})();
