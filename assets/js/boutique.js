/* Boutique : catalogue lu dans donnees/boutique.json ; paiement chez Tebex (API Headless, jeton PUBLIC seulement).
   Modes : apercu (achat impossible), test (bac à sable Tebex), reel. Aucune clé secrète ici ni dans le dépôt. */
(function () {
  "use strict";
  var N = window.Nemelio, $ = function (s, r) { return (r || document).querySelector(s); };
  var API = "https://headless.tebex.io/api/accounts/";
  var cat, choisi;
  var prix = function (p) { return p.toLocaleString("fr-FR", { style: "currency", currency: "EUR" }); };

  N.json("/donnees/boutique.json").then(function (d) {
    cat = d;
    var mode = $("[data-mode-boutique]");
    if (d.mode !== "reel") {
      mode.hidden = false;
      mode.innerHTML = d.mode === "test"
        ? "<strong>Mode test.</strong> Les paiements passent par le bac à sable de " + N.echapper(d.prestataire.nom) + " : aucune carte n'est débitée et rien n'est livré en jeu."
        : "<strong>La boutique ouvre bientôt.</strong> Le catalogue est visible pour te donner une idée ; les achats seront possibles à l'ouverture du serveur.";
    }
    document.querySelectorAll("[data-prestataire]").forEach(function (e) { e.textContent = d.prestataire.nom; });
  }).catch(function () {});

  var fen = $("[data-fenetre-achat]"), form = $("[data-form-achat]"), err = $("[data-achat-erreur]");
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-acheter]"); if (!b || !cat) return;
    choisi = cat.articles.filter(function (a) { return a.id === b.getAttribute("data-acheter"); })[0];
    $("[data-achat-titre]").textContent = choisi.nom;
    $("[data-achat-prix]").textContent = choisi.prix_libre ? "Montant libre" : prix(choisi.prix);
    $("[data-champ-don]").hidden = !choisi.prix_libre;
    var p = ""; try { p = JSON.parse(localStorage.getItem("nemelio.pseudo")) || ""; } catch (x) {}
    if (p && !$("#achat-pseudo").value) $("#achat-pseudo").value = p;
    err.textContent = "";
    if (fen.showModal) fen.showModal(); else fen.setAttribute("open", "");
  });

  form.addEventListener("submit", function (e) {
    if (e.submitter && e.submitter.value === "annuler") return;
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    if (cat.mode === "apercu" || !cat.prestataire.jeton_public || !choisi.tebex_id) {
      err.textContent = "Les achats ne sont pas encore ouverts. Reviens à l'ouverture du serveur !"; return;
    }
    payer($("#achat-pseudo").value.trim());
  });

  function appel(url, corps) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(corps) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.detail || j.title || r.status); return j; }); });
  }
  function payer(pseudo) {
    var bouton = $("[data-achat-payer]"); bouton.disabled = true; bouton.textContent = "Ouverture du paiement…";
    var base = location.origin, jeton = encodeURIComponent(cat.prestataire.jeton_public);
    appel(API + jeton + "/baskets", { complete_url: base + cat.prestataire.url_merci, cancel_url: base + cat.prestataire.url_annulation, complete_auto_redirect: true, username: pseudo })
      .then(function (panier) {
        var ident = panier.data.ident, corps = { package_id: choisi.tebex_id, quantity: 1 };
        if (choisi.prix_libre) corps.variable_data = { price: Math.max(2, Math.min(100, +$("#achat-montant").value || 2)) };
        return appel("https://headless.tebex.io/api/baskets/" + encodeURIComponent(ident) + "/packages", corps).then(function () { return panier; });
      })
      .then(function (panier) { location.href = panier.data.links.checkout; })
      .catch(function (x) { err.textContent = "Le paiement n'a pas pu s'ouvrir (" + x.message + "). Réessaie, ou préviens-nous."; bouton.disabled = false; bouton.textContent = "Continuer vers le paiement"; });
  }
})();
