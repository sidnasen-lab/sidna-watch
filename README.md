# SIDNA WATCH V7 (PWA)

Application web installable pour Android et Windows, hebergee par GitHub Pages.

## Installation sur GitHub
1. Faites une sauvegarde de vos donnees dans l'application actuelle : **Donnees & admin > Exporter une sauvegarde complete**. Conservez le JSON en lieu sur.
2. Dans le depot `sidnasen-lab/sidna-watch`, ajoutez ou remplacez **index.html**, **collecteur.py**, **manuel.json**, **manifest.webmanifest**, **service-worker.js**, **icon-192.png**, **icon-512.png** et **README.md** a la racine.
3. Remplacez `.github/workflows/collecte.yml` par le fichier du ZIP (attention au chemin exact).
4. Dans GitHub > Actions, executez **Collecte SIDNA WATCH > Run workflow** et verifiez la coche verte.
5. Ouvrez https://sidnasen-lab.github.io/sidna-watch/ puis rechargez la page.

## Installer l'application
- Android (Chrome) : menu **trois points > Installer l'application** ou **Ajouter a l'ecran d'accueil**.
- Windows (Chrome ou Edge) : menu du navigateur > **Installer SIDNA WATCH** (ou icone d'installation dans la barre d'adresse).
- Si l'option n'apparait pas, verifiez que le site est en HTTPS, que le workflow est vert et rechargez la page.

## Limites importantes
- La PWA est une application installable, **pas** un APK Android ni un executable .exe Windows.
- Le mode hors connexion affiche les ressources deja chargees et les donnees locales. Les nouvelles collectes exigent Internet.
- La collecte GitHub Actions reste quotidienne a 07:00 UTC (07:00 a Dakar). Le navigateur consulte `collecte.json` a l'ouverture et toutes les 6 heures tant qu'il est ouvert.
- Seule la Banque mondiale est collectee automatiquement par `collecteur.py`. Les autres sources sont des liens ou saisies manuelles tant que des connecteurs autorises ne sont pas ajoutes.
- Les donnees de suivi sont dans le stockage local du navigateur/appareil : elles **ne se synchronisent pas** entre ordinateur et telephone. Utilisez les sauvegardes JSON pour les transferer.
- Ne publiez pas de NINEA, RCCM, numeros prives, dossiers administratifs ou sauvegardes contenant des donnees sensibles dans le depot public.
