// Gros plan façon télé : le joueur est net, le stade derrière lui est flou comme avec un téléobjectif.
window.Photo=(()=>{
'use strict';
let A=null,B=null,quad=null,qs=null,qc=null,w0=0,h0=0;
const F=`varying vec2 vU;uniform sampler2D t;uniform vec2 px;uniform float rad;
void main(){vec3 s=vec3(0.0);float n=0.0;for(int i=0;i<40;i++){float f=float(i)+.5,r=sqrt(f/40.0)*rad,a=f*2.39996;vec3 c=texture2D(t,vU+vec2(cos(a),sin(a))*r*px).rgb;float l=dot(c,vec3(.33));float w=.25+pow(l,4.0)*6.0;s+=c*w;n+=w;}gl_FragColor=vec4(s/n,1.0);}`;
function size(r){const v=r.getDrawingBufferSize(new THREE.Vector2()),w=Math.ceil(v.x/2),h=Math.ceil(v.y/2);if(w===w0&&h===h0)return;w0=w;h0=h;[A,B].forEach(t=>t&&t.dispose());
  const o={minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,encoding:THREE.sRGBEncoding};A=new THREE.WebGLRenderTarget(w,h,o);B=new THREE.WebGLRenderTarget(w,h,{...o,depthBuffer:false});}
function init(scene){qs=new THREE.Scene();qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
  quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:{t:{value:null},px:{value:new THREE.Vector2()},rad:{value:1}},vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.0,1.0);}',fragmentShader:F,depthTest:false,depthWrite:false,toneMapped:false}));quad.frustumCulled=false;qs.add(quad);
  scene.traverse(o=>{if(o.isLight)o.layers.enable(1);});}
function pass(r,src,dst,rad){const u=quad.material.uniforms;u.t.value=src.texture;u.px.value.set(1/w0,1/h0);u.rad.value=rad;r.setRenderTarget(dst);r.render(qs,qc);}
function render(r,scene,cam,who){
  if(!quad)init(scene);size(r);
  who.visible=false;r.setRenderTarget(A);r.render(scene,cam);who.visible=true;
  const k=h0/400;pass(r,A,B,9*k);pass(r,B,null,3.5*k);
  who.traverse(o=>o.layers.set(1));const bg=scene.background,ac=r.autoClear;scene.background=null;r.autoClear=false;r.clearDepth();cam.layers.set(1);
  r.render(scene,cam);cam.layers.set(0);who.traverse(o=>o.layers.set(0));scene.background=bg;r.autoClear=ac;}
return {render};
})();
