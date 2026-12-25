// SA Broking Marketing 3D cursor: a glossy arrow drawn live in WebGL. No libraries.
// Runs only with a real mouse or trackpad. Touch, reduced motion, high contrast and old browsers keep the normal cursor.
(() => {
  const mq = q => matchMedia(q).matches;
  if (!mq('(hover:hover) and (pointer:fine)') || mq('(prefers-reduced-motion:reduce)') || mq('(forced-colors:active)')) return;

  const SIZE = 132, TIP = 44, dpr = Math.min(3, (devicePixelRatio || 1) * 1.6);
  const box = document.createElement('div'), cv = document.createElement('canvas'), tag = document.createElement('span');
  box.className = 'cur3d'; box.setAttribute('aria-hidden', 'true');
  cv.width = cv.height = Math.round(SIZE * dpr);
  const gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return;

  const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const FS = `precision highp float;
uniform float R,S,K,L,P;uniform vec3 A;
mat2 r2(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float seg(vec2 p,vec2 a,vec2 b,inout float s){vec2 e=b-a,w=p-a;vec2 q=w-e*clamp(dot(w,e)/dot(e,e),0.,1.);
 bvec3 c=bvec3(p.y>=a.y,p.y<b.y,e.x*w.y>e.y*w.x);if(all(c)||all(not(c)))s=-s;return dot(q,q);}
float arrow(vec2 p){vec2 a=vec2(3.2,-4.4),b=vec2(10.4,-31.),c=vec2(15.6,-19.4),d=vec2(27.2,-14.2);float s=1.;
 float m=dot(p-a,p-a);m=min(m,seg(p,a,d,s));m=min(m,seg(p,b,a,s));m=min(m,seg(p,c,b,s));m=min(m,seg(p,d,c,s));return s*sqrt(m);}
float map(vec3 p){
 vec3 q=p;q.xy=r2(A.z)*q.xy;q.xz=r2(A.y)*q.xz;q.yz=r2(A.x)*q.yz;
 float d2=arrow(q.xy),i=clamp(-d2/6.4,0.,1.),e=(abs(q.z)-6.6*sqrt(i*(2.-i)+.0001))*.55;
 float a=max(d2,e);a+=max(0.,.9-abs(d2-e))*max(0.,.9-abs(d2-e))*.28;a-=2.;
 vec3 t=p;t.yz=r2(-.05+(A.x+.34)*1.2)*t.yz;t.xz=r2((A.y-.42)*1.2)*t.xz;
 float o=length(vec2(length(t.xy)-mix(15.,20.,L),t.z))-mix(4.6,3.4,L);
 return mix(a,o,K);}
vec3 nor(vec3 p){vec2 e=vec2(.06,-.06);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
vec3 env(vec3 d){
 vec3 c=mix(vec3(.004,.02,.13),vec3(.03,.2,.85),smoothstep(-.75,.75,d.y));
 c+=vec3(.42,.72,1.)*smoothstep(.62,.95,dot(d,normalize(vec3(-.62,.74,.1))))*.95;
 c+=vec3(1.)*smoothstep(.9,.97,dot(d,normalize(vec3(-.5,.8,.3))))*1.;
 c+=vec3(.25,.5,1.)*smoothstep(.55,.95,dot(d,normalize(vec3(.9,-.25,.25))))*.8;
 c+=vec3(.5,.75,1.)*exp(-pow((d.y+.18-d.x*.35)*7.,2.))*.28;return c;}
void main(){
 vec2 u=vec2(gl_FragCoord.x,gl_FragCoord.y)/R*${SIZE}.-vec2(${TIP}.,${SIZE - TIP}.);u/=S;
 vec3 o=vec3(u,60.),d=vec3(0.,0.,-1.);float t=0.,m=1e3,h=0.;
 for(int i=0;i<64;i++){h=map(o+d*t);m=min(m,h);if(h<.015||t>120.)break;t+=h*.82;}
 float px=${SIZE}./R/S;vec3 c=vec3(0.);float al=0.;
 if(h<.05){vec3 p=o+d*t,n=nor(p),r=normalize(reflect(d,n)+vec3((p.xy-vec2(13.,-13.))*.021*(1.-K),0.));float f=pow(1.-max(n.z,0.),3.);
  c=env(r)*(.72+.6*f)+vec3(.02,.09,.42)*(.35+.65*max(dot(n,normalize(vec3(-.4,.7,.6))),0.));
  c+=vec3(.55,.78,1.)*f*.5;c+=vec3(.1,.22,.5)*P;c=c/(1.+c*.18);c=pow(clamp(c,0.,1.),vec3(.86));al=1.;}
 else{al=1.-smoothstep(1.15-px*.5,1.15+px*.6,m);c=vec3(1.);}
 vec2 su=u-vec2(2.5,-5.);float sh=map(vec3(su,0.));float sa=.34*(1.-smoothstep(-3.,8.5,sh))*(1.-K*.5);
 float oa=al+sa*(1.-al);gl_FragColor=vec4(c*al+vec3(.01,.03,.14)*sa*(1.-al),oa);}`;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p');
  const at = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n), uR = U('R'), uS = U('S'), uK = U('K'), uL = U('L'), uP = U('P'), uA = U('A');

  box.append(cv, tag); document.body.append(box);
  const root = document.documentElement, REST = { x: -.34, y: .42, z: 0 };
  // Each value is a small spring: [now, speed, target, stiffness, damping]
  const spring = (v, k, c) => ({ v, s: 0, t: v, k, c });
  const s = { x: spring(REST.x, 190, 17), y: spring(REST.y, 190, 17), z: spring(0, 190, 17), size: spring(1.14, 330, 21), ring: spring(0, 260, 25), wide: spring(0, 260, 25), press: spring(0, 420, 32) };
  let mx = 0, my = 0, px = 0, py = 0, vx = 0, vy = 0, last = 0, raf = 0, on = false, mode = '', down = false, slow = 0;

  const LABEL = [['.case figure a, .mini', 'View'], ['.film .play', 'Play']];
  const PLAIN = 'input,textarea,select,option,video[controls],[contenteditable]';
  const look = el => {
    if (!el || !el.closest) return '';
    if (el.closest(PLAIN)) return 'plain';
    for (const [q, t] of LABEL) if (el.closest(q)) return t;
    return el.closest('a,button,summary,label,[role=button],[role=tab]') ? 'link' : '';
  };
  const setMode = m => {
    if (m === mode) return; mode = m;
    const word = m === 'View' || m === 'Play';
    root.classList.toggle('cur-plain', m === 'plain');
    box.classList.toggle('word', word); if (word) tag.textContent = m;
    s.ring.t = word ? 1 : 0; s.wide.t = word ? 1 : 0; s.size.t = m === 'link' ? 1.4 : word ? 1.5 : 1.14;
  };
  const place = () => { box.style.transform = `translate3d(${mx - TIP}px,${my - TIP}px,0)`; };
  const draw = () => {
    gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(uR, cv.width); gl.uniform1f(uS, s.size.v * (1 - s.press.v * .16)); gl.uniform1f(uK, Math.min(1, Math.max(0, s.ring.v)));
    gl.uniform1f(uL, Math.min(1, Math.max(0, s.wide.v))); gl.uniform1f(uP, Math.max(0, s.press.v)); gl.uniform3f(uA, s.x.v, s.y.v, s.z.v);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  const tick = now => {
    const gap = now - last, dt = Math.min(.032, gap / 1000 || .016); last = now;
    // Slower computers automatically get a lighter version
    slow = gap > 24 && gap < 200 ? slow + 1 : Math.max(0, slow - 1);
    if (slow > 14 && cv.width > SIZE) { cv.width = cv.height = Math.max(SIZE, Math.round(cv.width * .66)); slow = 0; }
    // Mouse speed leans the arrow into the direction of travel
    vx += ((mx - px) / dt - vx) * .35; vy += ((my - py) / dt - vy) * .35; px = mx; py = my;
    const lean = v => Math.max(-1, Math.min(1, v / 1500));
    s.x.t = REST.x + lean(vy) * .75; s.y.t = REST.y + lean(vx) * .85; s.z.t = lean(vx) * .22;
    s.press.t = down ? 1 : 0;
    let move = Math.abs(vx) + Math.abs(vy) > 4;
    for (const k in s) {
      const q = s[k];
      for (let i = 0; i < 2; i++) { q.s += ((q.t - q.v) * q.k - q.s * q.c) * dt / 2; q.v += q.s * dt / 2; }
      if (Math.abs(q.t - q.v) > .002 || Math.abs(q.s) > .01) move = true;
    }
    draw();
    raf = move && on ? requestAnimationFrame(tick) : 0;   // sleeps completely when the mouse is still
  };
  const wake = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  const show = v => { if (on === v) return; on = v; root.classList.toggle('cur-on', v); if (v) { px = mx; py = my; } };

  addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return show(false);
    mx = e.clientX; my = e.clientY; place(); show(true); setMode(look(e.target)); wake();
  }, { passive: true });
  addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { down = true; wake(); } }, { passive: true });
  for (const n of ['pointerup', 'pointercancel', 'dragend', 'blur']) addEventListener(n, () => { down = false; if (on) wake(); });
  // Whatever slides under a still mouse while scrolling is picked up too
  let q = 0; addEventListener('scroll', () => { if (on && !q) q = requestAnimationFrame(() => { q = 0; setMode(look(document.elementFromPoint(mx, my))); wake(); }); }, { passive: true, capture: true });
  root.addEventListener('mouseleave', () => show(false));
  // Give the normal cursor back if the graphics chip drops out
  cv.addEventListener('webglcontextlost', () => { show(false); box.remove(); root.classList.remove('cur-on'); on = null; });
  draw();
})();
