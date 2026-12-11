/* Nemelio · moteur 3D du site (WebGL 2, sans bibliothèque).
   Trois choses à l'écran : des scènes en blocs (format NVX1, voir outils/3d/voxels.py), des modèles animés
   (compagnons et naufragés, convertis depuis leurs .bbmodel par outils/3d/modeles.py), des particules.
   Une seule boucle d'affichage pour toutes les vues ; une vue hors de l'écran ne coûte rien.
   Mouvement réduit : l'horloge s'arrête, on ne redessine que sur un geste. */

const D2R = Math.PI / 180;
export const mouvementReduit = matchMedia("(prefers-reduced-motion: reduce)");

// ------------------------------------------------------------------ calcul matriciel (colonnes d'abord)
export const M4 = {
  id() { const m = new Float32Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; },
  mul(a, b, o = new Float32Array(16)) {
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      o[j * 4 + i] = a[i] * b[j * 4] + a[4 + i] * b[j * 4 + 1] + a[8 + i] * b[j * 4 + 2] + a[12 + i] * b[j * 4 + 3];
    }
    return o;
  },
  persp(fov, asp, n, f) {
    const t = 1 / Math.tan(fov / 2), m = new Float32Array(16);
    m[0] = t / asp; m[5] = t; m[10] = (f + n) / (n - f); m[11] = -1; m[14] = 2 * f * n / (n - f); return m;
  },
  vise(e, c, u = [0, 1, 0]) {
    let zx = e[0] - c[0], zy = e[1] - c[1], zz = e[2] - c[2]; let l = Math.hypot(zx, zy, zz); zx /= l; zy /= l; zz /= l;
    let xx = u[1] * zz - u[2] * zy, xy = u[2] * zx - u[0] * zz, xz = u[0] * zy - u[1] * zx; l = Math.hypot(xx, xy, xz); xx /= l; xy /= l; xz /= l;
    const yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    const m = new Float32Array(16);
    m[0] = xx; m[1] = yx; m[2] = zx; m[4] = xy; m[5] = yy; m[6] = zy; m[8] = xz; m[9] = yz; m[10] = zz;
    m[12] = -(xx * e[0] + xy * e[1] + xz * e[2]); m[13] = -(yx * e[0] + yy * e[1] + yz * e[2]); m[14] = -(zx * e[0] + zy * e[1] + zz * e[2]); m[15] = 1;
    return m;
  },
  trans(x, y, z) { const m = M4.id(); m[12] = x; m[13] = y; m[14] = z; return m; },
  ech(x, y = x, z = x) { const m = M4.id(); m[0] = x; m[5] = y; m[10] = z; return m; },
  rx(a) { const m = M4.id(), c = Math.cos(a), s = Math.sin(a); m[5] = c; m[6] = s; m[9] = -s; m[10] = c; return m; },
  ry(a) { const m = M4.id(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[2] = -s; m[8] = s; m[10] = c; return m; },
  rz(a) { const m = M4.id(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[1] = s; m[4] = -s; m[5] = c; return m; },
  // rotation de Blockbench (degrés, ordre ZYX : M = Rz · Ry · Rx)
  rzyx(x, y, z) { return M4.mul(M4.mul(M4.rz(z * D2R), M4.ry(y * D2R)), M4.rx(x * D2R)); },
};

// ------------------------------------------------------------------ shaders
const ENTETE = "#version 300 es\nprecision highp float;precision highp int;\n";
const COMMUN_FS = `
uniform vec3 u_ciel, u_sol, u_soleil, u_dirSoleil, u_brumeHaut, u_brumeBas;
uniform vec2 u_brume, u_ecran; uniform float u_ambiante, u_temps, u_opaque;
vec3 ciel(float y){ return mix(u_brumeBas, u_brumeHaut, clamp(y, 0., 1.)); }
vec3 brumer(vec3 c, float dist){ float f = smoothstep(u_brume.x, u_brume.y, dist); return mix(c, ciel(gl_FragCoord.y / u_ecran.y), f * u_opaque); }
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
`;

const VOX_VS = ENTETE + `
layout(location=0) in vec3 a_pos; layout(location=1) in uvec4 a_i; layout(location=2) in uvec4 a_j;
uniform mat4 u_vp, u_m; uniform float u_assemble, u_chute, u_temps; uniform lowp sampler2D u_pal;
out vec3 v_pos, v_monde; flat out uint v_dir, v_mat, v_lmat; out float v_ao, v_sol, v_lum, v_vis;
void main(){
  vec3 p = a_pos; v_pos = p;
  float ordre = float(a_j.x) / 255.;
  float t = clamp((u_assemble - ordre * .78) / .22, 0., 1.);
  float e = 1. - pow(1. - t, 3.);
  v_vis = t;
  p.y += (1. - e) * u_chute;
  uint fl = uint(texelFetch(u_pal, ivec2(int(a_i.y), 1), 0).a * 255. + .5);
  if ((fl & 8u) != 0u && (fl & 128u) != 0u) { float k = fract(a_pos.y + .001); p.x += sin(u_temps * 1.7 + a_pos.x * .9 + a_pos.z * .6) * .045 * k; }
  if ((fl & 8u) != 0u && (fl & 128u) == 0u && texelFetch(u_pal, ivec2(int(a_i.y), 0), 0).a * 255. > 9.5 && texelFetch(u_pal, ivec2(int(a_i.y), 0), 0).a * 255. < 10.5) {
    p.z += sin(u_temps * 1.2 + a_pos.y * .5 + a_pos.x * .3) * .12;
  }
  vec4 w = u_m * vec4(p, 1.); v_monde = w.xyz;
  gl_Position = u_vp * w;
  v_dir = a_i.x; v_mat = a_i.y; v_ao = float(a_i.z) / 3.; v_sol = float(a_i.w) / 3.;
  v_lmat = a_j.y; v_lum = float(a_j.z) / 15.;
}`;

const VOX_FS = ENTETE + COMMUN_FS + `
uniform lowp sampler2D u_pal; uniform mat4 u_m; uniform vec3 u_oeil; uniform float u_pass;
in vec3 v_pos, v_monde; flat in uint v_dir, v_mat, v_lmat; in float v_ao, v_sol, v_lum, v_vis;
out vec4 o;
const vec3 NS[6] = vec3[6](vec3(1,0,0),vec3(-1,0,0),vec3(0,1,0),vec3(0,-1,0),vec3(0,0,1),vec3(0,0,-1));
void main(){
  vec4 r0 = texelFetch(u_pal, ivec2(int(v_mat), 0), 0), r1 = texelFetch(u_pal, ivec2(int(v_mat), 1), 0), r2 = texelFetch(u_pal, ivec2(int(v_mat), 2), 0);
  vec3 c1 = r0.rgb, c2 = r1.rgb; int motif = int(r0.a * 255. + .5); uint fl = uint(r1.a * 255. + .5); float bruit = r2.r * 255. / 100.;
  bool translu = (fl & 2u) != 0u;
  if ((u_pass < .5) == translu) discard;
  vec3 N = NS[v_dir];
  vec3 px = v_pos * 16.; vec3 cel = floor(px - N * .02);
  vec2 uv = v_dir < 2u ? vec2(px.z, px.y) : v_dir < 4u ? vec2(px.x, px.z) : vec2(px.x, px.y);
  vec2 lu = mod(floor(uv), 16.);
  float n = h3(cel); float n2 = h3(cel * 1.7 + 11.);
  vec3 c = c1;
  if (motif == 1) { // planches
    float rangee = floor(uv.y / 4.); bool joint = mod(floor(uv.y), 4.) == 0. || mod(floor(uv.x) + rangee * 5., 12.) == 0.;
    c = joint ? c2 : c1 * (1. + (h3(vec3(rangee, floor(uv.x / 12.), cel.z)) - .5) * .12);
  } else if (motif == 2) { // briques
    float r = floor(uv.y / 4.); bool joint = mod(floor(uv.y), 4.) == 0. || mod(floor(uv.x) + mod(r, 2.) * 4., 8.) == 0.;
    c = joint ? c2 : c1;
  } else if (motif == 3) { // écorce
    float col = floor(uv.x / 2.); c = h3(vec3(col, floor(uv.y / 5.), cel.z + cel.x)) > .62 ? c2 : c1;
  } else if (motif == 4) { // cernes
    float d = max(abs(lu.x - 7.5), abs(lu.y - 7.5)); c = mod(floor(d), 3.) == 0. ? c2 : c1; if (d > 6.5) c = c2 * .85;
  } else if (motif == 5) { // feuilles
    c = n < .32 ? c2 : n > .9 ? c1 * 1.18 : c1;
  } else if (motif == 6) { // pavé
    vec3 b = floor((px + vec3(h3(floor(px / 5.)) * 3.)) / 5.); float k = h3(b);
    c = mix(c1, c2, step(.62, k)) * (1. + (k - .5) * .2); if (n > .86) c *= .8;
  } else if (motif == 7) { // minerai
    c = h3(floor(cel / 2.) + 7.) > .84 ? c2 * (1. + (n - .5) * .3) : c1;
  } else if (motif == 8) { // sable
    c = n2 > .82 ? c2 : c1;
  } else if (motif == 9) { // cristal
    float f = fract((uv.x + uv.y) / 9.); c = mix(c1, c2, smoothstep(.45, .55, f) * .7); if (n > .93) c = vec3(1.);
  } else if (motif == 10) { // toile
    c = mod(floor(uv.x) + floor(uv.y), 2.) == 0. ? c1 : c1 * .95; if (mod(floor(uv.y), 8.) == 0. && n > .3) c = c2;
  } else if (motif == 11) { // eau, lave
    float o2 = sin(uv.x * .35 + u_temps * 1.6) * cos(uv.y * .3 - u_temps * 1.1);
    c = mix(c1, c2, smoothstep(.35, .9, o2 * .5 + .5 + (n - .5) * .3));
  } else if (motif == 12) { // herbe (dessus)
    c = n > .78 ? c1 * 1.12 : n < .25 ? c1 * .9 : c1;
  } else if (motif == 13) { // terre
    c = n2 > .8 ? c2 : c1;
  } else if (motif == 14) { // neige
    c = n > .85 ? c2 : c1;
  } else if (motif == 15) { // métal
    c = lu.y > 13. ? c2 : c1 * (1. + (h3(vec3(floor(uv.y), 0., cel.x + cel.z)) - .5) * .1);
  }
  if ((fl & 16u) != 0u) { // côté du bloc d'herbe : bande d'herbe en haut, terre dessous
    if (v_dir == 3u) c = c2 * (1. + (n2 - .5) * .2);
    else if (v_dir != 2u) { float lim = 12. - floor(h3(vec3(floor(uv.x), cel.y, 3.)) * 3.); c = lu.y >= lim ? c1 * .92 : (n2 > .8 ? c2 * .82 : c2); }
  }
  c *= 1. + (n - .5) * bruit * .9;
  vec3 coul;
  if ((fl & 1u) != 0u) {
    float pulse = .85 + .15 * sin(u_temps * 2. + v_pos.x + v_pos.z);
    coul = c * (1.25 + .25 * pulse);
  } else {
    vec3 Nw = normalize(mat3(u_m) * N);
    float ao = mix(.38, 1., v_ao * v_ao);
    float hemi = Nw.y * .5 + .5;
    vec3 amb = mix(u_sol, u_ciel, hemi) * u_ambiante;
    float d = max(dot(Nw, u_dirSoleil), 0.);
    vec3 lum = amb * ao + u_soleil * d * v_sol * mix(.7, 1., v_ao);
    if (v_lmat != 255u) { vec3 lc = texelFetch(u_pal, ivec2(int(v_lmat), 0), 0).rgb; lum += lc * v_lum * v_lum * 1.3; c = mix(c, c * lc * 1.6, v_lum * .35); }
    coul = c * lum;
  }
  float a = 1.;
  if (translu) a = motif == 11 ? .78 : .62;
  coul = brumer(coul, distance(v_monde, u_oeil));
  o = vec4(coul * a * v_vis, a * v_vis);
  if (v_vis < .01) discard;
}`;

const MOD_VS = ENTETE + `
layout(location=0) in vec3 a_pos; layout(location=1) in vec2 a_uv; layout(location=2) in uvec4 a_i;
uniform mat4 u_vp, u_m, u_os[48];
out vec2 v_uv; out vec3 v_n, v_monde; flat out uint v_glow;
const vec3 NS[6] = vec3[6](vec3(1,0,0),vec3(-1,0,0),vec3(0,1,0),vec3(0,-1,0),vec3(0,0,1),vec3(0,0,-1));
void main(){
  mat4 b = u_m * u_os[a_i.y];
  vec4 w = b * vec4(a_pos, 1.); v_monde = w.xyz;
  gl_Position = u_vp * w; v_uv = a_uv; v_n = normalize(mat3(b) * NS[a_i.x]); v_glow = a_i.z;
}`;

const MOD_FS = ENTETE + COMMUN_FS + `
uniform sampler2D u_tex; uniform vec3 u_oeil; uniform float u_eclat, u_alpha;
in vec2 v_uv; in vec3 v_n, v_monde; flat in uint v_glow; out vec4 o;
void main(){
  vec4 t = texture(u_tex, v_uv); if (t.a < .1) discard;
  vec3 c = t.rgb;
  if (v_glow == 1u) { c *= 1.3; }
  else {
    float hemi = v_n.y * .5 + .5;
    vec3 lum = mix(u_sol, u_ciel, hemi) * u_ambiante + u_soleil * max(dot(v_n, u_dirSoleil), 0.) * .9;
    c *= lum;
  }
  c += u_eclat * vec3(.25, .55, .52);
  c = brumer(c, distance(v_monde, u_oeil));
  o = vec4(c * u_alpha, u_alpha);
}`;

const PART_VS = ENTETE + `
layout(location=0) in vec4 a_p; layout(location=1) in vec4 a_c;
uniform mat4 u_vp; uniform float u_temps, u_taille, u_haut; uniform vec3 u_centre, u_etendue;
out vec4 v_c;
void main(){
  float s = a_p.w;
  vec3 p = a_p.xyz;
  float t = u_temps * (.12 + fract(s * 7.31) * .16) + s;
  p.y = mod(p.y + t * u_haut, u_haut);
  p.x += sin(t * 1.7 + s * 6.28) * .6; p.z += cos(t * 1.3 + s * 3.1) * .6;
  vec3 w = u_centre + (p - vec3(0., u_haut * .5, 0.)) * u_etendue;
  gl_Position = u_vp * vec4(w, 1.);
  float vie = sin(fract(p.y / u_haut) * 3.14159);
  float scint = .55 + .45 * sin(u_temps * (2. + fract(s * 13.) * 4.) + s * 40.);
  v_c = vec4(a_c.rgb, a_c.a * vie * scint);
  gl_PointSize = clamp(u_taille * (.6 + fract(s * 3.7)) / gl_Position.w, 1., 7.);
}`;
const PART_FS = ENTETE + `in vec4 v_c; out vec4 o; void main(){ vec2 d = abs(gl_PointCoord - .5); if (max(d.x, d.y) > .5) discard; float k = 1. - max(d.x, d.y) * 1.2; o = vec4(v_c.rgb * v_c.a * k, 0.); }`;

const CIEL_VS = ENTETE + `out vec2 v; void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); v = p; gl_Position = vec4(p * 2. - 1., .9999, 1.); }`;
const CIEL_FS = ENTETE + COMMUN_FS + `uniform vec3 u_cielHaut, u_cielMilieu, u_cielBas; uniform float u_horizon; in vec2 v; out vec4 o;
void main(){ float y = v.y; vec3 c = y > u_horizon ? mix(u_cielMilieu, u_cielHaut, smoothstep(u_horizon, 1., y)) : mix(u_cielBas, u_cielMilieu, smoothstep(0., u_horizon, y));
 float g = h3(vec3(gl_FragCoord.xy, u_temps * 0.)) / 255.; o = vec4(c + g, 1.); }`;

const NUAGE_VS = ENTETE + `
layout(location=0) in vec3 a_cube; layout(location=1) in vec3 a_n; layout(location=2) in vec4 a_inst; layout(location=3) in vec2 a_taille;
uniform mat4 u_vp; uniform float u_temps, u_largeur, u_vitesse; uniform vec3 u_centre;
out vec3 v_n, v_monde; out float v_bord;
void main(){
  float x = mod(a_inst.x + u_temps * u_vitesse + u_largeur * .5, u_largeur) - u_largeur * .5;
  vec3 p = vec3(x, a_inst.y, a_inst.z) + a_cube * vec3(a_taille.x, a_inst.w, a_taille.y) + u_centre;
  v_bord = 1. - smoothstep(u_largeur * .36, u_largeur * .5, abs(x));
  v_n = a_n; v_monde = p; gl_Position = u_vp * vec4(p, 1.);
}`;
const NUAGE_FS = ENTETE + COMMUN_FS + `uniform vec3 u_oeil, u_nuage; uniform float u_alphaNuage; in vec3 v_n, v_monde; in float v_bord; out vec4 o;
void main(){ float l = v_n.y > .5 ? 1. : v_n.y < -.5 ? .72 : (abs(v_n.x) > .5 ? .86 : .92);
  vec3 c = u_nuage * l; float d = distance(v_monde, u_oeil); c = brumer(c, d); float a = u_alphaNuage * v_bord; o = vec4(c * a, a); }`;

function compiler(gl, vs, fs) {
  const p = gl.createProgram();
  for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + "\n" + src.split("\n").map((l, i) => i + 1 + ": " + l).join("\n"));
    gl.attachShader(p, s);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const inf = gl.getActiveUniform(p, i); const nom = inf.name.replace(/\[0\]$/, ""); u[nom] = gl.getUniformLocation(p, inf.name); }
  return { p, u };
}

