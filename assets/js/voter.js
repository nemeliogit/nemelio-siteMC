/* Page Voter : pseudo gardé dans le navigateur, boutons de vote pré-remplis, compte à rebours par site,
   liste des sites lue dans donnees/vote.json (récompenses et caisses : générées par outils/construire.py). Aucun envoi vers un serveur de Nemelio. */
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
  // Le jeu ne récompense qu'un vote par site toutes les N heures (caisses.json) : revoter plus tôt ne rapporterait rien
  var DELAI_JEU = +$("[data-sites-vote]").getAttribute("data-delai-jeu") || 0;
  function restant(site) {
    var t = votes[site.id]; if (!t) return 0;
    return Math.max(0, t + Math.max(site.delai_heures, DELAI_JEU) * 3600e3 - Date.now());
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
      ul.innerHTML = '<li class="vide"><b>Les votes ouvrent avec le serveur public.</b><br><span class="discret">Nemelio est en bêta fermée : le serveur sera inscrit sur ' + sites.length +
        ' sites de classement le jour de l\'ouverture.</span></li>' +
        sites.map(function (s) { return '<li class="site attente"><span class="nom">' + N.echapper(s.nom) + '</span><span class="etat">Bientôt</span></li>'; }).join("");
      return;
    }
    ul.innerHTML = actifs.map(function (s) {
      var r = restant(s), pre = s.url_vote.indexOf("{pseudo}") !== -1;
      return '<li class="site' + (r ? " fait" : "") + '"><span class="nom">' + N.echapper(s.nom) +
        (pre ? '<small>pseudo pré-rempli</small>' : '<small>pseudo à taper sur le site</small>') + '</span>' +
        (r ? '<span class="etat" title="Ton prochain vote récompensé sur ce site">Revote dans ' + duree(r) + '</span>'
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

  // ---- Statistiques du mois (affichées seulement si le fichier existe : voir docs/vote/STATISTIQUES.md)
  function statistiques() { N.json("/donnees/stats-vote.json").then(function (s) {
    var b = $("[data-stats-vote]"), c = $("[data-stats-contenu]");
    var html = '<div class="cadre chiffre"><b>' + (+s.votes_mois || 0) + '</b><span>votes ce mois-ci</span></div>';
    if (s.vote_party) html += '<div class="cadre chiffre"><b>' + (+s.vote_party.actuel || 0) + ' / ' + (+s.vote_party.objectif || 50) + '</b><span>vers la prochaine vote party</span><span class="jauge"><span style="width:' + Math.min(100, (s.vote_party.actuel / s.vote_party.objectif) * 100) + '%"></span></span></div>';
    if (s.meilleurs && s.meilleurs.length) html += '<div class="cadre"><h3>Meilleurs voteurs</h3><ol>' + s.meilleurs.slice(0, 5).map(function (m) { return "<li>" + N.echapper(m.pseudo) + " · " + (+m.votes) + "</li>"; }).join("") + "</ol></div>";
    c.innerHTML = html; b.hidden = false;
  }).catch(function () {}); }
})();
