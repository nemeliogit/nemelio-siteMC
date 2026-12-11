/* Nemelio · script commun : menu, apparitions, copie de l'adresse, réglages du site (donnees/site.json). */
(function () {
  "use strict";
  var N = (window.Nemelio = window.Nemelio || {});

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

  // Menu sur téléphone
  var burger = document.querySelector(".burger"), nav = document.getElementById("nav");
  if (burger && nav) {
    burger.addEventListener("click", function () {
      var ouvert = burger.getAttribute("aria-expanded") === "true";
      burger.setAttribute("aria-expanded", String(!ouvert));
      burger.setAttribute("aria-label", ouvert ? "Ouvrir le menu" : "Fermer le menu");
      nav.classList.toggle("ouvert", !ouvert);
    });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) { burger.setAttribute("aria-expanded", "false"); nav.classList.remove("ouvert"); } });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("ouvert")) { burger.click(); burger.focus(); } });
  }

  // Apparitions au défilement
  var elts = document.querySelectorAll(".apparait");
  if ("IntersectionObserver" in window) {
    var obs = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("vu"); obs.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    elts.forEach(function (e) { obs.observe(e); });
  } else { elts.forEach(function (e) { e.classList.add("vu"); }); }

  // Copier l'adresse de jeu
  N.copier = function (texte, bouton) {
    function fini(ok) {
      if (!bouton) return;
      var avant = bouton.dataset.libelle || bouton.textContent;
      bouton.dataset.libelle = avant;
      bouton.textContent = ok ? "Copiée !" : "Copie impossible";
      bouton.classList.toggle("ok", ok);
      setTimeout(function () { bouton.textContent = avant; bouton.classList.remove("ok"); }, 2200);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texte).then(function () { fini(true); }, function () { fini(false); });
    } else {
      var t = document.createElement("textarea"); t.value = texte; t.setAttribute("readonly", ""); t.style.position = "absolute"; t.style.left = "-9999px";
      document.body.appendChild(t); t.select();
      try { fini(document.execCommand("copy")); } catch (e) { fini(false); }
      t.remove();
    }
  };
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copier]");
    if (b) N.copier(b.getAttribute("data-copier"), b);
  });

  // Réglages : bandeau bêta, liens de la communauté, état du serveur
  N.site.then(function (s) {
    if (s.statut !== "beta-fermee") document.querySelectorAll("[data-bandeau-beta]").forEach(function (b) { b.hidden = true; });
    var ul = document.querySelector("[data-liens-communaute]");
    if (ul) {
      var l = [];
      if (s.liens.discord) l.push('<li><a href="' + N.echapper(s.liens.discord) + '" rel="noopener">Discord</a></li>');
      if (s.liens.wiki) l.push('<li><a href="' + N.echapper(s.liens.wiki) + '" rel="noopener">Wiki</a></li>');
      l.push('<li><a href="/voter/">Voter pour le serveur</a></li>');
      if (!s.liens.discord) l.unshift('<li><span class="discret">Discord : bientôt</span></li>');
      ul.innerHTML = l.join("");
    }
    document.querySelectorAll("[data-si-discord]").forEach(function (el) {
      if (s.liens.discord) { el.hidden = false; if (el.tagName === "A") el.href = s.liens.discord; } else { el.hidden = true; }
    });
    var etat = document.querySelector("[data-etat-serveur]");
    if (etat && s.etat_serveur && s.etat_serveur.actif) {
      fetch(s.etat_serveur.api + encodeURIComponent(s.adresse_jeu)).then(function (r) { return r.json(); }).then(function (d) {
        etat.hidden = false;
        etat.classList.add(d.online ? "en-ligne" : "hors-ligne");
        etat.querySelector("[data-texte]").textContent = d.online
          ? "En ligne · " + (d.players ? d.players.online : 0) + " joueur" + (d.players && d.players.online > 1 ? "s" : "")
          : "Hors ligne pour le moment";
      }).catch(function () {});
    }
  }).catch(function () {});
})();