// ------------------------------------------------------------------ ambiances (couleurs de la scène)
const hx = (c) => [parseInt(c.slice(1, 3), 16) / 255, parseInt(c.slice(3, 5), 16) / 255, parseInt(c.slice(5, 7), 16) / 255];
export const AMBIANCES = {
  crepuscule: { cielHaut: "#14203A", cielMilieu: "#3B4A78", cielBas: "#E39A62", horizon: .36, brumeHaut: "#5B5F86", brumeBas: "#D98E62",
    ciel: "#B7C6F0", sol: "#5A4632", soleil: "#FFD7A0", ambiante: .62, dirSoleil: [-.55, .55, .63], brume: [60, 160], nuage: "#F6D9C4" },
  jour: { cielHaut: "#3C7BD0", cielMilieu: "#8CC0EE", cielBas: "#DDEEF6", horizon: .4, brumeHaut: "#A9CDEF", brumeBas: "#DCEBF3",
    ciel: "#CFE3FF", sol: "#6E5A40", soleil: "#FFF2D6", ambiante: .7, dirSoleil: [-.45, .78, .43], brume: [70, 190], nuage: "#FFFFFF" },
  vitrine: { cielHaut: "#000000", cielMilieu: "#000000", cielBas: "#000000", horizon: .4, brumeHaut: "#000000", brumeBas: "#000000",
    ciel: "#D9E4FF", sol: "#6B5236", soleil: "#FFF0D2", ambiante: .74, dirSoleil: [-.45, .78, .43], brume: [1e4, 2e4], nuage: "#FFFFFF" },
  profondeurs: { cielHaut: "#000000", cielMilieu: "#000000", cielBas: "#000000", horizon: .4, brumeHaut: "#000000", brumeBas: "#000000",
    ciel: "#6E7CB8", sol: "#2A1E2E", soleil: "#C9B8FF", ambiante: .55, dirSoleil: [-.35, .8, .5], brume: [1e4, 2e4], nuage: "#FFFFFF" },
};
function normaliser(a) {
  const r = {}; for (const [k, v] of Object.entries(a)) r[k] = typeof v === "string" ? hx(v) : v;
  const d = r.dirSoleil, l = Math.hypot(...d); r.dirSoleil = d.map((x) => x / l); return r;
}

