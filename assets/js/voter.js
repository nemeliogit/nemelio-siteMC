/* Page Voter : pseudo gardé dans le navigateur, boutons de vote pré-remplis, compte à rebours par site,
   récompenses et lots lus dans donnees/vote.json et donnees/caisses.json. Aucun envoi vers un serveur de Nemelio. */
(function () {
  "use strict";
  var N = window.Nemelio, $ = function (s) { return document.querySelector(s); };
  var CLE_PSEUDO = "nemelio.pseudo", CLE_VOTES = "nemelio.votes";
  var MOTIF = /^[A-Za-z0-9_]{3,16}$/;

  function lire(cle, defaut) { try { return JSON.parse(localStorage.getItem(cle)) || defaut; } catch (e) { return defaut; } }
  function ecrire(cle, v) { try { localStorage.setItem(cle, JSON.stringify(v)); } catch (e) {} }

  // ---- Pseudo
  var form = $("[data-form-pseudo]"), champ = $("#pseudo"), aide = $("[data-pseudo-aide]");
  var pseudo = lire(CLE_PSEUDO, "");
  if (pseudo) champ.value = pseudo;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var v = champ.value.trim();
    if (v && !MOTIF.test(v)) { aide.textContent = "Ce pseudo n'est pas valide : 3 à 16 lettres, chiffres ou _."; aide.className = "aide erreur"; champ.focus(); return; }
    pseudo = v; ecrire(CLE_PSEUDO, v);
    aide.textContent = v ? "Retenu : " + v + ". Les sites qui le permettent l'auront déjà rempli." : "Pseudo effacé.";
    aide.className = "aide ok";
    afficherSites();
  });

  // ---- Sites de vote
  var sites = [], votes = lire(CLE_VOTES, {});
  function restant(site) {
    var t = votes[site.id]; if (!t) return 0;
    return Math.max(0, t + site.delai_heures * 3600e3 - Date.now());
  }
  function duree(ms) {
    var m = Math.ceil(ms / 60000), h = Math.floor(m / 60); m = m % 60;
    return h ? h + " h " + (m < 10 ? "0" : "") + m : m + " min";
  }
  function url(site) {
    var u = site.url_vote;
    if (u.indexOf("{pseudo}") === -1) return u;
    return pseudo ? u.replace("{pseudo}", encodeURIComponent(pseudo)) : u.replace(/[?&][^?&=]+=\{pseudo\}/, "");
  }
  function afficherSites() {
    var ul = $("[data-sites-vote]"), actifs = sites.filter(function (s) { return s.actif; });
    if (!actifs.length) {
      ul.innerHTML = '<li class="vide"><b>Les votes ouvrent avec le serveur public.</b><br><span class="discret">Nemelio est en bêta fermée : nous inscrirons le serveur sur ' + sites.length +
        ' sites de classement le jour de l\'ouverture. Ta place est déjà prête ici.</span></li>' +
        sites.map(function (s) { return '<li class="site attente"><span class="nom">' + N.echapper(s.nom) + '</span><span class="etat">Bientôt</span></li>'; }).join("");
      return;
    }
    ul.innerHTML = actifs.map(function (s) {
      var r = restant(s), pre = s.url_vote.indexOf("{pseudo}") !== -1;
      return '<li class="site' + (r ? " fait" : "") + '"><span class="nom">' + N.echapper(s.nom) +
        (pre ? '<small>pseudo pré-rempli</small>' : '<small>pseudo à taper sur le site</small>') + '</span>' +
        (r ? '<span class="etat" title="Tu pourras revoter sur ce site">Revote dans ' + duree(r) + '</span>'
           : '<a class="bouton petit" href="' + N.echapper(url(s)) + '" target="_blank" rel="noopener" data-vote="' + N.echapper(s.id) + '">Voter<span class="sr"> sur ' + N.echapper(s.nom) + ' (nouvel onglet)</span></a>') + "</li>";
    }).join("");
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-vote]"); if (!a) return;
    votes[a.getAttribute("data-vote")] = Date.now(); ecrire(CLE_VOTES, votes);
    setTimeout(afficherSites, 300);
  });
  setInterval(afficherSites, 60000);

  N.json("/donnees/vote.json").then(function (d) { sites = d.sites || []; afficherSites(); if (d.statistiques) statistiques(); })
    .catch(function () { $("[data-sites-vote]").innerHTML = '<li class="discret">Impossible de charger la liste des sites. Réessaie dans un instant.</li>'; });

  // ---- Récompenses et caisses
  var NOMS_CLES = {};
  N.json("/donnees/caisses.json").then(function (d) {
    d.caisses.forEach(function (c) { NOMS_CLES[c.id] = c.cle; });
    function cles(obj) { return Object.keys(obj || {}).map(function (k) { return obj[k] + " " + (NOMS_CLES[k] || k).toLowerCase(); }).join(", "); }
    function pieces(cmds) { var t = 0; (cmds || []).forEach(function (c) { var m = /pieces donner \{joueur\} (\d+)/.exec(c); if (m) t += +m[1]; }); return t; }
    function clesCmd(cmds) { var r = []; (cmds || []).forEach(function (c) { var m = /crate cle \{joueur\} (\w+) (\d+)/.exec(c); if (m) r.push(m[2] + " " + (NOMS_CLES[m[1]] || m[1]).toLowerCase()); }); return r.join(", "); }
    var cartes = [];
    cartes.push('<div class="toile-carte"><h3>À chaque vote</h3><p>' + cles(d.par_vote.cles) + (pieces(d.par_vote.commandes) ? " et " + pieces(d.par_vote.commandes) + " pièces" : "") + '.</p><p class="discret" style="margin:0">Un vote compte une fois toutes les ' + d.delai_heures + ' h par site.</p></div>');
    (d.paliers || []).forEach(function (p) {
      cartes.push('<div class="toile-carte"><h3>Tous les ' + p.tous + ' votes</h3><p>En plus : ' + cles(p.cles) + '.</p></div>');
    });
    var vp = d.vote_party;
    if (vp && vp.objectif) cartes.push('<div class="toile-carte"><h3>Vote party</h3><p>Tous les ' + vp.objectif + ' votes de la communauté, chaque joueur connecté reçoit ' +
      [pieces(vp.commandes) ? pieces(vp.commandes) + " pièces" : "", clesCmd(vp.commandes)].filter(Boolean).join(" et ") + '.</p></div>');
    $("[data-recompenses]").innerHTML = cartes.join("");

    $("[data-caisses]").innerHTML = d.caisses.map(function (c, i) {
      var max = Math.max.apply(null, c.lots.map(function (l) { return l.chance; }));
      return '<article class="cadre caisse apparait vu" style="--teinte:' + N.echapper(c.couleur) + '">' +
        '<img src="/assets/img/icones/caisse.svg" alt="" width="48" height="48" class="icone">' +
        '<h3>' + N.echapper(c.nom) + '</h3><p class="obtenir">' + N.echapper(c.obtenir) + '</p>' +
        '<table><caption class="sr">Lots de ' + N.echapper(c.nom) + '</caption><thead><tr><th scope="col">Lot</th><th scope="col">Chance</th></tr></thead><tbody>' +
        c.lots.map(function (l) {
          return '<tr' + (l.annonce ? ' class="rare"' : "") + '><td>' + N.echapper(l.nom) + '</td><td><span class="barre" style="--part:' + (l.chance / max * 100) + '%"></span>' + l.chance + ' %</td></tr>';
        }).join("") + "</tbody></table></article>";
    }).join("");
  }).catch(function () {});

  // ---- Statistiques du mois (affichées seulement si le fichier existe : voir docs/vote/STATISTIQUES.md)
  function statistiques() { N.json("/donnees/stats-vote.json").then(function (s) {
    var b = $("[data-stats-vote]"), c = $("[data-stats-contenu]");
    var html = '<div class="cadre chiffre"><b>' + (+s.votes_mois || 0) + '</b><span>votes ce mois-ci</span></div>';
    if (s.vote_party) html += '<div class="cadre chiffre"><b>' + (+s.vote_party.actuel || 0) + ' / ' + (+s.vote_party.objectif || 50) + '</b><span>vers la prochaine vote party</span><span class="jauge"><span style="width:' + Math.min(100, (s.vote_party.actuel / s.vote_party.objectif) * 100) + '%"></span></span></div>';
    if (s.meilleurs && s.meilleurs.length) html += '<div class="cadre"><h3>Meilleurs voteurs</h3><ol>' + s.meilleurs.slice(0, 5).map(function (m) { return "<li>" + N.echapper(m.pseudo) + " · " + (+m.votes) + "</li>"; }).join("") + "</ol></div>";
    c.innerHTML = html; b.hidden = false;
  }).catch(function () {}); }
})();
