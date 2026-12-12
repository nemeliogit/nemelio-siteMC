/* Nemelio · script commun à toutes les pages (aucune bibliothèque).
   - menu, en-tête qui se cache au défilement, barre de lecture, emblème qui tourne avec la page
   - révélations (data-revele), titres mot à mot (data-mots), manifeste qui s'allume (data-allume)
   - ambiance : la couleur du fond suit la section lue (data-amb), en fondu
   - compteurs (data-compte), lueur qui suit le curseur sur les cartes
   - copie de l'adresse avec message, réglages de donnees/site.json (bêta, Discord, état du serveur)
   Si le visiteur réduit les animations, la classe .mvt n'est pas posée : tout est visible d'emblée. */
(function () {
  "use strict";
  var N = (window.Nemelio = window.Nemelio || {});
  var html = document.documentElement, body = document.body;
  var MVT = html.classList.contains("mvt");

  N.json = function (chemin) {
    return fetch(chemin, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(chemin + " : " + r.status);
      return r.json();
    });
  };
  N.echapper = function (t) {
    return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  N.site = N.json("/donnees/site.json");

  // ---------------------------------------------------------------- menu (téléphone)
  var burger = document.querySelector(".burger"), nav = document.getElementById("nav");
  function menu(ouvrir) {
    burger.setAttribute("aria-expanded", String(ouvrir));
    burger.setAttribute("aria-label", ouvrir ? "Fermer le menu" : "Ouvrir le menu");
    nav.classList.toggle("ouvert", ouvrir);
    body.classList.toggle("menu-ouvert", ouvrir);
  }
  if (burger && nav) {
    burger.addEventListener("click", function () { menu(burger.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) menu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("ouvert")) { menu(false); burger.focus(); } });
  }

  // ---------------------------------------------------------------- découpe des titres en mots
  function decouper(el, classeMot, fabrique) {
    var i = 0;
    (function parcourir(noeud, classes) {
      Array.prototype.slice.call(noeud.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (mot) {
            if (!mot) return;
            if (/^\s+$/.test(mot)) { frag.appendChild(document.createTextNode(mot)); return; }
            frag.appendChild(fabrique(mot, i++, classes));
          });
          noeud.replaceChild(frag, n);
        } else if (n.nodeType === 1 && n.tagName !== "BR") {
          parcourir(n, classes.concat(n.className ? [n.className] : []));
        }
      });
    })(el, []);
    return i;
  }
  document.querySelectorAll("[data-mots]").forEach(function (el) {
    decouper(el, "mot", function (mot, i) {
      var s = document.createElement("span"), d = document.createElement("span");
      s.className = "mot"; d.textContent = mot; d.style.setProperty("--i", i); s.appendChild(d); return s;
    });
    el.classList.add("coupe");
  });
  var allumes = [];
  document.querySelectorAll("[data-allume]").forEach(function (el) {
    decouper(el, "m", function (mot) { var s = document.createElement("span"); s.className = "m"; s.textContent = mot; return s; });
    // les mots des <span class="fort|elio"> gardent leur couleur
    el.querySelectorAll(".fort .m, .elio .m").forEach(function (m) { m.classList.add(m.parentNode.className); });
    allumes.push({ el: el, mots: el.querySelectorAll(".m") });
  });

  // ---------------------------------------------------------------- révélations
  function compter(el) {
    var fin = +el.getAttribute("data-compte"), t0 = null;
    if (!MVT || !fin) return;
    function pas(t) {
      if (t0 === null) t0 = t;
      var p = Math.min(1, (t - t0) / 1400), v = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(fin * v);
      if (p < 1) requestAnimationFrame(pas);
    }
    el.textContent = "0"; requestAnimationFrame(pas);
  }
  var aReveler = document.querySelectorAll("[data-revele], [data-mots]");
  if ("IntersectionObserver" in window && MVT) {
    var obs = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add("vu"); obs.unobserve(e.target);
        e.target.querySelectorAll("[data-compte]").forEach(compter);
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });
    aReveler.forEach(function (e) { obs.observe(e); });
  } else {
    aReveler.forEach(function (e) { e.classList.add("vu"); });
  }

  // ---------------------------------------------------------------- ambiance de la descente
  var fond = document.querySelector(".fond-scene");
  var AMB = { ciel: ["#1B2340", "rgba(91,95,134,.55)"], nuit: ["#0E1220", "rgba(42,50,86,.5)"], lagon: ["#0A191C", "rgba(60,200,190,.16)"],
    profondeurs: ["#0A0812", "rgba(140,90,220,.22)"], camp: ["#1C1712", "rgba(196,141,63,.18)"], crepuscule: ["#211B33", "rgba(227,154,98,.26)"],
    forge: ["#140907", "rgba(224,96,58,.2)"], tempete: ["#0D0C12", "rgba(120,110,140,.18)"] };
  function ambiance(nom) {
    var a = AMB[nom]; if (!a || !fond) return;
    fond.style.setProperty("--amb", a[0]); fond.style.setProperty("--lueur", a[1]);
  }
  ambiance(body.getAttribute("data-amb-page") || "nuit");
  var sections = document.querySelectorAll("[data-amb]");
  if (sections.length && "IntersectionObserver" in window) {
    var obsAmb = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) { if (e.isIntersecting) ambiance(e.target.getAttribute("data-amb")); });
    }, { rootMargin: "-48% 0px -48% 0px" });
    sections.forEach(function (s) { obsAmb.observe(s); });
  }
  N.ambiance = ambiance;

  // ---------------------------------------------------------------- défilement : en-tête, barre de lecture, emblème, sorties
  var entete = document.querySelector("[data-entete]"), barre = document.querySelector(".progression");
  var avant = window.scrollY, attente = false, sorties = document.querySelectorAll("[data-sortie], .ciel");
  function defiler() {
    attente = false;
    var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    if (entete) {
      entete.classList.toggle("defile", y > 24);
      var cache = y > 480 && y > avant + 4 && !body.classList.contains("menu-ouvert");
      if (y < avant - 4 || y < 480) cache = false;
      if (Math.abs(y - avant) > 4) entete.classList.toggle("cache", cache);
    }
    if (barre) barre.style.setProperty("--lu", h > 0 ? (y / h).toFixed(4) : 0);
    if (MVT) html.style.setProperty("--barre", (y * 0.12).toFixed(1) + "deg");
    sorties.forEach(function (s) {
      var r = s.getBoundingClientRect(), p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height)));
      if (MVT) s.style.setProperty("--sortie", p.toFixed(4));
    });
    allumes.forEach(function (a) {
      var r = a.el.getBoundingClientRect(), p = (innerHeight * 0.82 - r.top) / (r.height + innerHeight * 0.35);
      var n = Math.round(Math.min(1, Math.max(0, p)) * a.mots.length);
      for (var i = 0; i < a.mots.length; i++) a.mots[i].classList.toggle("on", i < n);
    });
    if (Math.abs(y - avant) > 4) avant = y;
  }
  window.addEventListener("scroll", function () { if (!attente) { attente = true; requestAnimationFrame(defiler); } }, { passive: true });
  window.addEventListener("resize", defiler);
  defiler();

  // ---------------------------------------------------------------- sommaire des pages de texte : la section lue est marquée
  var liensSommaire = document.querySelectorAll(".sommaire a[href^='#']");
  if (liensSommaire.length && "IntersectionObserver" in window) {
    var parId = {};
    liensSommaire.forEach(function (a) { parId[a.getAttribute("href").slice(1)] = a; });
    var obsSommaire = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        if (!e.isIntersecting) return;
        liensSommaire.forEach(function (a) { a.classList.remove("ici"); a.removeAttribute("aria-current"); });
        var a = parId[e.target.id]; if (a) { a.classList.add("ici"); a.setAttribute("aria-current", "location"); }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    Object.keys(parId).forEach(function (id) { var h = document.getElementById(id); if (h) obsSommaire.observe(h); });
  }

  // ---------------------------------------------------------------- lueur qui suit le curseur
  document.addEventListener("pointermove", function (e) {
    var c = e.target.closest && e.target.closest(".carte");
    if (!c) return;
    var r = c.getBoundingClientRect();
    c.style.setProperty("--mx", (e.clientX - r.left) + "px"); c.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true });

  // ---------------------------------------------------------------- copie de l'adresse
  var toast = document.querySelector("[data-toast]"), minuteur;
  N.message = function (texte) {
    if (!toast) return;
    toast.textContent = texte; toast.classList.add("vu");
    clearTimeout(minuteur); minuteur = setTimeout(function () { toast.classList.remove("vu"); }, 2600);
  };
  N.copier = function (texte, bouton) {
    function fini(ok) {
      N.message(ok ? "Adresse copiée : " + texte : "Copie impossible : sélectionne l'adresse à la main");
      if (bouton && ok) { bouton.classList.add("ok"); setTimeout(function () { bouton.classList.remove("ok"); }, 2200); }
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texte).then(function () { fini(true); }, function () { fini(false); });
    } else {
      var t = document.createElement("textarea"); t.value = texte; t.setAttribute("readonly", ""); t.style.position = "absolute"; t.style.left = "-9999px";
      body.appendChild(t); t.select();
      try { fini(document.execCommand("copy")); } catch (e) { fini(false); }
      t.remove();
    }
  };
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copier]");
    if (b) N.copier(b.getAttribute("data-copier"), b);
  });

  // ---------------------------------------------------------------- réglages du site
  N.site.then(function (s) {
    if (s.statut !== "beta-fermee") document.querySelectorAll("[data-bandeau-beta]").forEach(function (b) { b.hidden = true; });
    document.querySelectorAll("[data-statut]").forEach(function (b) { b.textContent = (s.statut_textes || {})[s.statut] || ""; });
    var ul = document.querySelector("[data-liens-communaute]");
    if (ul) {
      var l = [];
      if (s.liens.discord) l.push('<li><a href="' + N.echapper(s.liens.discord) + '" target="_blank" rel="noopener">Discord</a></li>');
      else l.push('<li><span class="discret">Discord : bientôt</span></li>');
      if (s.liens.instagram) l.push('<li><a href="' + N.echapper(s.liens.instagram) + '" target="_blank" rel="noopener">Instagram</a></li>');
      if (s.liens.wiki) l.push('<li><a href="' + N.echapper(s.liens.wiki) + '" rel="noopener">Wiki</a></li>');
      l.push('<li><a href="mailto:contact@nemelio.fr">contact@nemelio.fr</a></li>');
      ul.innerHTML = l.join("");
    }
    document.querySelectorAll("[data-si-discord]").forEach(function (el) {
      if (s.liens.discord) { el.hidden = false; if (el.tagName === "A") el.href = s.liens.discord; } else { el.hidden = true; }
    });
    if (s.etat_serveur && s.etat_serveur.actif) {
      fetch(s.etat_serveur.api + encodeURIComponent(s.adresse_jeu)).then(function (r) { return r.json(); }).then(function (d) {
        document.querySelectorAll(".fiche-serveur .reseau").forEach(function (r) {
          r.classList.remove("attente"); r.classList.toggle("hors-ligne", !d.online);
          r.title = d.online ? "En ligne · " + (d.players ? d.players.online : 0) + " joueur(s)" : "Hors ligne";
        });
        document.querySelectorAll("[data-statut]").forEach(function (b) {
          b.textContent = d.online ? (d.players ? d.players.online : 0) + " / " + (d.players ? d.players.max : "?") + " en ligne" : "Hors ligne pour le moment";
        });
      }).catch(function () {});
    }
  }).catch(function () {});
})();