// ------------------------------------------------------------------ chargement des scènes en blocs (NVX1)
const cacheBin = new Map();
export function chargerBin(url) {
  if (!cacheBin.has(url)) cacheBin.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(url + " " + r.status); return r.arrayBuffer(); }).then((buf) => {
    // .nvz = NVX1 en gzip ; si le serveur l'a déjà décompressé (Content-Encoding), on reçoit directement NVX1
    const u = new Uint8Array(buf, 0, 2);
    return u[0] === 0x1f && u[1] === 0x8b ? new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer() : buf;
  }));
  return cacheBin.get(url);
}
const AXES = [[[0, 0, -1], [0, 1, 0]], [[0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, -1]], [[1, 0, 0], [0, 0, 1]], [[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]]];
export function lireNVX(buf) {
  const dv = new DataView(buf);
  if (String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3)) !== "NVX1") throw new Error("format NVX1 attendu");
  const nMat = dv.getUint8(5), nF = dv.getUint32(8, true);
  const b = []; for (let i = 0; i < 6; i++) b.push(dv.getInt16(12 + i * 2, true) / 16);
  const pal = new Uint8Array(nMat * 4 * 3);
  let o = 32;
  for (let i = 0; i < nMat; i++, o += 12) {
    pal.set([dv.getUint8(o), dv.getUint8(o + 1), dv.getUint8(o + 2), dv.getUint8(o + 6)], i * 4);
    pal.set([dv.getUint8(o + 3), dv.getUint8(o + 4), dv.getUint8(o + 5), dv.getUint8(o + 7)], (nMat + i) * 4);
    pal.set([dv.getUint8(o + 8), 0, 0, 255], (2 * nMat + i) * 4);
  }
  const pos = new Float32Array(nF * 12), info = new Uint8Array(nF * 16), info2 = new Uint8Array(nF * 16), idx = new Uint32Array(nF * 6);
  for (let f = 0; f < nF; f++, o += 20) {
    const x = dv.getInt16(o, true), y = dv.getInt16(o + 2, true), z = dv.getInt16(o + 4, true);
    const du = dv.getUint8(o + 6), dvv = dv.getUint8(o + 7), d = dv.getUint8(o + 8), m = dv.getUint8(o + 9);
    const ao = dv.getUint8(o + 10), so = dv.getUint8(o + 11), ordre = dv.getUint8(o + 12), lm = dv.getUint8(o + 13), lu = dv.getUint16(o + 14, true);
    const [U, V] = AXES[d];
    const coins = [[0, 0], [1, 0], [1, 1], [0, 1]];
    for (let k = 0; k < 4; k++) {
      const [a, c] = coins[k], q = f * 4 + k;
      pos[q * 3] = (x + U[0] * du * a + V[0] * dvv * c) / 16;
      pos[q * 3 + 1] = (y + U[1] * du * a + V[1] * dvv * c) / 16;
      pos[q * 3 + 2] = (z + U[2] * du * a + V[2] * dvv * c) / 16;
      info.set([d, m, (ao >> (k * 2)) & 3, (so >> (k * 2)) & 3], q * 4);
      info2.set([ordre, lm, (lu >> (k * 4)) & 15, 0], q * 4);
    }
    const a0 = ao & 3, a1 = (ao >> 2) & 3, a2 = (ao >> 4) & 3, a3 = (ao >> 6) & 3, q = f * 4;
    if (a0 + a2 < a1 + a3) idx.set([q + 1, q + 2, q + 3, q + 1, q + 3, q], f * 6);
    else idx.set([q, q + 1, q + 2, q, q + 2, q + 3], f * 6);
  }
  return { nMat, nF, pal, pos, info, info2, idx, bornes: { min: b.slice(0, 3), max: b.slice(3) } };
}

