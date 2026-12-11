/* Accueil : ciel étoilé, nuages qui dérivent, lucioles d'élio, parallaxe légère (souris et défilement).
   Rien ne bouge si le visiteur a demandé de réduire les animations. */
(function () {
  "use strict";
  var scene = document.querySelector(".scene");
  if (!scene) return;
  var calme = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Étoiles : dessinées une fois, scintillement très lent sur une poignée d'entre elles
  var canvas = scene.querySelector(".etoiles"), ctx = canvas.getContext("2d"), etoiles = [], dpr = Math.min(window.devicePixelRatio || 1, 2);
  function dimensionner() {
    var r = scene.getBoundingClientRect();
    canvas.width = r.width * dpr; canvas.height = r.height * dpr;
    canvas.style.width = r.width + "px"; canvas.style.height = r.height + "px";
    etoiles = [];
    var n = Math.round(r.width * r.height / 5200);
    for (var i = 0; i < n; i++) {
      var y = Math.pow(Math.random(), 1.6) * r.height * 0.85;
      etoiles.push({ x: Math.random() * r.width, y: y, t: Math.random() < 0.12 ? 2 : 1, a: 0.25 + Math.random() * 0.6, p: Math.random() * 6.28, e: Math.random() < 0.06 });
    }
    dessiner(0);
  }
  function dessiner(temps) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (var i = 0; i < etoiles.length; i++) {
      var s = etoiles[i], a = s.a;
      if (!calme && i % 5 === 0) a = s.a * (0.6 + 0.4 * Math.sin(temps / 1400 + s.p));
      ctx.fillStyle = s.e ? "rgba(157,240,230," + a + ")" : "rgba(237,227,204," + a + ")";
      ctx.fillRect(Math.round(s.x), Math.round(s.y), s.t, s.t);
    }
  }
  dimensionner();
  var attente;
  window.addEventListener("resize", function () { clearTimeout(attente); attente = setTimeout(dimensionner, 150); });

  if (calme) return;

  // Nuages pixel qui dérivent
  var nuages = [["nuage-1.svg", 22, 9, 0.55, 95], ["nuage-2.svg", 62, 6, 0.4, 120], ["nuage-3.svg", 38, 11, 0.7, 75], ["nuage-1.svg", 78, 5, 0.3, 140]];
  nuages.forEach(function (n, i) {
    var img = new Image();
    img.src = "/assets/img/" + n[0]; img.alt = ""; img.className = "nuage"; img.decoding = "async";
    img.style.top = n[1] + "%"; img.style.width = n[2] + "vw"; img.style.opacity = n[3];
    img.style.animationDuration = n[4] + "s"; img.style.animationDelay = (-n[4] * (0.15 + i * 0.22)) + "s";
    scene.appendChild(img);
  });

  // Lucioles d'élio
  var lucioles = scene.querySelector(".lucioles");
  for (var i = 0; i < 14; i++) {
    var l = document.createElement("span");
    l.className = "luciole";
    l.style.left = (45 + Math.random() * 50) + "%"; l.style.top = (30 + Math.random() * 60) + "%";
    l.style.animationDelay = (-Math.random() * 6) + "s"; l.style.animationDuration = (5 + Math.random() * 4) + "s";
    lucioles.appendChild(l);
  }

  // Scintillement des étoiles (léger : 1 image sur 3, arrêté hors écran)
  var visible = true, image = 0;
  new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(scene);
  (function boucle(t) { if (visible && (image++ % 3 === 0)) dessiner(t); requestAnimationFrame(boucle); })(0);

  // Parallaxe : souris (ordinateur) et défilement
  var calques = Array.prototype.slice.call(scene.querySelectorAll("[data-profondeur]"));
  var cible = { x: 0, y: 0 }, pos = { x: 0, y: 0 }, defil = 0, demande = false;
  if (window.matchMedia("(pointer: fine)").matches) {
    scene.addEventListener("pointermove", function (e) {
      var r = scene.getBoundingClientRect();
      cible.x = (e.clientX - r.left) / r.width - 0.5; cible.y = (e.clientY - r.top) / r.height - 0.5; planifier();
    });
    scene.addEventListener("pointerleave", function () { cible.x = 0; cible.y = 0; planifier(); });
  }
  window.addEventListener("scroll", function () { defil = Math.min(window.scrollY, 900); planifier(); }, { passive: true });
  function planifier() { if (!demande) { demande = true; requestAnimationFrame(appliquer); } }
  function appliquer() {
    demande = false;
    pos.x += (cible.x - pos.x) * 0.12; pos.y += (cible.y - pos.y) * 0.12;
    calques.forEach(function (c) {
      var p = parseFloat(c.getAttribute("data-profondeur"));
      c.style.transform = "translate3d(" + (-pos.x * 30 * p).toFixed(1) + "px," + (-pos.y * 20 * p - defil * p * 0.25).toFixed(1) + "px,0)";
    });
    if (Math.abs(cible.x - pos.x) > 0.002 || Math.abs(cible.y - pos.y) > 0.002) planifier();
  }
})();
