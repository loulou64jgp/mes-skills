---
name: video-paroles-tiktok
description: Vidéo TikTok « paroles mot par mot » (1080×1920, sans son) : les mots apparaissent au rythme de la voix sur des fonds plats très colorés, typo éparpillée façon kinetic typography. Utiliser quand l'utilisateur du compte Repeat demande une vidéo de paroles (pas des slides, pas un vinyle).
---

# Vidéo paroles mot par mot (format « pop »)

Format validé par l'utilisateur le 02/12/2026 (référence : comptes flav.lyrics / SP3D audios). Lire aussi `../slides-lyrics-tiktok/COMPTE-REPEAT.md`.

## Le style (`scripts/pop.html`)
- Fonds plats aux couleurs de la pochette (demande de l'utilisateur) : les 1 à 3 teintes dominantes, chacune en version vive, profonde, pâle et moyenne, qui alternent à chaque groupe de mots. Option `"soft": true` : tons adoucis (saturation ≤ 52 %), à utiliser quand la pochette donne des couleurs criardes (cas de Last Christmas, rouge/vert). Par défaut : tons vifs. Pochette noir et blanc → gris. Ancienne palette fixe (bleu électrique, vert pomme…) dispo avec `"palette": "fixe"`.
- Texte blanc sur fonds soutenus, ton foncé de la même couleur sur fonds clairs.
- Un mot fort en très grand (Nimbus Sans Narrow, façon Helvetica Condensed), petits mots autour, parfois à la verticale, toujours dans l'ordre de lecture (avant le mot fort : au-dessus / à gauche ; après : en dessous / à droite).
- Chaque mot arrive avec un petit « pop » au moment où il est chanté. Titre — artiste en petit en bas, et toujours la signature @repeatmusique dessous (demande de l'utilisateur). Tout dans la zone visible TikTok (x 110–920, y 380–1500).
- Option `"snow": true` dans la config : neige qui tombe (flocons doux derrière le texte + quelques-uns devant). Faite pour Last Christmas ; à proposer pour les sons de Noël / d'hiver.
- Variante plus sobre : `scripts/sobre.html` (fond sombre / vif / clair tirés de la pochette, mot fort centré).
- **Pas de silhouettes de danseurs** : essayé avec Mixamo, abandonné par l'utilisateur.

## Étapes
1. Paroles : fournies par l'utilisateur (texte ou capture), jamais récupérées soi-même.
2. Début de chaque ligne : `python3 scripts/align.py <id_spotify> refrain.txt align.json` (titre, artistes, durée depuis Spotify ; minutage LRCLIB aligné vers par vers ; donne `starts` et `end`). Sinon, LRCLIB (voir `../video-vinyle-tiktok/scripts/make-video.js`) ou, mieux, un enregistrement d'écran Spotify (vue Paroles, son capté) : moment où chaque ligne passe en blanc ; la musique démarre quand l'audio sort du silence.
3. `python3 scripts/words.py entree.json mots.json` (voir l'en-tête du script). Avec `recording` + `recOffset`, les mots sont recalés sur la voix.
4. Config de rendu : `{"scene": "pop.html", "title", "artist", "coverPath", "words": [...], "end", "songStart"}` (songStart = début du morceau à t = 0 de la vidéo, ~0,5 s avant la 1re ligne), puis `node scripts/render.js config.json sortie.mp4` (≈ 1 min ; `--preview t1,t2,…` pour des images fixes). Polices : `apt-get install -y fonts-urw-base35`.
5. Envoyer la vidéo + l'instant où faire démarrer le son dans TikTok (= songStart). Si un enregistrement existe, faire aussi un aperçu avec son audio pour vérifier la synchro (à ne pas poster).