// ------------------------------------------------------------------ chargement des modèles animés
const cacheMod = new Map();
export function chargerModele(base) {
  if (!cacheMod.has(base)) {
    cacheMod.set(base, Promise.all([
      fetch(base + ".json").then((r) => r.json()),
      new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ko; i.src = base + ".png"; }),
    ]));
  }
  return cacheMod.get(base);
}
function catmull(p0, p1, p2, p3, s) { return .5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s * s * s); }
function valeur(ks, t) {
  const n = ks.length; if (t <= ks[0][0]) return ks[0].slice(1, 4); if (t >= ks[n - 1][0]) return ks[n - 1].slice(1, 4);
  let i = 0; while (ks[i + 1][0] < t) i++;
  const a = ks[i], b = ks[i + 1], s = (t - a[0]) / (b[0] - a[0] || 1);
  if (a[4] === 2) return a.slice(1, 4);
  if (a[4] === 1 && b[4] === 1) return [1, 2, 3].map((k) => a[k] + (b[k] - a[k]) * s);
  const p0 = ks[Math.max(0, i - 1)], p3 = ks[Math.min(n - 1, i + 2)];
  return [1, 2, 3].map((k) => catmull(p0[k], a[k], b[k], p3[k], s));
}

// ------------------------------------------------------------------ boucle commune
const vues = new Set();
let horloge = 0, avant = 0, tourne = false, fige = false;
/** Arrête l'horloge à une valeur (images fixes, affiches générées par outils/affiches.html). */
export function figerHorloge(v = 0) { fige = true; horloge = v; for (const vu of vues) vu.sale = true; demarrer(); }
function boucle(now) {
  const dt = Math.min(.05, (now - (avant || now)) / 1000); avant = now;
  if (!mouvementReduit.matches && !fige) horloge += dt;
  let encore = false;
  for (const v of vues) {
    if (!v.visible || document.hidden) continue;
    if ((mouvementReduit.matches || fige) && !v.sale) continue;
    v._image(horloge, fige ? 0 : dt, now); encore = true;
  }
  if (encore || vues.size) requestAnimationFrame(boucle); else tourne = false;
}
function demarrer() { if (!tourne) { tourne = true; avant = 0; requestAnimationFrame(boucle); } }
mouvementReduit.addEventListener?.("change", () => { for (const v of vues) v.sale = true; });

