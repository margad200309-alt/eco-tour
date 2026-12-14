/* ECU Tour: 3D steppe terrain behind the home page.
   A shader-displaced plane (steppe, Altai ridges, Gobi dunes) drawn as dark shaded
   ground with golden contour lines, plus drifting dust. All motion runs on the GPU;
   the CPU only updates a few uniforms per frame.
   Built into ../../js/terrain.js with esbuild (see src/README.md). */
import {
  WebGLRenderer, Scene, PerspectiveCamera, PlaneGeometry, ShaderMaterial, Mesh,
  BufferGeometry, Float32BufferAttribute, Points, AdditiveBlending, Color, Vector2
} from "three";

const canvas = document.getElementById("terrain");
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const small = matchMedia("(max-width: 760px)").matches || (navigator.hardwareConcurrency || 8) <= 4;

function start() {
  let renderer;
  try {
    renderer = new WebGLRenderer({ canvas, antialias: !small, alpha: false, powerPreference: "high-performance" });
  } catch (e) { document.documentElement.classList.add("no-webgl"); return; }

  const OBSIDIAN = new Color("#0d0f0e");
  renderer.setClearColor(OBSIDIAN, 1);
  let dpr = Math.min(devicePixelRatio || 1, small ? 1.25 : 1.5);
  renderer.setPixelRatio(dpr);

  const scene = new Scene();
  const camera = new PerspectiveCamera(42, 1, 0.1, 200);

  /* ---------- terrain ---------- */
  const seg = small ? 110 : 180;
  const geo = new PlaneGeometry(150, 150, seg, seg);
  geo.rotateX(-Math.PI / 2);

  const NOISE = /* glsl */`
    vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec2 mod289(vec2 x){return x-floor(x*(1.0/289.0))*289.0;}
    vec3 permute(vec3 x){return mod289(((x*34.0)+1.0)*x);}
    float snoise(vec2 v){
      const vec4 C=vec4(0.211324865405187,0.366025403784439,-0.577350269189626,0.024390243902439);
      vec2 i=floor(v+dot(v,C.yy)); vec2 x0=v-i+dot(i,C.xx);
      vec2 i1=(x0.x>x0.y)?vec2(1.0,0.0):vec2(0.0,1.0);
      vec4 x12=x0.xyxy+C.xxzz; x12.xy-=i1; i=mod289(i);
      vec3 p=permute(permute(i.y+vec3(0.0,i1.y,1.0))+i.x+vec3(0.0,i1.x,1.0));
      vec3 m=max(0.5-vec3(dot(x0,x0),dot(x12.xy,x12.xy),dot(x12.zw,x12.zw)),0.0); m=m*m; m=m*m;
      vec3 x=2.0*fract(p*C.www)-1.0; vec3 h=abs(x)-0.5; vec3 ox=floor(x+0.5); vec3 a0=x-ox;
      m*=1.79284291400159-0.85373472095314*(a0*a0+h*h);
      vec3 g; g.x=a0.x*x0.x+h.x*x0.y; g.yz=a0.yz*x12.xz+h.yz*x12.yw; return 130.0*dot(m,g);
    }
    float fbm(vec2 p){float s=0.0,a=0.5;for(int i=0;i<5;i++){s+=a*snoise(p);p*=2.03;a*=0.5;}return s;}
    float ridge(vec2 p){float s=0.0,a=0.5;for(int i=0;i<4;i++){s+=a*(1.0-abs(snoise(p)));p*=2.1;a*=0.5;}return s;}
    // height: rolling steppe near, Altai ridges far back, Gobi dunes to the side; uMorph shifts the mix with scroll
    float heightAt(vec2 p, float t, float morph){
      vec2 q=p*0.028+vec2(0.0,t*0.012);
      float steppe=fbm(q)*3.4;
      float far=smoothstep(-10.0,-60.0,p.y);
      float altai=pow(ridge(q*1.4+3.7),2.0)*17.0*far;
      float side=smoothstep(10.0,55.0,p.x+morph*20.0);
      float dunes=(sin(p.x*0.22+p.y*0.08+snoise(q*2.0)*2.0+t*0.05)*0.5+0.5)*2.4*side;
      float breathe=sin(t*0.15+p.x*0.04)*0.25;
      return steppe+altai*(0.7+morph*0.6)+dunes+breathe;
    }`;

  const uniforms = {
    uTime: { value: 0 }, uMorph: { value: 0 },
    uGold: { value: new Color("#c8a97e") }, uBase: { value: new Color("#26302a") }, uHaze: { value: new Color("#3a3122") }, uFog: { value: OBSIDIAN },
  };
  const terrainMat = new ShaderMaterial({
    uniforms,
    vertexShader: /* glsl */`
      uniform float uTime; uniform float uMorph;
      varying float vH; varying vec3 vPos; varying float vDist;
      ${NOISE}
      void main(){
        vec3 p=position; float h=heightAt(p.xz,uTime,uMorph); p.y+=h; vH=h; vPos=p;
        vec4 mv=modelViewMatrix*vec4(p,1.0); vDist=-mv.z; gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uGold; uniform vec3 uBase; uniform vec3 uFog; uniform vec3 uHaze;
      varying float vH; varying vec3 vPos; varying float vDist;
      void main(){
        vec3 n=normalize(cross(dFdx(vPos),dFdy(vPos)));
        float light=clamp(dot(n,normalize(vec3(-0.4,0.8,0.35))),0.0,1.0);
        vec3 col=uBase*(0.28+1.1*light)+vec3(0.035,0.028,0.018)*max(vH,0.0);
        col+=uGold*0.18*smoothstep(4.0,14.0,vH)*light;
        // golden contour lines, anti-aliased by screen-space derivative
        float c=vH*2.6; float fc=fract(c); float line=1.0-smoothstep(0.0,fwidth(c)*1.3,min(fc,1.0-fc));
        float cm=vH*0.32; float fm=fract(cm); float major=1.0-smoothstep(0.0,fwidth(cm)*1.6,min(fm,1.0-fm));
        // faint survey grid
        vec2 gq=vPos.xz/6.0; vec2 gf=fract(gq); vec2 gd=min(gf,1.0-gf)/max(fwidth(gq),vec2(1e-4));
        float grid=1.0-smoothstep(0.0,1.2,min(gd.x,gd.y));
        float near=1.0-smoothstep(20.0,90.0,vDist);
        col=mix(col,uGold,(line*0.32+major*0.6)*(0.45+0.55*near)+grid*0.06*near);
        float fog=smoothstep(18.0,110.0,vDist);
        vec3 fogc=mix(uFog,uHaze,smoothstep(60.0,110.0,vDist)*0.55);
        gl_FragColor=vec4(mix(col,fogc,fog),1.0);
      }`,
  });
  const terrain = new Mesh(geo, terrainMat);
  scene.add(terrain);

  /* ---------- drifting dust / mist particles ---------- */
  const N = reduce ? 0 : (small ? 450 : 1400);
  const pos = new Float32Array(N * 3), seed = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 110;
    pos[i * 3 + 1] = Math.random() * 16 + 1;
    pos[i * 3 + 2] = (Math.random() - 0.5) * 110 - 10;
    seed[i] = Math.random();
  }
  const pGeo = new BufferGeometry();
  pGeo.setAttribute("position", new Float32BufferAttribute(pos, 3));
  pGeo.setAttribute("seed", new Float32BufferAttribute(seed, 1));
  const pMat = new ShaderMaterial({
    uniforms: { uTime: uniforms.uTime, uGold: uniforms.uGold, uPx: { value: renderer.getPixelRatio() } },
    vertexShader: /* glsl */`
      uniform float uTime; uniform float uPx; attribute float seed; varying float vA;
      void main(){
        vec3 p=position; float t=uTime*(0.15+seed*0.25);
        p.x+=sin(t+seed*40.0)*2.0+uTime*0.35; p.y+=sin(t*0.7+seed*10.0)*0.8; p.z+=cos(t*0.6+seed*20.0)*1.5;
        p.x=mod(p.x+55.0,110.0)-55.0;
        vec4 mv=modelViewMatrix*vec4(p,1.0);
        vA=(0.25+0.75*seed)*smoothstep(90.0,20.0,-mv.z);
        gl_PointSize=(1.6+seed*3.2)*uPx*(30.0/-mv.z);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uGold; varying float vA;
      void main(){ float d=length(gl_PointCoord-0.5); float a=smoothstep(0.5,0.0,d)*vA*0.8; gl_FragColor=vec4(mix(uGold,vec3(1.0),0.35),a); }`,
    transparent: true, depthWrite: false, blending: AdditiveBlending,
  });
  if (N) scene.add(new Points(pGeo, pMat));

  /* ---------- camera: idle drift, lerped mouse parallax, scroll elevation ---------- */
  const mouse = new Vector2(), aim = new Vector2();
  let scrollP = 0, scrollEase = 0;
  if (!reduce && matchMedia("(pointer: fine)").matches) {
    addEventListener("pointermove", e => { mouse.set(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1); }, { passive: true });
  }
  const readScroll = () => { scrollP = Math.min(1, scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight)); };
  addEventListener("scroll", readScroll, { passive: true }); readScroll();

  function size() {
    const w = innerWidth, h = innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.fov = w < 760 ? 55 : 42; camera.updateProjectionMatrix();
  }
  addEventListener("resize", size); size();

  let t0 = performance.now(), running = true, raf = 0;
  // adaptive quality: if frames run slow, render fewer pixels until the page scrolls smoothly again
  let last = 0, acc = 0, n = 0;
  function adapt(now) {
    if (last) { acc += now - last; n++; }
    last = now;
    if (n === 45) {
      const avg = acc / n; acc = 0; n = 0;
      if (avg > 21 && dpr > 0.6) { dpr = Math.max(0.6, dpr - 0.25); renderer.setPixelRatio(dpr); size(); }
    }
  }
  function frame(now) {
    if (!reduce) adapt(now);
    const t = reduce ? 8 : (now - t0) / 1000;
    uniforms.uTime.value = t;
    aim.lerp(mouse, 0.04);
    scrollEase += (scrollP - scrollEase) * 0.06;
    uniforms.uMorph.value = scrollEase;
    const drift = reduce ? 0 : Math.sin(t * 0.08) * 1.6;
    camera.position.set(drift + aim.x * 2.4, 9 + scrollEase * 18 - aim.y * 0.9, 30 - scrollEase * 8);
    camera.lookAt(6 + aim.x * 1.5, 1 - scrollEase * 5, -20);
    renderer.render(scene, camera);
    if (running && !reduce) raf = requestAnimationFrame(frame);
  }
  if (reduce) {
    frame(performance.now());
    addEventListener("scroll", () => requestAnimationFrame(frame), { passive: true });
  } else {
    raf = requestAnimationFrame(frame);
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) { running = false; cancelAnimationFrame(raf); }
      else if (!running) { running = true; raf = requestAnimationFrame(frame); }
    });
  }
  canvas.classList.add("on");
}

if (canvas) {
  // start after first paint so the hero text and images are never held up
  const go = () => ("requestIdleCallback" in window ? requestIdleCallback(start, { timeout: 1200 }) : setTimeout(start, 200));
  document.readyState === "complete" ? go() : addEventListener("load", go, { once: true });
}