// ------------------------------------------------------------------ une vue (un canevas, un contexte)
export class Vue {
  constructor(canevas, { ambiance = "jour", ciel = false, fov = 30, qualite = 1, antialias = true } = {}) {
    const gl = canevas.getContext("webgl2", { antialias, alpha: !ciel, premultipliedAlpha: true, powerPreference: "high-performance" });
    if (!gl) throw new Error("WebGL 2 indisponible");
    this.gl = gl; this.c = canevas; this.ciel = ciel; this.fov = fov * D2R; this.qualite = qualite; this.qmax = qualite;
    this.amb = normaliser(AMBIANCES[ambiance]); this.objets = []; this.visible = false; this.sale = true; this.avantRendu = null;
    this.cam = { oeil: [30, 20, 30], cible: [0, 0, 0] }; this.chrono = [];
    this.pv = compiler(gl, VOX_VS, VOX_FS); this.pm = compiler(gl, MOD_VS, MOD_FS); this.pp = compiler(gl, PART_VS, PART_FS);
    if (ciel) this.pc = compiler(gl, CIEL_VS, CIEL_FS);
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE);
    this.ro = new ResizeObserver(() => this.taille()); this.ro.observe(canevas);
    this.io = new IntersectionObserver((e) => { this.visible = e[e.length - 1].isIntersecting; if (this.visible) { this.sale = true; demarrer(); } }, { rootMargin: "120px" });
    this.io.observe(canevas);
    this.taille(); vues.add(this); demarrer();
  }
  ambiance(nom) { this.amb = normaliser(typeof nom === "string" ? AMBIANCES[nom] : nom); this.sale = true; }
  taille() {
    const r = this.c.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2) * this.qualite;
    const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (this.c.width !== w || this.c.height !== h) { this.c.width = w; this.c.height = h; this.sale = true; }
    this.css = [r.width, r.height];
  }
  ajouter(o) { o.vue = this; o.init?.(this.gl); this.objets.push(o); this.sale = true; return o; }
  retirer(o) { this.objets = this.objets.filter((x) => x !== o); o.liberer?.(this.gl); this.sale = true; }
  matrices() {
    const asp = this.c.width / this.c.height;
    this.proj = M4.persp(this.fov, asp, .5, 600); this.vueM = M4.vise(this.cam.oeil, this.cam.cible);
    // décalage de l'image (en coordonnées d'écran -1..1) sans changer la perspective : sujet à droite, en haut…
    if (this.decalage) { this.proj[8] = -this.decalage[0]; this.proj[9] = -this.decalage[1]; }
    this.vp = M4.mul(this.proj, this.vueM);
  }
  /** Position à l'écran (pixels CSS) d'un point du monde, ou null s'il est derrière la caméra. */
  projeter(p) {
    const m = this.vp; if (!m) return null;
    const x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    if (w <= 0) return null;
    return [(x / w * .5 + .5) * this.css[0], (.5 - y / w * .5) * this.css[1]];
  }
  communs(prog, t) {
    const gl = this.gl, u = prog.u, a = this.amb;
    const set3 = (n, v) => u[n] && gl.uniform3fv(u[n], v);
    set3("u_ciel", a.ciel); set3("u_sol", a.sol); set3("u_soleil", a.soleil); set3("u_dirSoleil", a.dirSoleil);
    set3("u_brumeHaut", a.brumeHaut); set3("u_brumeBas", a.brumeBas); set3("u_oeil", this.cam.oeil);
    u.u_brume && gl.uniform2fv(u.u_brume, a.brume); u.u_ecran && gl.uniform2f(u.u_ecran, this.c.width, this.c.height);
    u.u_ambiante && gl.uniform1f(u.u_ambiante, a.ambiante); u.u_temps && gl.uniform1f(u.u_temps, t);
    u.u_opaque && gl.uniform1f(u.u_opaque, this.ciel ? 1 : 0); u.u_vp && gl.uniformMatrix4fv(u.u_vp, false, this.vp);
  }
  _image(t, dt, now) {
    const debut = performance.now();
    this.taille();
    this.avantRendu?.(t, dt);
    const gl = this.gl; gl.viewport(0, 0, this.c.width, this.c.height);
    this.matrices();
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    if (this.ciel) {
      gl.disable(gl.DEPTH_TEST); gl.useProgram(this.pc.p); this.communs(this.pc, t);
      const a = this.amb, u = this.pc.u;
      gl.uniform3fv(u.u_cielHaut, a.cielHaut); gl.uniform3fv(u.u_cielMilieu, a.cielMilieu); gl.uniform3fv(u.u_cielBas, a.cielBas); gl.uniform1f(u.u_horizon, a.horizon);
      gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.DEPTH_TEST);
    }
    // opaques, puis translucides, puis lueurs
    gl.disable(gl.BLEND); gl.depthMask(true);
    for (const o of this.objets) if (!o.cache) o.dessiner?.(this, t, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    for (const o of this.objets) if (!o.cache) o.dessiner?.(this, t, 1);
    gl.blendFunc(gl.ONE, gl.ONE);
    for (const o of this.objets) if (!o.cache) o.dessiner?.(this, t, 2);
    gl.depthMask(true); gl.disable(gl.BLEND);
    this.sale = false; this.images = (this.images || 0) + 1;
    if (this.images === 2) this.premiereImage?.();
    // qualité adaptative : si une image coûte trop, on baisse la résolution
    this.chrono.push(performance.now() - debut + (now ? 0 : 0)); if (this.chrono.length > 40) this.chrono.shift();
    if (this.chrono.length === 40) {
      const moy = this.chrono.reduce((s, x) => s + x, 0) / 40;
      if (moy > 14 && this.qualite > .55) { this.qualite = Math.max(.55, this.qualite - .15); this.chrono = []; }
      else if (moy < 5 && this.qualite < this.qmax) { this.qualite = Math.min(this.qmax, this.qualite + .1); this.chrono = []; }
    }
  }
  redessiner() { this.sale = true; demarrer(); }
  detruire() { vues.delete(this); this.ro.disconnect(); this.io.disconnect(); this.gl.getExtension("WEBGL_lose_context")?.loseContext(); }
}

// ------------------------------------------------------------------ objet : scène en blocs
export class Blocs {
  constructor(donnees, { position = [0, 0, 0], rotation = 0, echelle = 1, centrer = true, assemble = 1, chute = 14 } = {}) {
    this.d = donnees; this.position = position; this.rotation = rotation; this.echelle = echelle; this.assemble = assemble; this.chute = chute;
    const b = donnees.bornes; this.centre = centrer ? [(b.min[0] + b.max[0]) / 2, b.min[1], (b.min[2] + b.max[2]) / 2] : [0, 0, 0];
    this.taille = [b.max[0] - b.min[0], b.max[1] - b.min[1], b.max[2] - b.min[2]];
  }
  init(gl) {
    const d = this.d; this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    const tamp = (data, loc, n, type, entier) => {
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc);
      if (entier) gl.vertexAttribIPointer(loc, n, type, 0, 0); else gl.vertexAttribPointer(loc, n, type, false, 0, 0); return b;
    };
    this.tb = [tamp(d.pos, 0, 3, gl.FLOAT), tamp(d.info, 1, 4, gl.UNSIGNED_BYTE, true), tamp(d.info2, 2, 4, gl.UNSIGNED_BYTE, true)];
    this.ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, d.idx, gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    this.pal = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.pal);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, d.nMat, 3, 0, gl.RGBA, gl.UNSIGNED_BYTE, d.pal);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  }
  matrice() {
    const c = this.centre;
    return M4.mul(M4.mul(M4.trans(...this.position), M4.ry(this.rotation)), M4.mul(M4.ech(this.echelle), M4.trans(-c[0], -c[1], -c[2])));
  }
  dessiner(vue, t, passe) {
    if (passe === 2) return;
    const gl = vue.gl, p = vue.pv; gl.useProgram(p.p); vue.communs(p, t);
    gl.uniformMatrix4fv(p.u.u_m, false, this.matrice()); gl.uniform1f(p.u.u_assemble, this.assemble); gl.uniform1f(p.u.u_chute, this.chute);
    gl.uniform1f(p.u.u_pass, passe);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.pal); gl.uniform1i(p.u.u_pal, 0);
    gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.d.nF * 6, gl.UNSIGNED_INT, 0); gl.bindVertexArray(null);
  }
  liberer(gl) { this.tb.forEach((b) => gl.deleteBuffer(b)); gl.deleteBuffer(this.ib); gl.deleteVertexArray(this.vao); gl.deleteTexture(this.pal); }
}

// ------------------------------------------------------------------ objet : modèle animé (compagnon, naufragé)
export class Modele {
  constructor([json, image], { position = [0, 0, 0], rotation = 0, echelle = 1 / 16, animation = "idle" } = {}) {
    this.j = json; this.img = image; this.position = position; this.rotation = rotation; this.echelle = echelle;
    this.anims = Object.fromEntries(json.animations.map((a) => [a.nom, a]));
    this.jouer(animation); this.eclat = 0; this.alpha = 1; this.mats = new Float32Array(48 * 16);
  }
  jouer(nom, { boucle, puis } = {}) {
    const a = this.anims[nom]; if (!a) return false;
    this.anim = a; this.t0 = null; this.boucle = boucle ?? a.boucle; this.puis = puis; return true;
  }
  init(gl) {
    const j = this.j; this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    const tamp = (data, loc, n, type, entier) => {
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc);
      if (entier) gl.vertexAttribIPointer(loc, n, type, 0, 0); else gl.vertexAttribPointer(loc, n, type, false, 0, 0); return b;
    };
    this.n = j.pos.length / 3;
    this.tb = [tamp(new Float32Array(j.pos), 0, 3, gl.FLOAT), tamp(new Float32Array(j.uv), 1, 2, gl.FLOAT), tamp(new Uint8Array(j.info), 2, 4, gl.UNSIGNED_BYTE, true)];
    gl.bindVertexArray(null);
    this.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }
  poser(t) {
    if (this.t0 === null) this.t0 = t;
    let ta = t - this.t0; const a = this.anim;
    if (a) {
      if (ta >= a.duree) {
        if (this.boucle) ta %= a.duree || 1;
        else if (this.puis) { const p = this.puis; this.puis = null; this.jouer(p); this.t0 = t; ta = 0; }
        else ta = a.duree;
      }
    }
    const os = this.j.os, piste = a ? a.pistes : {};
    for (let i = 0; i < os.length; i++) {
      const b = os[i], p = piste[b.nom];
      let r = b.r, d = [0, 0, 0], s = null;
      if (p) {
        if (p.r) { const v = valeur(p.r, ta); r = [b.r[0] + v[0], b.r[1] + v[1], b.r[2] + v[2]]; }
        if (p.p) d = valeur(p.p, ta);
        if (p.s) s = valeur(p.s, ta);
      }
      let m = M4.mul(M4.trans(b.o[0] + d[0], b.o[1] + d[1], b.o[2] + d[2]), M4.rzyx(r[0], r[1], r[2]));
      if (s) m = M4.mul(m, M4.ech(s[0], s[1], s[2]));
      const g = b.p >= 0 ? M4.mul(this._g[b.p], m) : m;
      this._g[i] = g; this.mats.set(g, i * 16);
    }
  }
  matrice() {
    return M4.mul(M4.mul(M4.trans(...this.position), M4.ry(this.rotation)), M4.mul(M4.ech(this.echelle), M4.ry(Math.PI)));
  }
  /** Boîte englobante du modèle dans sa pose de repos, en unités du modèle (1/16 de bloc). */
  bornes() {
    this._g = this._g || []; const t0 = this.t0; this.t0 = null; this.poser(0); this.t0 = t0;
    const j = this.j, mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
    for (let v = 0, n = j.pos.length / 3; v < n; v++) {
      const g = this._g[j.info[v * 4 + 1]] || M4.id(), x = j.pos[v * 3], y = j.pos[v * 3 + 1], z = j.pos[v * 3 + 2];
      const q = [g[0] * x + g[4] * y + g[8] * z + g[12], g[1] * x + g[5] * y + g[9] * z + g[13], g[2] * x + g[6] * y + g[10] * z + g[14]];
      for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], q[k]); mx[k] = Math.max(mx[k], q[k]); }
    }
    return { min: mn, max: mx };
  }
  dessiner(vue, t, passe) {
    if (passe !== 0) return;
    this._g = this._g || []; this.poser(t);
    const gl = vue.gl, p = vue.pm; gl.useProgram(p.p); vue.communs(p, t);
    gl.uniformMatrix4fv(p.u.u_m, false, this.matrice()); gl.uniformMatrix4fv(p.u.u_os, false, this.mats);
    gl.uniform1f(p.u.u_eclat, this.eclat); gl.uniform1f(p.u.u_alpha, this.alpha);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.uniform1i(p.u.u_tex, 0);
    gl.disable(gl.CULL_FACE); gl.bindVertexArray(this.vao); gl.drawArrays(gl.TRIANGLES, 0, this.n); gl.bindVertexArray(null); gl.enable(gl.CULL_FACE);
  }
  liberer(gl) { this.tb.forEach((b) => gl.deleteBuffer(b)); gl.deleteVertexArray(this.vao); gl.deleteTexture(this.tex); }
}

// ------------------------------------------------------------------ objet : particules (éclats d'élio, lucioles)
export class Particules {
  constructor({ nombre = 120, centre = [0, 0, 0], etendue = [20, 10, 20], couleurs = ["#3CC8BE", "#9DF0E6"], taille = 60, haut = 10, alpha = .9, graine = 1 } = {}) {
    Object.assign(this, { nombre, centre, etendue, taille, haut, alpha });
    let s = graine * 9301 + 49297; const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
    this.p = new Float32Array(nombre * 4); this.c = new Float32Array(nombre * 4);
    const cs = couleurs.map(hx);
    for (let i = 0; i < nombre; i++) {
      this.p.set([r() - .5, r() * haut, r() - .5, r() * 100], i * 4);
      this.c.set([...cs[i % cs.length], alpha], i * 4);
    }
  }
  init(gl) {
    this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    for (const [loc, d] of [[0, this.p], [1, this.c]]) {
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 4, gl.FLOAT, false, 0, 0);
    }
    gl.bindVertexArray(null);
  }
  dessiner(vue, t, passe) {
    if (passe !== 2) return;
    const gl = vue.gl, p = vue.pp; gl.useProgram(p.p); vue.communs(p, t);
    gl.uniform1f(p.u.u_taille, this.taille * (vue.c.height / 900)); gl.uniform1f(p.u.u_haut, this.haut);
    gl.uniform3fv(p.u.u_centre, this.centre); gl.uniform3fv(p.u.u_etendue, [this.etendue[0], 1, this.etendue[2]]);
    gl.bindVertexArray(this.vao); gl.drawArrays(gl.POINTS, 0, this.nombre); gl.bindVertexArray(null);
  }
}

// ------------------------------------------------------------------ objet : mer de nuages (boîtes plates qui dérivent, comme en jeu)
export class Nuages {
  constructor({ centre = [0, -18, 0], largeur = 260, profondeur = 200, cellule = 12, hauteur = 4, seuil = .56, vitesse = 1.2, alpha = 1, graine = 3 } = {}) {
    Object.assign(this, { centre, largeur, vitesse, alpha });
    const inst = [], tailles = [];
    let s = graine; const r = (x, z) => { let n = (x * 374761393 + z * 668265263 + s * 2147483647) >>> 0; n = Math.imul(n ^ (n >>> 13), 1274126177) >>> 0; return ((n ^ (n >>> 16)) & 0xffff) / 65535; };
    const bruit = (x, z) => { const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi; const l = (a, b, t) => a + (b - a) * t * t * (3 - 2 * t);
      return l(l(r(xi, zi), r(xi + 1, zi), fx), l(r(xi, zi + 1), r(xi + 1, zi + 1), fx), fz); };
    const nx = Math.floor(largeur / cellule), nz = Math.floor(profondeur / cellule);
    for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {
      const v = bruit(i * .35, k * .35) * .7 + r(i, k) * .3;
      if (v > seuil) { inst.push(i * cellule - largeur / 2, (r(k, i) - .5) * 1.5, k * cellule - profondeur / 2, hauteur); tailles.push(cellule, cellule); }
    }
    this.inst = new Float32Array(inst); this.tailles = new Float32Array(tailles); this.n = inst.length / 4;
  }
  init(gl) {
    const v = [], n = [];
    const f = (p, nn) => { for (const i of [0, 1, 2, 0, 2, 3]) { v.push(...p[i]); n.push(...nn); } };
    f([[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]], [0, 1, 0]); f([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], [0, -1, 0]);
    f([[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], [0, 0, 1]); f([[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]], [0, 0, -1]);
    f([[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]], [1, 0, 0]); f([[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], [-1, 0, 0]);
    this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao);
    const tamp = (d, loc, k, div) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, k, gl.FLOAT, false, 0, 0); if (div) gl.vertexAttribDivisor(loc, 1); };
    tamp(new Float32Array(v), 0, 3); tamp(new Float32Array(n), 1, 3); tamp(this.inst, 2, 4, 1); tamp(this.tailles, 3, 2, 1);
    gl.bindVertexArray(null);
    this.prog = compiler(gl, NUAGE_VS, NUAGE_FS);
  }
  dessiner(vue, t, passe) {
    if (passe !== 1) return;
    const gl = vue.gl, p = this.prog; gl.useProgram(p.p); vue.communs(p, t);
    gl.uniform1f(p.u.u_largeur, this.largeur); gl.uniform1f(p.u.u_vitesse, this.vitesse); gl.uniform3fv(p.u.u_centre, this.centre);
    gl.uniform3fv(p.u.u_nuage, vue.amb.nuage); gl.uniform1f(p.u.u_alphaNuage, this.alpha);
    gl.depthMask(true);
    gl.bindVertexArray(this.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, this.n); gl.bindVertexArray(null);
    gl.depthMask(false);
  }
}

/* WebGL 2 avec une vraie carte graphique. Un rendu logiciel (SwiftShader, llvmpipe…) ferait tourner le processeur
   à plein pour rien : les affiches pré-rendues montrent la même chose. « ?3d » dans l'adresse force la 3D (essais, affiches). */
export function webglDisponible() {
  if (typeof DecompressionStream !== "function") return false;
  try {
    const c = document.createElement("canvas"), gl = c.getContext("webgl2");
    if (!gl) return false;
    const ext = gl.getExtension("WEBGL_debug_renderer_info");
    const rendu = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER) || "");
    const perdre = gl.getExtension("WEBGL_lose_context"); if (perdre) perdre.loseContext();
    if (/[?&]3d\b/.test(location.search)) return true;
    return !/swiftshader|llvmpipe|softpipe|software|basic render/i.test(rendu);
  } catch { return false; }
}
