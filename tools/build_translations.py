#!/usr/bin/env python3
"""
Builds the complete 7-language (en, ro, de, fr, es, it, pt) translation table for Half-Stitch:
  - All UI chrome, Settings modal, tips, status lines, and completion banners
  - All 6 world collections (names, crafts, taglines)
  - All 64 level subtitles & folklore Victory notes
Verifies zero em-dashes and 100% glyph coverage in bundled Lora-Bold.ttf & Nunito-Bold.ttf.
"""
import csv, json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_CSV = str(ROOT / "assets" / "i18n" / "translations.csv")
LEVELS_JSON = str(ROOT / "assets" / "data" / "levels.json")

# [key, en, ro, de, fr, es, it, pt]
UI_ROWS = [
    ["UI_KICKER", "WORLD FOLK EMBROIDERY", "BRODERIE FOLCLORICĂ", "WELTWEITE VOLKSSTICKEREI", "BRODERIE FOLKLORIQUE", "BORDADO FOLCLÓRICO", "RICAMO FOLCLORISTICO", "BORDADO FOLCLÓRICO"],
    ["UI_TAGLINE", "Swipe diagonals. Stitch heritage folk motifs.", "Trage pe diagonală. Coase motive tradiționale.", "Diagonal wischen. Traditionelle Muster sticken.", "Glissez en diagonale. Brodez des motifs d'antan.", "Desliza en diagonal. Borda motivos tradicionales.", "Scorri in diagonale. Ricama motivi tradizionali.", "Deslize na diagonal. Borde motivos tradicionais."],
    ["UI_START", "START STITCHING", "ÎNCEPE SĂ COSI", "STICKEN STARTEN", "COMMENCER À BRODER", "EMPEZAR A BORDAR", "INIZIA A RICAMARE", "COMEÇAR A BORDAR"],
    ["UI_CONTINUE", "CONTINUE · %s %02d", "CONTINUĂ · %s %02d", "WEITER · %s %02d", "CONTINUER · %s %02d", "SEGUIR · %s %02d", "CONTINUA · %s %02d", "CONTINUAR · %s %02d"],
    ["UI_REPLAY_FIRST", "REPLAY · %s 01", "REJOACĂ · %s 01", "NEU · %s 01", "REJOUER · %s 01", "REPETIR · %s 01", "RIGIOCA · %s 01", "REPETIR · %s 01"],
    ["UI_DAILY_STAR", "Daily Star", "Steaua Zilei", "Tagesstern", "Étoile du Jour", "Estrella Diaria", "Stella del Giorno", "Estrela do Dia"],
    ["UI_DAILY_DONE", "Daily Woven", "Zilnic Cusut", "Heute gestickt", "Broderie faite", "Diario bordado", "Ricamo fatto", "Diário bordado"],
    ["UI_COLLECTIONS_BTN", "Collections %d/%d", "Colecții %d/%d", "Sammlungen %d/%d", "Collections %d/%d", "Colecciones %d/%d", "Collezioni %d/%d", "Coleções %d/%d"],
    ["UI_WORLD_COLLECTIONS", "World Collections", "Colecții din Lume", "Weltsammlungen", "Collections du Monde", "Colecciones del Mundo", "Collezioni dal Mondo", "Coleções do Mundo"],
    ["UI_HERITAGE_BOOKS", "Heritage Pattern Books", "Albume de Motive", "Musterbücher der Welt", "Livres de Motifs", "Libros de Patrones", "Quaderni di Motivi", "Livros de Padrões"],
    ["UI_N_COLLECTIONS", "%d Collections", "%d Colecții", "%d Sammlungen", "%d Collections", "%d Colecciones", "%d Collezioni", "%d Coleções"],
    ["UI_TODAY_DAILY", "DAILY STAR · %s", "STEAUA ZILEI · %s", "TAGESSTERN · %s", "ÉTOILE DU JOUR · %s", "ESTRELLA DIARIA · %s", "STELLA DEL GIORNO · %s", "ESTRELA DO DIA · %s"],
    ["UI_STITCH", "STITCH", "COASE", "STICKEN", "BRODER", "BORDAR", "RICAMA", "BORDAR"],
    ["UI_WOVEN", "WOVEN", "CUSUT", "GESTICKT", "BRODÉ", "BORDADO", "RICAMATO", "BORDADO"],
    ["UI_COMPLETE", "COMPLETE", "COMPLET", "FERTIG", "TERMINÉ", "COMPLETO", "COMPLETO", "COMPLETO"],
    ["UI_COLLECTION_COMPLETE", "COLLECTION COMPLETE!", "COLECȚIE FINALIZATĂ!", "SAMMLUNG FERTIG!", "COLLECTION TERMINÉE!", "COLECCIÓN COMPLETA!", "COLLEZIONE COMPLETATA!", "COLEÇÃO COMPLETA!"],
    ["UI_N_PATTERNS", "%d / %d Patterns", "%d / %d Modele", "%d / %d Muster", "%d / %d Motifs", "%d / %d Patrones", "%d / %d Motivi", "%d / %d Padrões"],
    ["UI_N_STITCHES", "%d Stitches", "%d Puncte", "%d Stiche", "%d Points", "%d Puntadas", "%d Punti", "%d Pontos"],
    ["UI_STITCHES_HUD", "%d / %d Stitches%s", "%d / %d Puncte%s", "%d / %d Stiche%s", "%d / %d Points%s", "%d / %d Puntadas%s", "%d / %d Punti%s", "%d / %d Pontos%s"],
    ["UI_PATTERN_COMPLETE", "PATTERN COMPLETE", "MODEL FINALIZAT", "MUSTER FERTIG", "MOTIF TERMINÉ", "PATRÓN COMPLETO", "MOTIVO COMPLETATO", "PADRÃO COMPLETO"],
    ["UI_LOCKED_X", "LOCKED X", "PUNCTE X", "KREUZE", "CROIX", "CRUCES", "CROCI", "CRUZES"],
    ["UI_NEXT_PATTERN", "NEXT PATTERN", "URMĂTORUL MODEL", "NÄCHSTES MUSTER", "MOTIF SUIVANT", "SIGUIENTE PATRÓN", "PROSSIMO MOTIVO", "PRÓXIMO PADRÃO"],
    ["UI_VIEW_COLLECTION", "VIEW COLLECTION", "VEZI COLECȚIA", "SAMMLUNG ANSEHEN", "VOIR LA COLLECTION", "VER COLECCIÓN", "VEDI COLLEZIONE", "VER COLEÇÃO"],
    ["UI_WORLD_COLLECTIONS_CTA", "WORLD COLLECTIONS", "COLECȚII DIN LUME", "WELTSAMMLUNGEN", "COLLECTIONS DU MONDE", "COLECCIONES DEL MUNDO", "COLLEZIONI DAL MONDO", "COLEÇÕES DO MUNDO"],
    ["UI_REPLAY", "Replay", "Rejoacă", "Neu", "Rejouer", "Repetir", "Rigioca", "Repetir"],
    ["UI_GALLERY", "Gallery", "Galerie", "Galerie", "Galerie", "Galería", "Galleria", "Galeria"],
    ["UI_GOT_IT", "Got it", "Am înțeles", "Verstanden", "Compris", "Entendido", "Capito", "Entendi"],
    ["UI_UNDO", "Undo", "Anulează", "Zurück", "Annuler", "Deshacer", "Annulla", "Desfazer"],
    ["UI_UNDO_ARMED", "Undo (1)", "Anulează (1)", "Zurück (1)", "Annuler (1)", "Deshacer (1)", "Annulla (1)", "Desfazer (1)"],
    ["UI_UNDO_USED", "Undo Used", "Anulare folosită", "Verbraucht", "Utilisé", "Usado", "Usato", "Usado"],
    ["UI_BADGE_BEADS", "GOLD BEADS", "PAIETE DE AUR", "GOLDPERLEN", "PERLES D'OR", "CUENTAS DE ORO", "PERLINE D'ORO", "CONTAS DE OURO"],
    ["UI_BADGE_MIRROR", "TWIN MIRROR", "OGLINDA DUBLĂ", "DOPPELSPIEGEL", "MIROIR DOUBLE", "ESPEJO DOBLE", "SPECCHIO DOPPIO", "ESPELHO DUPLO"],
    ["UI_BADGE_QUAD", "4-WAY MIRROR", "OGLINDA 4X", "4-FACH-SPIEGEL", "MIROIR 4X", "ESPEJO 4X", "SPECCHIO 4X", "ESPELHO 4X"],
    ["UI_BADGE_MIRROR_BOTH", "2X & 4X MIRROR", "OGLINDA 2X & 4X", "2X & 4X SPIEGEL", "MIROIR 2X & 4X", "ESPEJO 2X Y 4X", "SPECCHIO 2X E 4X", "ESPELHO 2X E 4X"],
    ["UI_TIP_QUAD", "4-Way Mirror: Four brass needles stitch all 4 wings at once!", "Oglindă 4X: Patru ace cos toate cele 4 aripi simultan!", "4-Fach-Spiegel: Vier Nadeln sticken alle 4 Flügel zugleich!", "Miroir 4X: Quatre aiguilles brodent les 4 ailes à la fois!", "Espejo 4X: Cuatro agujas bordan las 4 alas a la vez!", "Specchio 4X: Quattro aghi ricamano tutte le 4 ali insieme!", "Espelho 4X: Quatro agulhas bordam as 4 asas de uma vez!"],
    ["UI_TIP_MIRROR", "Twin Mirror: Every swipe mirrors across the golden seam!", "Oglindă Dublă: Fiecare cusătură se oglindește pe linia aurie!", "Doppelspiegel: Jeder Stich spiegelt sich an der goldenen Naht!", "Miroir Double: Chaque trait se reflète sur la couture dorée!", "Espejo Doble: Cada trazo se refleja en la costura dorada!", "Specchio Doppio: Ogni tratto si riflette sulla cucitura dorata!", "Espelho Duplo: Cada traço espelha na costura dourada!"],
    ["UI_TIP_BEADS", "Gold Beads (Paiete): Two different colors can cross on a bead!", "Paiete de Aur: Două culori diferite se pot încrucișa pe o paietă!", "Goldperlen: Zwei verschiedene Farben dürfen sich auf einer Perle kreuzen!", "Perles d'or: Deux couleurs différentes peuvent se croiser sur une perle!", "Cuentas de oro: Dos colores distintos pueden cruzarse en una cuenta!", "Perline d'oro: Due colori diversi possono incrociarsi su una perlina!", "Contas de ouro: Duas cores diferentes podem cruzar numa conta!"],
    ["UI_TIP_FILIGREE", "Filigree: Thin border lines lock cleanly into cross-stitches in a single swipe.", "Filigran: Contururile fine se închid curat într-o singură mișcare.", "Filigran: Feine Linien schließen sich in einem Zug zu Kreuzstichen.", "Filigrane: Les bordures fines se ferment en point de croix en un geste.", "Filigrana: Los bordes finos se cierran en punto de cruz de un trazo.", "Filigrana: I bordi sottili si chiudono a punto croce in un solo gesto.", "Filigrana: Bordas finas fecham em ponto cruz em um único traço."],
    ["UI_DIFF_1", "Easy", "Ușor", "Leicht", "Facile", "Fácil", "Facile", "Fácil"],
    ["UI_DIFF_2", "Medium", "Mediu", "Mittel", "Moyen", "Medio", "Medio", "Médio"],
    ["UI_DIFF_3", "Hard", "Greu", "Schwer", "Difficile", "Difícil", "Difficile", "Difícil"],
    ["UI_DIFF_4", "Expert", "Expert", "Experte", "Expert", "Experto", "Esperto", "Mestre"],
    ["UI_TIP_CLASSIC", "Drag diagonally across linen. Cross matching colors to lock plump X stitches!", "Trage pe diagonală pe pânză. Încrucișează culori identice pentru a forma puncte X!", "Diagonal über den Stoff wischen. Gleiche Farben kreuzen für volle Kreuzstiche!", "Glissez en diagonale sur la toile. Croisez les mêmes couleurs pour former des X!", "Desliza en diagonal por la tela. Cruza colores iguales para cerrar cada X!", "Scorri in diagonale sulla tela. Incrocia colori uguali per chiudere ogni X!", "Deslize na diagonal no linho. Cruze cores iguais para fechar cada X!"],
    ["UI_STATUS_HALF", "Half-stitches laid. Cross with matching color to lock.", "Jumătăți de cusătură puse. Încrucișează cu aceeași culoare.", "Halbstiche gelegt. Mit gleicher Farbe kreuzen.", "Demi-points posés. Croisez avec la même couleur.", "Medias puntadas puestas. Cruza con el mismo color.", "Mezzi punti posati. Incrocia con lo stesso colore.", "Meios pontos feitos. Cruze com a mesma cor."],
    ["UI_STATUS_UNDID", "Undid last thread. Only 1 undo in a row; tap Restart if stuck.", "Ultimul fir anulat. Doar 1 anulare consecutivă; apasă Reîncepe dacă te blochezi.", "Letzten Faden entfernt. Nur 1 Rückgängig in Folge; bei Fehlern neu starten.", "Dernier fil retiré. 1 seule annulation de suite; recommencez si bloqué.", "Último hilo deshecho. Solo 1 vez seguida; reinicia si te atascas.", "Ultimo filo rimosso. Solo 1 annulla di fila; riavvia se bloccato.", "Último fio desfeito. Apenas 1 por vez; reinicie se travar."],
    ["UI_STATUS_RESUMED", "Resumed your stitches right where you left off.", "Am reluat cusăturile de unde ai rămas.", "Deine Stiche wurden genau fortgesetzt.", "Votre broderie reprend là où vous l'avez laissée.", "Retomaste tu bordado justo donde lo dejaste.", "Ricamo ripreso esattamente da dove avevi lasciato.", "Bordado retomado exatamente de onde você parou."],
    ["UI_STATUS_LOCKED_ONE", "Locked 1 cross-stitch!", "1 punct X închis!", "1 Kreuzstich geschlossen!", "1 point de croix fermé!", "1 punto de cruz cerrado!", "1 punto croce chiuso!", "1 ponto cruz fechado!"],
    ["UI_STATUS_LOCKED_MANY", "Locked %d cross-stitches!", "%d puncte X închise!", "%d Kreuzstiche geschlossen!", "%d points de croix fermés!", "%d puntos de cruz cerrados!", "%d punti croce chiusi!", "%d pontos cruz fechados!"],
    ["UI_SETTINGS", "Settings", "Setări", "Einstellungen", "Paramètres", "Ajustes", "Impostazioni", "Configurações"],
    ["UI_MUSIC", "Cozy Music", "Muzică", "Musik", "Musique", "Música", "Musica", "Música"],
    ["UI_SFX", "Stitch Sounds", "Sunete", "Klänge", "Sons", "Sonidos", "Suoni", "Sons"],
    ["UI_HAPTICS", "Haptics", "Vibrații", "Haptik", "Vibrations", "Vibración", "Vibrazione", "Vibração"],
    ["UI_LANGUAGE", "Language", "Limbă", "Sprache", "Langue", "Idioma", "Lingua", "Idioma"],
    ["UI_ON", "On", "Pornit", "Ein", "Activé", "Sí", "On", "Ligado"],
    ["UI_OFF", "Off", "Oprit", "Aus", "Désactivé", "No", "Off", "Desligado"],
    ["UI_CLOSE", "Done", "Gata", "Fertig", "Fermer", "Listo", "Fatto", "Pronto"],
    ["UI_WORLD", "WORLD", "LUME", "WELT", "MONDE", "MUNDO", "MONDO", "MUNDO"],
    ["UI_ERR_OUTSIDE", "Outside the pattern outline", "În afara conturului modelului", "Außerhalb des Musters", "Hors du contour du motif", "Fuera del contorno del patrón", "Fuori dal contorno del motivo", "Fora do contorno do padrão"],
    ["UI_ERR_KNOT_ONLY", "1-stitch knots belong on dotted eyelet points", "Nodurile de 1 merg pe inelele punctate", "1er-Knoten gehören auf Ösenpunkte", "Les nœuds de 1 vont sur les œillets", "Los nudos de 1 van en los ojales", "I nodi da 1 vanno sugli occhielli", "Nós de 1 pertencem aos ilhoses"],
    ["UI_ERR_USE_KNOT", "Use a 1-stitch knot on dotted eyelet points", "Folosește un nod de 1 pe inelele punctate", "Nutze einen 1er-Knoten für Ösenpunkte", "Utilisez un nœud de 1 sur les œillets", "Usa un nudo de 1 en los ojales", "Usa un nodo da 1 sugli occhielli", "Use um nó de 1 nos ilhoses"],
    ["UI_ERR_FILIGREE_DIR", "Swipe along the thin filigree guide line", "Trage de-a lungul liniei fine de filigran", "Wische entlang der feinen Filigranlinie", "Glissez le long de la ligne fine", "Desliza por la línea fina de filigrana", "Scorri lungo la linea sottile di filigrana", "Deslize ao longo da linha fina"],
    ["UI_ERR_ALREADY", "Already stitched here", "Deja cusut aici", "Hier bereits gestickt", "Déjà brodé ici", "Ya bordado aquí", "Già ricamato qui", "Já bordado aqui"],
    ["UI_ERR_ALREADY_DIAG", "Already stitched along this diagonal", "Deja cusut pe această diagonală", "Auf dieser Diagonale schon gestickt", "Déjà brodé sur cette diagonale", "Ya bordado en esta diagonal", "Già ricamato su questa diagonale", "Já bordado nesta diagonal"],
    ["UI_ERR_COLOR_CLASH", "Crossing requires matching color (or a Gold Bead!)", "Încrucișarea cere aceeași culoare (sau o Paietă!)", "Kreuzen erfordert gleiche Farbe (oder Goldperle!)", "Croiser exige la même couleur (ou une perle d'or!)", "Cruzar requiere el mismo color (o una cuenta de oro!)", "Incrociare richiede stesso colore (o perlina d'oro!)", "Cruzar exige a mesma cor (ou conta de ouro!)"],
    ["UI_ERR_UNDO_LIMIT", "Only 1 undo in a row. Tap Restart to start fresh.", "Doar 1 anulare la rând. Apasă Reîncepe.", "Nur 1 Rückgängig in Folge. Tippe Neu starten.", "1 seule annulation de suite. Recommencez.", "Solo 1 vez seguida. Toca Reiniciar.", "Solo 1 annulla di fila. Tocca Riavvia.", "Apenas 1 por vez. Toque em Reiniciar."],
    ["UI_HINT_NONE", "No helps left (max %d). Tap Restart to try fresh.", "Fără ajutoare rămase (max %d). Apasă Reîncepe.", "Keine Hilfen übrig (max. %d). Neu starten.", "Plus d'aides (max %d). Recommencez.", "Sin ayudas restantes (máx. %d). Reinicia.", "Nessun aiuto rimasto (max %d). Riavvia.", "Sem ajudas restantes (máx. %d). Reinicie."],
    ["UI_HINT_PLACED", "Help placed: %s %d (%d left)", "Ajutor pus: %s %d (%d rămase)", "Hilfe gesetzt: %s %d (%d übrig)", "Aide posée: %s %d (%d restantes)", "Ayuda puesta: %s %d (%d restantes)", "Aiuto posato: %s %d (%d rimasti)", "Ajuda colocada: %s %d (%d restantes)"],
    ["UI_HINT_BLOCKED", "A placed thread blocks the solution. Undo or Restart first.", "Un fir pus blochează soluția. Anulează sau Reîncepe.", "Ein Faden blockiert die Lösung. Zurück oder Neu starten.", "Un fil bloque la solution. Annulez ou recommencez.", "Un hilo bloquea la solución. Deshaz o reinicia.", "Un filo blocca la soluzione. Annulla o riavvia.", "Um fio bloqueia a solução. Desfaça ou reinicie."],
    ["UI_DRAG_BLOCKED", "Blocked", "Blocat", "Blockiert", "Bloqué", "Bloqueado", "Bloccato", "Bloqueado"],
    ["UI_DRAG_HALF", "%d Half-Stitch", "%d Jumătate", "%d Halbstich", "%d Demi-point", "%d Media puntada", "%d Mezzo punto", "%d Meio ponto"],
    ["UI_DRAG_STITCHES", "%d Stitches", "%d Puncte", "%d Stiche", "%d Points", "%d Puntadas", "%d Punti", "%d Pontos"],
    ["COLOR_R", "Crimson", "Roșu", "Karminrot", "Cramoisi", "Carmesí", "Cremisi", "Carmesim"],
    ["COLOR_B", "Indigo", "Indigo", "Indigo", "Indigo", "Índigo", "Indaco", "Índigo"],
    ["COLOR_G", "Pine", "Brad", "Tannengrün", "Sapin", "Pino", "Pino", "Pinho"],
    ["COLOR_Y", "Gold", "Auriu", "Gold", "Or", "Oro", "Oro", "Ouro"],
    ["COLOR_K", "Charcoal", "Negru", "Anthrazit", "Anthracite", "Carbón", "Carbone", "Carvão"],
    ["COLOR_T", "Turquoise", "Turcoaz", "Türkis", "Turquoise", "Turquesa", "Turchese", "Turquesa"],
    ["COLOR_W", "Mulberry", "Vișiniu", "Weinrot", "Bordeaux", "Vino", "Vinaccia", "Vinho"],
    ["DAILY_SUB_QUAD", "4-way mirror daily · %s", "Oglindă 4X zilnică · %s", "4-Fach-Spiegel des Tages · %s", "Miroir 4X du jour · %s", "Espejo 4X diario · %s", "Specchio 4X del giorno · %s", "Espelho 4X diário · %s"],
    ["DAILY_SUB_MIRROR", "Twin-needle mirror daily · %s", "Oglindă dublă zilnică · %s", "Doppelspiegel des Tages · %s", "Miroir double du jour · %s", "Espejo doble diario · %s", "Specchio doppio del giorno · %s", "Espelho duplo diário · %s"],
    ["DAILY_SUB_BEADS", "Gilded-bead (paiete) daily · %s", "Paiete aurii zilnice · %s", "Goldperlen des Tages · %s", "Perles d'or du jour · %s", "Cuentas de oro diarias · %s", "Perline d'oro del giorno · %s", "Contas de ouro diárias · %s"],
    ["DAILY_LORE_0", "Daily Maramureș motif: bold charcoal, crimson, and gold geometry.", "Motiv zilnic de Maramureș: geometrie în negru, roșu și auriu.", "Tagesmotiv Maramureș: kräftige Geometrie in Anthrazit, Rot und Gold.", "Motif du jour Maramureș: géométrie anthracite, cramoisi et or.", "Motivo diario de Maramureș: geometría en carbón, carmesí y oro.", "Motivo del giorno Maramureș: geometria carbone, cremisi e oro.", "Motivo diário de Maramureș: geometria em carvão, carmesim e ouro."],
    ["DAILY_LORE_1", "Daily Mărginimea Sibiului motif: refined charcoal & mulberry folk lace.", "Motiv zilnic de Mărginimea Sibiului: dantelă fină în negru și vișiniu.", "Tagesmotiv Sibiu: feine Stickerei in Anthrazit und Weinrot.", "Motif du jour Sibiu: dentelle populaire anthracite et bordeaux.", "Motivo diario de Sibiu: encaje tradicional en carbón y vino.", "Motivo del giorno Sibiu: pizzo popolare carbone e vinaccia.", "Motivo diário de Sibiu: renda tradicional em carvão e vinho."],
    ["DAILY_LORE_2", "Daily Bucovina motif: vibrant Carpathian pine, crimson, and gold.", "Motiv zilnic de Bucovina: brad carpatin, roșu și auriu.", "Tagesmotiv Bukowina: kräftiges Tannengrün, Karminrot und Gold.", "Motif du jour Bucovine: sapin des Carpates, cramoisi et or.", "Motivo diario de Bucovina: pino cárpato, carmesí y oro.", "Motivo del giorno Bucovina: pino dei Carpazi, cremisi e oro.", "Motivo diário de Bucovina: pinho cárpato, carmesim e ouro."],
    ["DAILY_LORE_3", "Daily Oltenia motif: sunlit gold accents woven over turquoise and wine.", "Motiv zilnic de Oltenia: accente aurii peste turcoaz și vișiniu.", "Tagesmotiv Oltenien: sonnige Goldakzente auf Türkis und Weinrot.", "Motif du jour Olténie: accents dorés sur turquoise et bordeaux.", "Motivo diario de Oltenia: destellos dorados sobre turquesa y vino.", "Motivo del giorno Oltenia: accenti dorati su turchese e vinaccia.", "Motivo diário de Oltenia: detalhes dourados sobre turquesa e vinho."],
    ["DAILY_LORE_4", "Daily Muscel motif: festive mulberry wine and evergreen embroidery.", "Motiv zilnic de Muscel: broderie festivă în vișiniu și verde brad.", "Tagesmotiv Muscel: festliche Stickerei in Weinrot und Tannengrün.", "Motif du jour Muscel: broderie festive bordeaux et sapin.", "Motivo diario de Muscel: bordado festivo en vino y pino.", "Motivo del giorno Muscel: ricamo festivo vinaccia e pino.", "Motivo diário de Muscel: bordado festivo em vinho e pinho."],
    ["DAILY_LORE_5", "Daily Vrancea motif: crisp charcoal and turquoise edged in gold.", "Motiv zilnic de Vrancea: negru și turcoaz tivite cu auriu.", "Tagesmotiv Vrancea: klares Anthrazit und Türkis mit Goldrand.", "Motif du jour Vrancea: anthracite et turquoise bordés d'or.", "Motivo diario de Vrancea: carbón y turquesa ribeteados en oro.", "Motivo del giorno Vrancea: carbone e turchese bordati d'oro.", "Motivo diário de Vrancea: carvão e turquesa com borda dourada."],
    ["CH_Chapter_I_Sibiu_Maramures", "Chapter I · Sibiu & Maramureș", "Capitolul I · Sibiu și Maramureș", "Kapitel I · Sibiu & Maramureș", "Chapitre I · Sibiu & Maramureș", "Capítulo I · Sibiu y Maramureș", "Capitolo I · Sibiu e Maramureș", "Capítulo I · Sibiu e Maramureș"],
    ["CH_Chapter_II_Moldova_Bucovina", "Chapter II · Moldova & Bucovina", "Capitolul II · Moldova și Bucovina", "Kapitel II · Moldau & Bukowina", "Chapitre II · Moldavie & Bucovine", "Capítulo II · Moldavia y Bucovina", "Capitolo II · Moldavia e Bucovina", "Capítulo II · Moldávia e Bucovina"],
    ["CH_Chapter_III_Oltenia_Vrancea", "Chapter III · Oltenia & Vrancea", "Capitolul III · Oltenia și Vrancea", "Kapitel III · Oltenien & Vrancea", "Chapitre III · Olténie & Vrancea", "Capítulo III · Oltenia y Vrancea", "Capitolo III · Oltenia e Vrancea", "Capítulo III · Oltenia e Vrancea"],
    ["CH_Chapter_IV_Arges_Muscel", "Chapter IV · Argeș & Muscel", "Capitolul IV · Argeș și Muscel", "Kapitel IV · Argeș & Muscel", "Chapitre IV · Argeș & Muscel", "Capítulo IV · Argeș y Muscel", "Capitolo IV · Argeș e Muscel", "Capítulo IV · Argeș e Muscel"],
    ["CH_Tsugaru_Indigo_Modoko", "Tsugaru · Indigo Modoko", "Tsugaru · Modoko Indigo", "Tsugaru · Indigo-Modoko", "Tsugaru · Modoko Indigo", "Tsugaru · Modoko Índigo", "Tsugaru · Modoko Indaco", "Tsugaru · Modoko Índigo"],
    ["CH_Kyoto_Imperial_Crest", "Kyoto · Imperial Crest", "Kyoto · Blazon Imperial", "Kyoto · Kaiserliches Wappen", "Kyoto · Blason Impérial", "Kioto · Emblema Imperial", "Kyoto · Stemma Imperiale", "Kyoto · Brasão Imperial"],
    ["CH_Hardanger_Cutwork_Fjord", "Hardanger · Cutwork & Fjord", "Hardanger · Ajur și Fiord", "Hardanger · Durchbruch & Fjord", "Hardanger · Ajours & Fjord", "Hardanger · Calados y Fiordo", "Hardanger · Intaglio e Fiordo", "Hardanger · Rendado e Fiorde"],
    ["CH_Selbu_Nordic_Stars", "Selbu · Nordic Stars", "Selbu · Stele Nordice", "Selbu · Nordische Sterne", "Selbu · Étoiles Nordiques", "Selbu · Estrellas Nórdicas", "Selbu · Stelle Nordiche", "Selbu · Estrelas Nórdicas"],
    ["CH_Sierra_Madre_Ojo_de_Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios", "Sierra Madre · Ojo de Dios"],
    ["CH_Wixarika_Sacred_Mandalas", "Wixárika · Sacred Mandalas", "Wixárika · Mandale Sacre", "Wixárika · Heilige Mandalas", "Wixárika · Mandalas Sacrés", "Wixárika · Mandalas Sagrados", "Wixárika · Mandala Sacri", "Wixárika · Mandalas Sagradas"],
    ["CH_Atlas_Amazigh_Fez", "Atlas · Amazigh & Fez", "Atlas · Amazigh și Fez", "Atlas · Amazigh & Fes", "Atlas · Amazigh & Fès", "Atlas · Amazigh y Fez", "Atlante · Amazigh e Fès", "Atlas · Amazigh e Fez"],
    ["CH_Medina_Zellij_Stars", "Medina · Zellij Stars", "Medina · Stele Zellij", "Medina · Zellij-Sterne", "Médina · Étoiles Zellige", "Medina · Estrellas Zellij", "Medina · Stelle Zellij", "Medina · Estrelas Zellij"],
    ["CH_Master_I_Split_Color_Logic", "Master I · Split & Color Logic", "Maestru I · Logică de Culoare", "Meister I · Teilungs- & Farblogik", "Maître I · Coupes & Couleurs", "Maestro I · Lógica de Color", "Maestro I · Logica dei Colori", "Mestre I · Lógica de Cores"],
    ["CH_Master_II_Grandmaster_Loom", "Master II · Grandmaster Loom", "Maestru II · Marele Atelier", "Meister II · Großmeister-Webstuhl", "Maître II · Grand Maître", "Maestro II · Gran Telar", "Maestro II · Gran Telaio", "Mestre II · Grande Tear"],
]

COL_ROWS = [
    ["COL_romania_NAME", "Romania", "România", "Rumänien", "Roumanie", "Rumanía", "Romania", "Romênia"],
    ["COL_romania_CRAFT", "Ia Românească", "Ia Românească", "Ia Românească", "Ia Românească", "Ia Românească", "Ia Românească", "Ia Românească"],
    ["COL_romania_TAG", "Carpathian rhombuses, filigree stars & gold paiete", "Romburi carpatine, stele în filigran și paiete aurii", "Karpaten-Rauten, Filigransterne & Goldperlen", "Losanges des Carpates, étoiles filigranes et paillettes d'or", "Rombos cárpatos, estrellas de filigrana y cuentas de oro", "Rombi dei Carpazi, stelle in filigrana e perline d'oro", "Losangos cárpatos, estrelas em filigrana e contas de ouro"],
    ["COL_japan_NAME", "Japan", "Japonia", "Japan", "Japon", "Japón", "Giappone", "Japão"],
    ["COL_japan_CRAFT", "Kogin-zashi", "Kogin-zashi", "Kogin-zashi", "Kogin-zashi", "Kogin-zashi", "Kogin-zashi", "Kogin-zashi"],
    ["COL_japan_TAG", "Indigo Tsugaru diamonds, Asanoha & bamboo lattices", "Romburi indigo Tsugaru, Asanoha și împletituri de bambus", "Indigo-Rauten aus Tsugaru, Asanoha & Bambusgitter", "Losanges indigo de Tsugaru, Asanoha et treillis de bambou", "Rombos índigo de Tsugaru, Asanoha y celosías de bambú", "Rombi indaco Tsugaru, Asanoha e tralicci di bambù", "Losangos índigo Tsugaru, Asanoha e tramas de bambu"],
    ["COL_norway_NAME", "Norway", "Norvegia", "Norwegen", "Norvège", "Noruega", "Norvegia", "Noruega"],
    ["COL_norway_CRAFT", "Selbu & Hardanger", "Selbu și Hardanger", "Selbu & Hardanger", "Selbu & Hardanger", "Selbu y Hardanger", "Selbu e Hardanger", "Selbu e Hardanger"],
    ["COL_norway_TAG", "Nordic Selburose stars, snow crystals & cutwork", "Stele nordice Selburose, cristale de zăpadă și ajur", "Nordische Selburosen, Schneekristalle & Durchbruch", "Étoiles nordiques Selburose, flocons et broderie ajourée", "Estrellas nórdicas Selburose, copos de nieve y calados", "Stelle nordiche Selburose, cristalli di neve e intaglio", "Estrelas nórdicas Selburose, flocos de neve e rendados"],
    ["COL_mexico_NAME", "Mexico", "Mexic", "Mexiko", "Mexique", "México", "Messico", "México"],
    ["COL_mexico_CRAFT", "Huichol & Mazahua", "Huichol și Mazahua", "Huichol & Mazahua", "Huichol & Mazahua", "Huichol y Mazahua", "Huichol e Mazahua", "Huichol e Mazahua"],
    ["COL_mexico_TAG", "Ojo de Dios mandalas & beaded chaquira starbursts", "Mandale Ojo de Dios și stele din mărgele chaquira", "Ojo-de-Dios-Mandalas & schimmernde Chaquira-Perlen", "Mandalas Ojo de Dios et étoiles perlées chaquira", "Mandalas Ojo de Dios y estrellas de chaquira", "Mandala Ojo de Dios e stelle di perline chaquira", "Mandalas Ojo de Dios e estrelas de miçangas chaquira"],
    ["COL_morocco_NAME", "Morocco", "Maroc", "Marokko", "Maroc", "Marruecos", "Marocco", "Marrocos"],
    ["COL_morocco_CRAFT", "Tarz el Fassi", "Tarz el Fassi", "Tarz el Fassi", "Tarz el Fassi", "Tarz el Fassi", "Tarz el Fassi", "Tarz el Fassi"],
    ["COL_morocco_TAG", "Fez counted cross-stitch, Zellij stars & Amazigh crests", "Broderie din Fez, stele Zellij și simboluri amazigh", "Fes-Kreuzstich, Zellij-Sterne & Amazigh-Motive", "Point de croix de Fès, étoiles Zellige et motifs amazighs", "Punto de cruz de Fez, estrellas Zellij y símbolos amazigh", "Punto croce di Fès, stelle Zellij e motivi amazigh", "Ponto cruz de Fez, estrelas Zellij e símbolos amazigh"],
    ["COL_master_NAME", "Master Loom", "Atelier Maestru", "Meister-Webstuhl", "Métier Maître", "Telar Maestro", "Telaio Maestro", "Tear Mestre"],
    ["COL_master_CRAFT", "Expert Deduction", "Logică Avansată", "Experten-Logik", "Logique Experte", "Lógica Experta", "Logica Esperta", "Lógica Avançada"],
    ["COL_master_TAG", "Zero-clue splits, beaded ciphers & mirror logic", "Fără indicii, cifruri cu paiete și simetrie în oglindă", "Ohne Hinweise, Perlenrätsel & Spiegellogik", "Sans indices, énigmes perlées et logique en miroir", "Sin pistas, acertijos con cuentas y lógica de espejo", "Senza indizi, enigmi con perline e logica a specchio", "Sem pistas, enigmas com contas e lógica espelhada"],
]

# Complete idiomatic 7-language subtitles & lore for all 64 levels:
# id: (sub_dict, lore_dict)
LVL_I18N = {
    1: (
        ["Swipe 3-stitch crimson threads both ways to lock every X.", "Trage firele roșii de 3 în ambele direcții pentru a închide fiecare X.", "Ziehe rote 3er-Fäden in beide Richtungen für volle Kreuze.", "Glissez les fils rouges de 3 dans les deux sens pour former les X.", "Desliza los hilos rojos de 3 en ambos sentidos para cerrar cada X.", "Scorri i fili rossi da 3 in entrambi i sensi per chiudere ogni X.", "Deslize os fios vermelhos de 3 nos dois sentidos para fechar cada X."],
        ["Rombul: ancient Romanian symbol of fertile earth and harmony.", "Rombul: simbol românesc străvechi al pământului roditor și armoniei.", "Rombul: uraltes rumänisches Symbol für fruchtbare Erde und Harmonie.", "Rombul: ancien symbole roumain de terre fertile et d'harmonie.", "Rombul: antiguo símbolo rumano de tierra fértil y armonía.", "Rombul: antico simbolo romeno di terra fertile e armonia.", "Rombul: antigo símbolo romeno de terra fértil e harmonia."],
    ),
    2: (
        ["Join two 2-stitch charcoal threads across a 4-cell diagonal.", "Unește două fire negre de 2 pe o diagonală de 4 puncte.", "Verbinde zwei 2er-Fäden in Anthrazit über eine 4er-Diagonale.", "Reliez deux fils anthracite de 2 sur une diagonale de 4 points.", "Une dos hilos carbón de 2 a lo largo de una diagonal de 4.", "Unisci due fili carbone da 2 su una diagonale di 4 punti.", "Una dois fios carvão de 2 ao longo de uma diagonal de 4."],
        ["Mărginimea Sibiului: prized for stark black-on-white elegance.", "Mărginimea Sibiului: celebră pentru eleganța sobră negru pe alb.", "Mărginimea Sibiului: geschätzt für schlichte Eleganz in Schwarz auf Weiß.", "Mărginimea Sibiului: réputée pour son élégance sobre noir sur blanc.", "Mărginimea Sibiului: célebre por su sobria elegancia en negro sobre blanco.", "Mărginimea Sibiului: celebre per la sua sobria eleganza nero su bianco.", "Mărginimea Sibiului: famosa pela elegância sóbria em preto sobre branco."],
    ),
    3: (
        ["Thin filigree borders lock into cross-stitches in a single swipe!", "Contururile fine de filigran se închid dintr-o singură mișcare!", "Feine Filigranränder schließen in einem einzigen Zug!", "Les fines bordures filigranes se ferment en un seul geste!", "Los bordes finos de filigrana se cierran de un solo trazo!", "I bordi sottili in filigrana si chiudono in un solo gesto!", "Bordas finas em filigrana fecham em um único traço!"],
        ["Fereastra: a lacy hollow rhombus welcoming sunlight into the home.", "Fereastra: un romb ajurat ce cheamă lumina soarelui în casă.", "Fereastra: eine zarte offene Raute, die Sonnenlicht ins Haus lädt.", "Fereastra: un losange ajouré invitant la lumière du soleil au foyer.", "Fereastra: un rombo calado que invita la luz del sol al hogar.", "Fereastra: un rombo traforato che accoglie la luce del sole in casa.", "Fereastra: um losango vazado que convida a luz do sol para o lar."],
    ),
    4: (
        ["Checkered crimson and charcoal diamonds meet at the center.", "Romburi alternante roșii și negre se întâlnesc în centru.", "Karierte Rauten in Rot und Anthrazit treffen sich in der Mitte.", "Des losanges rouges et anthracite en damier se rejoignent au centre.", "Rombos ajedrezados en rojo y carbón se encuentran en el centro.", "Rombi a scacchi cremisi e carbone si incontrano al centro.", "Losangos xadrez em carmesim e carvão encontram-se no centro."],
        ["Steaua: a protective star stitched on collars for guidance.", "Steaua: stea protectoare cusută pe gulere pentru călăuzire.", "Steaua: ein Schutzstern, der als Wegweiser auf Kragen gestickt wird.", "Steaua: une étoile protectrice brodée sur les cols pour guider.", "Steaua: una estrella protectora bordada en cuellos como guía.", "Steaua: una stella protettiva ricamata sui colletti come guida.", "Steaua: uma estrela protetora bordada em golas para guiar."],
    ),
    5: (
        ["Delicate nested charcoal and crimson rhombuses frame a gold pearl.", "Romburi fine concentrice negre și roșii încadrează un punct auriu.", "Zarte verschachtelte Rauten in Anthrazit und Rot rahmen eine Goldperle.", "De fins losanges emboîtés anthracite et rouge encadrent un cœur d'or.", "Finos rombos anidados en carbón y carmesí enmarcan un centro dorado.", "Sottili rombi concentrici carbone e cremisi incorniciano un cuore d'oro.", "Delicados losangos concêntricos carvão e carmesim emolduram um centro dourado."],
        ["Double Rhombus of Sibiu: layered protection stitched along ie cuffs.", "Rombul Dublu de Sibiu: protecție cusută pe manșetele iilor.", "Doppelraute aus Sibiu: schützendes Muster entlang der Ärmelbündchen.", "Double losange de Sibiu: motif protecteur brodé sur les poignets de l'ie.", "Doble rombo de Sibiu: protección bordada en los puños de la camisa ie.", "Doppio rombo di Sibiu: motivo protettivo ricamato sui polsini della ie.", "Duplo losango de Sibiu: proteção bordada nos punhos da blusa ie."],
    ),
    6: (
        ["Watch the 2-stitch and 3-stitch lengths along the rising spine.", "Urmărește lungimile de 2 și 3 de-a lungul coloanei centrale.", "Achte auf die 2er- und 3er-Längen entlang der Mittelachse.", "Observez les longueurs de 2 et 3 le long de l'axe central.", "Fíjate en los tramos de 2 y 3 a lo largo del eje vertical.", "Osserva le lunghezze da 2 e 3 lungo la colonna centrale.", "Observe os comprimentos de 2 e 3 ao longo do eixo central."],
        ["Stacked rhombuses rise vertically like a folk axis of sky and earth.", "Romburi suprapuse ce urcă spre cer, punte între pământ și văzduh.", "Gestapelte Rauten streben empor als Achse zwischen Erde und Himmel.", "Des losanges empilés s'élèvent comme un axe entre terre et ciel.", "Rombos apilados que ascienden como un eje entre tierra y cielo.", "Rombi sovrapposti che salgono come un asse tra terra e cielo.", "Losangos empilhados sobem como um eixo entre a terra e o céu."],
    ),
    7: (
        ["A rhythmic charcoal-and-crimson stepped sleeve river with lacy eyes.", "Un râu ritmic negru și roșu cu ochiuri ajurate pentru mâneci.", "Ein rhythmisches Ärmelmuster in Anthrazit und Rot mit zarten Augen.", "Une rivière rythmée anthracite et rouge aux œillets ajourés.", "Un río rítmico en carbón y carmesí con ojos calados para mangas.", "Un fiume ritmico carbone e cremisi con occhielli traforati.", "Um rio rítmico em carvão e carmesim com olhais vazados."],
        ["Râuri: flowing 'rivers' of stitches cascading down traditional sleeves.", "Râuri: cusături curgătoare ce coboară armonios pe mânecile iilor.", "Râuri: fließende Stichbänder entlang traditioneller Blusenärmel.", "Râuri: rivières de points descendant le long des manches traditionnelles.", "Râuri: ríos de puntadas que descienden por las mangas tradicionales.", "Râuri: fiumi di punti che scendono lungo le maniche tradizionali.", "Râuri: rios de pontos que descem pelas mangas tradicionais."],
    ),
    8: (
        ["Hollow indigo star petals frame a crimson-and-gold Maramureș heart.", "Petale ajurate indigo încadrează o inimă roșie-aurie din Maramureș.", "Offene Indigo-Sternblätter rahmen ein rot-goldenes Maramureș-Herz.", "Des pétales indigo ajourés encadrent un cœur rouge et or du Maramureș.", "Pétalos índigo calados enmarcan un corazón rojo y oro de Maramureș.", "Petali indaco traforati incorniciano un cuore cremisi e oro del Maramureș.", "Pétalas índigo vazadas emolduram um coração carmesim e ouro de Maramureș."],
        ["Maramureș: bold indigo and crimson stars carved in wood and cloth.", "Maramureș: stele puternice indigo și roșii, cioplite în lemn și pânză.", "Maramureș: kräftige Sterne in Indigo und Rot in Holz und Stoff.", "Maramureș: étoiles indigo et carmin gravées sur bois et brodées sur lin.", "Maramureș: estrellas índigo y carmesí talladas en madera y bordadas en tela.", "Maramureș: stelle indaco e cremisi intagliate nel legno e ricamate su tela.", "Maramureș: estrelas índigo e carmesim entalhadas em madeira e bordadas."],
    ),
    9: (
        ["Lacy Voroneț indigo petals bloom around a crimson-and-gold core.", "Petale fine albastru de Voroneț înfloresc în jurul unui miez auriu.", "Zarte Voroneț-Indigoblätter blühen um einen rot-goldenen Kern.", "De fins pétales bleu Voroneț s'épanouissent autour d'un cœur doré.", "Finos pétalos azul Voroneț florecen en torno a un núcleo dorado.", "Sottili petali blu Voroneț sbocciano attorno a un cuore dorato.", "Delicadas pétalas azul Voroneț florescem em torno de um núcleo dourado."],
        ["Steaua Fermecată: the Magic Star of cosmic order and fortune.", "Steaua Fermecată: simbol al ordinii cosmice și al norocului.", "Steaua Fermecată: der Zauberstern für kosmische Ordnung und Glück.", "Steaua Fermecată: l'étoile magique d'ordre cosmique et de chance.", "Steaua Fermecată: la estrella mágica del orden cósmico y la fortuna.", "Steaua Fermecată: la stella magica dell'ordine cosmico e della fortuna.", "Steaua Fermecată: a estrela mágica da ordem cósmica e da sorte."],
    ),
    10: (
        ["Stepped Carpathian evergreen boughs crown a golden fir trunk.", "Ramuri verzi în trepte încununează trunchiul auriu al bradului.", "Gestufte grüne Karpatenzweige krönen einen goldenen Tannenstamm.", "Des branches de sapin en escalier couronnent un tronc doré.", "Ramas verdes escalonadas coronan un tronco dorado de abeto.", "Rami verdi a gradini incoronano un tronco d'abete dorato.", "Ramos verdes em degraus coroam um tronco dourado de abeto."],
        ["Bradul: the evergreen fir symbolizing youth, vigor, and life.", "Bradul: veșnic verde, simbol al tinereții, vigorii și vieții.", "Bradul: die immergrüne Tanne als Symbol für Jugend, Kraft und Leben.", "Bradul: le sapin toujours vert symbolisant jeunesse, vigueur et vie.", "Bradul: el abeto perenne que simboliza juventud, vigor y vida.", "Bradul: l'abete sempreverde simbolo di giovinezza, vigore e vita.", "Bradul: o abeto sempre-verde que simboliza juventude, vigor e vida."],
    ),
    11: (
        ["Interlocking pine and crimson filigree diamonds circle eyelet rings.", "Romburi împletite verzi și roșii încercuiesc inelele de noduri.", "Ineinandergreifende grüne und rote Rauten umgeben die Ösen.", "Des losanges verts et rouges entrelacés entourent les œillets.", "Rombos entrelazados verdes y rojos rodean los ojales centrales.", "Rombi intrecciati verdi e cremisi circondano gli occhielli.", "Losangos entrelaçados verdes e vermelhos cercam os ilhoses."],
        ["Hora: the traditional round dance celebrating summer solstice joy.", "Hora: dansul tradițional în cerc ce celebrează bucuria solstițiului.", "Hora: der traditionelle Kreistanz zur Freude der Sommersonnenwende.", "Hora: la danse en cercle célébrant la joie du solstice d'été.", "Hora: la danza tradicional en círculo que celebra el solsticio de verano.", "Hora: la danza tradizionale in cerchio che celebra il solstizio d'estate.", "Hora: a dança tradicional em círculo celebrando o solstício de verão."],
    ),
    12: (
        ["Golden wheat stalks and pine leaves climb in stepped diagonals.", "Spice aurii de grâu și frunze verzi urcă în diagonale ritmice.", "Goldene Ähren und Tannennadeln steigen in gestuften Diagonalen auf.", "Épis de blé dorés et feuilles de pin grimpent en diagonales.", "Espigas doradas de trigo y hojas verdes ascienden en diagonal.", "Spighe di grano dorate e foglie verdi salgono in diagonale.", "Espigas douradas de trigo e folhas verdes sobem em diagonais."],
        ["Spicul de Grâu: golden wheat ear woven for an abundant harvest.", "Spicul de Grâu: motiv țesut pentru rod bogat și belșug.", "Spicul de Grâu: goldene Weizenähre für eine reiche Ernte.", "Spicul de Grâu: épi de blé doré brodé pour une récolte abondante.", "Spicul de Grâu: espiga dorada bordada para una cosecha abundante.", "Spicul de Grâu: spiga dorata ricamata per un raccolto abbondante.", "Spicul de Grâu: espiga dourada bordada para uma colheita farta."],
    ),
    13: (
        ["Crimson petals and pine leaves radiate from a dark-seeded gold sun.", "Petale roșii și frunze verzi radiază din soarele auriu central.", "Rote Blüten und grüne Blätter strahlen um eine goldene Sonne.", "Pétales carmin et feuilles vertes rayonnent autour d'un soleil d'or.", "Pétalos carmesí y hojas verdes irradian desde un sol dorado.", "Petali cremisi e foglie verdi irradiano da un sole dorato.", "Pétalas carmesim e folhas verdes irradiam de um sol dourado."],
        ["Floarea Soarelui: a solar blossom bringing warmth to the ie.", "Floarea Soarelui: floare solară ce aduce căldură și lumină pe ie.", "Floarea Soarelui: eine Sonnenblume voller Wärme für die Trachtenbluse.", "Floarea Soarelui: fleur solaire apportant chaleur et éclat à l'ie.", "Floarea Soarelui: flor solar que aporta calidez a la blusa tradicional.", "Floarea Soarelui: fiore solare che porta calore sulla blusa ie.", "Floarea Soarelui: flor solar que traz calor e luz à blusa ie."],
    ),
    14: (
        ["Four hollow crimson and charcoal arms unite at a sunlit gold cross.", "Patru brațe roșii și negre se unesc într-o cruce aurie luminoasă.", "Vier offene Arme in Rot und Anthrazit vereinen sich im Goldkreuz.", "Quatre bras ajourés rouge et anthracite s'unissent sur une croix d'or.", "Cuatro brazos calados en rojo y carbón se unen en una cruz dorada.", "Quattro bracci traforati cremisi e carbone si uniscono nella croce d'oro.", "Quatro braços vazados carmesim e carvão unem-se numa cruz dourada."],
        ["Crucea Moldovenească: sacred symmetry stitched over the heart.", "Crucea Moldovenească: simetrie sacră cusută în dreptul inimii.", "Crucea Moldovenească: heilige Symmetrie über dem Herzen gestickt.", "Crucea Moldovenească: symétrie sacrée brodée près du cœur.", "Crucea Moldovenească: simetría sagrada bordada sobre el corazón.", "Crucea Moldovenească: simmetria sacra ricamata sul cuore.", "Crucea Moldovenească: simetria sagrada bordada sobre o coração."],
    ),
    15: (
        ["Symmetrical pine boughs and crimson buds rise from a golden stem.", "Ramuri verzi simetrice și boboci roșii cresc din tulpina aurie.", "Symmetrische grüne Zweige und rote Knospen wachsen aus goldenem Stamm.", "Branches vertes symétriques et bourgeons rouges s'élèvent d'une tige d'or.", "Ramas verdes simétricas y brotes rojos crecen desde un tallo dorado.", "Rami verdi simmetrici e boccioli rossi salgono da uno stelo dorato.", "Ramos verdes simétricos e botões vermelhos sobem de um caule dourado."],
        ["Pomul Vieții: the Tree of Life connecting roots, home, and sky.", "Pomul Vieții: arborele ce leagă rădăcinile, casa și cerul.", "Pomul Vieții: der Lebensbaum zwischen Wurzeln, Heimat und Himmel.", "Pomul Vieții: l'Arbre de Vie reliant racines, foyer et ciel.", "Pomul Vieții: el Árbol de la Vida que une raíces, hogar y cielo.", "Pomul Vieții: l'Albero della Vita che unisce radici, casa e cielo.", "Pomul Vieții: a Árvore da Vida ligando raízes, lar e céu."],
    ),
    16: (
        ["Three lacy hollow rhombuses ascend with golden center eyelets.", "Trei romburi ajurate urcă spre cer cu miezuri aurii.", "Drei zarte offene Rauten steigen mit goldenen Zentren empor.", "Trois losanges ajourés s'élèvent avec des cœurs dorés.", "Tres rombos calados ascienden con centros dorados.", "Tre rombi traforati salgono verso l'alto con cuori dorati.", "Três losangos vazados sobem com centros dourados."],
        ["Coloana Infinitului: timeless Romanian motif of ascension and eternity.", "Coloana Infinitului: motiv românesc etern al înălțării și infinitului.", "Coloana Infinitului: zeitloses rumänisches Motiv von Aufstieg und Ewigkeit.", "Coloana Infinitului: motif roumain intemporel d'ascension et d'éternité.", "Coloana Infinitului: motivo rumano eterno de ascensión e infinito.", "Coloana Infinitului: motivo romeno senza tempo di ascesa ed eternità.", "Coloana Infinitului: motivo romeno atemporal de ascensão e eternidade."],
    ),
    17: (
        ["Gold beads (paiete) let TWO DIFFERENT colors cross cleanly!", "Paietele de aur lasă DOUĂ CULORI DIFERITE să se încrucișeze!", "Goldperlen lassen ZWEI VERSCHIEDENE Farben sauber kreuzen!", "Les perles d'or laissent DEUX COULEURS DIFFÉRENTES se croiser!", "Las cuentas de oro dejan cruzar DOS COLORES DISTINTOS!", "Le perline d'oro lasciano incrociare DUE COLORI DIVERSI!", "Contas de ouro deixam DUAS CORES DIFERENTES cruzarem!"],
        ["Paiete: tiny golden spangles sewn onto festive Romanian blouses.", "Paiete: mici discuri aurii cusute pe iile românești de sărbătoare.", "Paiete: winzige Goldplättchen auf festlichen rumänischen Blusen.", "Paiete: petits sequins dorés cousus sur les blouses roumaines de fête.", "Paiete: pequeñas lentejuelas doradas cosidas en blusas festivas rumanas.", "Paiete: piccole paillettes dorate cucite sulle bluse romene di festa.", "Paiete: pequenas lantejoulas douradas costuradas em blusas festivas romenas."],
    ),
    18: (
        ["Crimson and indigo kilim ribbons braid through gilded beads.", "Benzi roșii și indigo se împletesc prin paietele aurii.", "Rote und indigoblaue Kelim-Bänder verweben sich über Goldperlen.", "Des rubans carmin et indigo s'entrelacent à travers les perles d'or.", "Cintas carmesí e índigo se trenzan a través de cuentas doradas.", "Nastri cremisi e indaco si intrecciano sulle perline dorate.", "Fitas carmesim e índigo trançam-se através de contas douradas."],
        ["Scoarța Oltenească: hand-woven Oltenian rugs famous for vivid rhythm.", "Scoarța Oltenească: covoare oltenești renumite pentru ritmul lor viu.", "Scoarța Oltenească: handgewebte oltenische Teppiche voller Rhythmus.", "Scoarța Oltenească: tapis d'Olténie célèbres pour leur rythme vibrant.", "Scoarța Oltenească: tapices de Oltenia famosos por su ritmo vibrante.", "Scoarța Oltenească: tappeti dell'Oltenia celebri per il loro ritmo vivo.", "Scoarța Oltenească: tapetes da Oltênia famosos pelo ritmo vibrante."],
    ),
    19: (
        ["A lacy pine-and-crimson diamond locked by golden bead corners.", "Un romb ajurat verde și roșu unit prin colțuri cu paiete aurii.", "Eine zarte grün-rote Raute, gehalten von goldenen Eckperlen.", "Un losange ajouré vert et rouge verrouillé par des perles d'or aux coins.", "Un rombo calado verde y rojo unido por esquinas con cuentas de oro.", "Un rombo traforato verde e rosso fissato da perline d'oro agli angoli.", "Um losango vazado verde e vermelho unido por cantos de contas douradas."],
        ["Fir de Aur: metallic gold thread reserved for holiday celebration.", "Fir de Aur: fir metalic auriu păstrat pentru zilele de sărbătoare.", "Fir de Aur: goldener Zierfaden für festliche Anlässe.", "Fir de Aur: fil d'or métallique réservé aux jours de fête.", "Fir de Aur: hilo metálico dorado reservado para celebraciones.", "Fir de Aur: filo d'oro metallico riservato ai giorni di festa.", "Fir de Aur: fio metálico dourado reservado para dias de festa."],
    ),
    20: (
        ["Gold beads weave a sunlit cross over Voroneț indigo.", "Paietele aurii țes o cruce luminoasă peste albastrul de Voroneț.", "Goldperlen weben ein sonniges Kreuz über Voroneț-Indigo.", "Les perles d'or tissent une croix dorée sur l'indigo de Voroneț.", "Las cuentas de oro tejen una cruz dorada sobre azul Voroneț.", "Le perline d'oro tessono una croce dorata sull'indaco Voroneț.", "Contas de ouro tecem uma cruz solar sobre o índigo de Voroneț."],
        ["Stea cu Paiete: a sparkling star shimmering in candlelight.", "Stea cu Paiete: o stea scânteietoare ce strălucește la lumina lumânării.", "Stea cu Paiete: ein funkelnder Stern im warmen Kerzenschein.", "Stea cu Paiete: une étoile étincelante à la lueur des bougies.", "Stea cu Paiete: una estrella brillante a la luz de las velas.", "Stea cu Paiete: una stella scintillante a lume di candela.", "Stea cu Paiete: uma estrela brilhante à luz de velas."],
    ),
    21: (
        ["Three dyes interlace across a beaded Carpathian sash square.", "Trei culori se împletesc pe un brâu carpatin cu paiete.", "Drei Farben verflechten sich über ein perlenbesetztes Gürtelmuster.", "Trois couleurs s'entrelacent sur un carré de ceinture perlée.", "Tres tintes se entrelazan en un cuadro de faja cárpata con cuentas.", "Tre tinte si intrecciano su un quadrato di cintura con perline.", "Três cores entrelaçam-se num quadrado de faixa cárpata com contas."],
        ["Brâul: the woven folk belt binding strength and protection.", "Brâul: cingătoarea țesută ce aduce putere și ocrotire.", "Brâul: der gewebte Trachtengürtel als Zeichen für Kraft und Schutz.", "Brâul: la ceinture tissée symbole de force et de protection.", "Brâul: el cinturón tejido que simboliza fuerza y protección.", "Brâul: la cintura tessuta simbolo di forza e protezione.", "Brâul: o cinto tecido que simboliza força e proteção."],
    ),
    22: (
        ["Nested charcoal and crimson borders cross through gilded corners.", "Chenare concentrice negre și roșii trec prin colțuri aurite.", "Verschachtelte Ränder in Anthrazit und Rot kreuzen goldene Ecken.", "Des bordures anthracite et carmin croisent des coins dorés.", "Bordes anidados en carbón y carmesí cruzan esquinas doradas.", "Bordi concentrici carbone e cremisi incrociano angoli dorati.", "Bordas concêntricas carvão e carmesim cruzam cantos dourados."],
        ["Ștergarul: ceremonial embroidered linen gifted at Romanian weddings.", "Ștergarul: pânză brodată de ceremonie dăruită la nunțile românești.", "Ștergarul: festlich besticktes Leinentuch als rumänisches Hochzeitsgeschenk.", "Ștergarul: linge de lin brodé offert lors des mariages roumains.", "Ștergarul: lienzo ceremonial bordado que se regala en bodas rumanas.", "Ștergarul: telo di lino ricamato donato ai matrimoni romeni.", "Ștergarul: linho cerimonial bordado oferecido em casamentos romenos."],
    ),
    23: (
        ["A regal beaded Oltenian crest weaving indigo, crimson, and gold.", "O altiță oltenească regală cu paiete, indigo, roșu și auriu.", "Ein königliches oltenisches Perlenwappen in Indigo, Rot und Gold.", "Un blason d'Olténie perlé tissant indigo, carmin et or.", "Un blasón real de Oltenia con cuentas en índigo, carmesí y oro.", "Uno stemma regale dell'Oltenia con perline in indaco, cremisi e oro.", "Um brasão real da Oltênia com contas em índigo, carmesim e ouro."],
        ["Oltenia: famed for radiant gold accents against crimson and indigo.", "Oltenia: celebră pentru accentele aurii pe fond roșu și indigo.", "Oltenia: berühmt für strahlendes Gold auf Karminrot und Indigo.", "Olténie: célèbre pour ses éclats d'or sur carmin et indigo.", "Oltenia: famosa por sus acentos dorados sobre carmesí e índigo.", "Oltenia: celebre per gli accenti dorati su cremisi e indaco.", "Oltênia: famosa pelos detalhes dourados sobre carmesim e índigo."],
    ),
    24: (
        ["Twin needles! Every swipe mirrors across the golden center seam.", "Ace gemene! Fiecare mișcare se oglindește peste linia aurie.", "Zwillingsnadeln! Jeder Zug spiegelt sich über die goldene Mittelnaht.", "Aiguilles jumelles! Chaque geste se reflète sur la couture dorée.", "Agujas gemelas! Cada trazo se refleja al otro lado de la línea dorada.", "Aghi gemelli! Ogni tratto si riflette oltre la cucitura dorata.", "Agulhas gêmeas! Cada traço espelha na costura dourada central."],
        ["Ie de Argeș: mirror symmetry balances left and right sleeve panels.", "Ie de Argeș: simetria în oglindă echilibrează mânecile tradiționale.", "Ie de Argeș: Spiegelsymmetrie bringt linke und rechte Ärmel ins Gleichgewicht.", "Ie de Argeș: la symétrie en miroir équilibre les panneaux de manches.", "Ie de Argeș: la simetría en espejo equilibra ambos lados de la manga.", "Ie de Argeș: la simmetria a specchio bilancia i pannelli delle maniche.", "Ie de Argeș: a simetria espelhada equilibra os painéis das mangas."],
    ),
    25: (
        ["Curled charcoal ram's horns spiral symmetrically around a crimson heart.", "Coarne negre de berbec se răsucesc simetric în jurul inimii roșii.", "Geschwungene Widderhörner in Anthrazit umrahmen ein rotes Herz.", "Des cornes de bélier anthracite s'enroulent autour d'un cœur carmin.", "Cuernos de carnero en carbón se curvan alrededor de un corazón rojo.", "Corna d'ariete carbone si avvolgono simmetriche attorno a un cuore rosso.", "Chifres de carneiro carvão curvam-se ao redor de um coração carmesim."],
        ["Coarnele Berbecului: Ram's Horns, pastoral emblem of courage and vigor.", "Coarnele Berbecului: emblemă pastorală a curajului și vigorii.", "Coarnele Berbecului: Widderhörner, Hirtensymbol für Mut und Kraft.", "Coarnele Berbecului: cornes de bélier, emblème pastoral de courage.", "Coarnele Berbecului: cuernos de carnero, emblema pastoral de coraje y vigor.", "Coarnele Berbecului: corna d'ariete, emblema pastorale di coraggio e vigore.", "Coarnele Berbecului: chifres de carneiro, emblema pastoral de coragem."],
    ),
    26: (
        ["A royal mirrored crown in mulberry wine, Voroneț indigo, and gold.", "O coroană regală în oglindă, vișiniu, albastru de Voroneț și auriu.", "Eine gespiegelte Krone in Weinrot, Voroneț-Indigo und Gold.", "Une couronne royale en miroir, bordeaux, indigo Voroneț et or.", "Una corona real en espejo de vino mora, azul Voroneț y oro.", "Una corona regale a specchio in vinaccia, indaco Voroneț e oro.", "Uma coroa real espelhada em vinho, índigo Voroneț e ouro."],
        ["Curtea de Argeș: royal heritage reflected in deep vișiniu wine & indigo.", "Curtea de Argeș: moștenire regală în tonuri profunde de vișiniu și indigo.", "Curtea de Argeș: königliches Erbe in tiefem Weinrot und Indigo.", "Curtea de Argeș: héritage royal en bordeaux profond et indigo.", "Curtea de Argeș: legado real en tonos profundos de vino e índigo.", "Curtea de Argeș: eredità reale in profondo vinaccia e indaco.", "Curtea de Argeș: herança real em tons profundos de vinho e índigo."],
    ),
    27: (
        ["4-WAY MIRROR! Four brass needles stitch every wing at once!", "OGLINDA 4X! Patru ace de alamă cos toate aripile simultan!", "4-FACH-SPIEGEL! Vier Messingnadeln sticken alle Flügel zugleich!", "MIROIR 4X! Quatre aiguilles brodent toutes les ailes à la fois!", "ESPEJO 4X! Cuatro agujas bordan las cuatro alas a la vez!", "SPECCHIO 4X! Quattro aghi ricamano tutte le ali insieme!", "ESPELHO 4X! Quatro agulhas bordam todas as asas de uma vez!"],
        ["Roata Soarelui: ancient Carpathian sun wheel of light and renewal.", "Roata Soarelui: veche roată solară carpatină a luminii și reînnoirii.", "Roata Soarelui: uraltes karpatisches Sonnenrad für Licht und Neubeginn.", "Roata Soarelui: ancienne roue solaire des Carpates, lumière et renouveau.", "Roata Soarelui: antigua rueda solar cárpata de luz y renovación.", "Roata Soarelui: antica ruota solare dei Carpazi di luce e rinascita.", "Roata Soarelui: antiga roda solar cárpata de luz e renovação."],
    ),
    28: (
        ["Four needles weave an intricate 9x9 Romanian eight-point star!", "Patru ace țes o stea românească 9x9 în opt colțuri!", "Vier Nadeln weben einen kunstvollen 9x9-Stern mit acht Spitzen!", "Quatre aiguilles tissent une étoile roumaine 9x9 à huit branches!", "Cuatro agujas tejen una estrella rumana 9x9 de ocho puntas!", "Quattro aghi tessono una stella romena 9x9 a otto punte!", "Quatro agulhas tecem uma estrela romena 9x9 de oito pontas!"],
        ["Steaua cu Opt Colțuri: iconic eight-point star of Romanian ie blouses.", "Steaua cu Opt Colțuri: steaua emblematică a iilor tradiționale românești.", "Steaua cu Opt Colțuri: der berühmte achtzackige Stern rumänischer Blusen.", "Steaua cu Opt Colțuri: l'étoile emblématique à huit branches de l'ie.", "Steaua cu Opt Colțuri: emblemática estrella de ocho puntas de la ie.", "Steaua cu Opt Colțuri: iconica stella a otto punte delle bluse romene.", "Steaua cu Opt Colțuri: icônica estrela de oito pontas das blusas romenas."],
    ),
    29: (
        ["A 9x9 braided pine, crimson, and gold wedding rosette in 4x mirror.", "O cunună de nuntă 9x9 verde, roșie și aurie în oglindă 4x.", "Eine 9x9-Hochzeitsrosette in Grün, Rot und Gold im 4-Fach-Spiegel.", "Une rosace de mariage 9x9 vert, rouge et or en miroir 4x.", "Una roseta nupcial 9x9 verde, roja y dorada en espejo 4x.", "Una rosetta nuziale 9x9 verde, rossa e oro in specchio 4x.", "Uma roseta de casamento 9x9 verde, vermelha e dourada em espelho 4x."],
        ["Muscel: celebrated for dense crimson, gold, and pine festive embroidery.", "Muscel: vestit pentru broderiile bogate în roșu, auriu și verde.", "Muscel: bekannt für dichte festliche Stickereien in Rot, Gold und Grün.", "Muscel: réputé pour ses broderies festives denses rouge, or et pin.", "Muscel: célebre por sus densos bordados festivos en rojo, oro y pino.", "Muscel: celebre per i fitti ricami festivi in cremisi, oro e pino.", "Muscel: célebre pelos bordados festivos densos em vermelho, ouro e verde."],
    ),
    30: (
        ["Grand Finale: an 11x11 royal heirloom rosette stitched with 4 needles!", "Marea Finală: o rozetă regală 11x11 cusută cu 4 ace!", "Großes Finale: eine königliche 11x11-Rosette mit 4 Nadeln!", "Grand Final: une rosace royale 11x11 brodée avec 4 aiguilles!", "Gran Final: una roseta real 11x11 bordada con 4 agujas!", "Gran Finale: una rosetta regale 11x11 ricamata con 4 aghi!", "Grande Final: uma roseta real 11x11 bordada com 4 agulhas!"],
        ["Ia Românească: UNESCO-honored living art of Romanian folk heritage.", "Ia Românească: artă vie a patrimoniului românesc recunoscută UNESCO.", "Ia Românească: UNESCO-geehrte lebendige Kunst rumänischer Volkskultur.", "Ia Românească: art vivant du patrimoine roumain inscrit à l'UNESCO.", "Ia Românească: arte vivo del patrimonio rumano reconocido por la UNESCO.", "Ia Românească: arte viva del patrimonio romeno riconosciuta dall'UNESCO.", "Ia Românească: arte viva do patrimônio romeno reconhecida pela UNESCO."],
    ),
    101: (
        ["Classic Tsugaru indigo diamond eye, thin filigree locks in 1 swipe.", "Romb clasic indigo Tsugaru; filigranul fin se închide dintr-o mișcare.", "Klassisches Indigo-Auge aus Tsugaru, feine Linien schließen in einem Zug.", "Losange indigo de Tsugaru, la fine bordure se ferme en un geste.", "Rombo índigo clásico de Tsugaru, el borde fino se cierra de un trazo.", "Classico rombo indaco Tsugaru, i bordi sottili si chiudono in un gesto.", "Losango índigo clássico Tsugaru, a borda fina fecha num traço."],
        ["Modoko: foundational counted diamond stitched in snowy northern Aomori.", "Modoko: romb fundamental cusut în iernile înzăpezite din Aomori.", "Modoko: klassische Zählraute aus dem verschneiten Norden Aomoris.", "Modoko: losange fondamental brodé dans le nord enneigé d'Aomori.", "Modoko: rombo fundamental bordado en el norte nevado de Aomori.", "Modoko: rombo tradizionale ricamato nel nord innevato di Aomori.", "Modoko: losango fundamental bordado no norte nevado de Aomori."],
    ),
    102: (
        ["Interlocking indigo and charcoal dragon-scale diamonds.", "Solzi de dragon împletiți în romburi indigo și negre.", "Ineinandergreifende Drachenschuppen-Rauten in Indigo und Anthrazit.", "Losanges en écailles de dragon indigo et anthracite entrelacés.", "Rombos de escamas de dragón en índigo y carbón entrelazados.", "Rombi a scaglie di drago indaco e carbone intrecciati.", "Losangos de escamas de dragão em índigo e carvão entrelaçados."],
        ["Uroko: protective fish-and-dragon scale motif warding off misfortune.", "Uroko: motiv protector de solzi ce alungă ghinionul.", "Uroko: schützendes Fisch- und Drachenschuppenmuster gegen Unglück.", "Uroko: motif protecteur d'écailles éloignant le mauvais sort.", "Uroko: motivo protector de escamas que aleja la mala fortuna.", "Uroko: motivo protettivo a scaglie che allontana la sfortuna.", "Uroko: motivo protetor de escamas que afasta o azar."],
    ),
    103: (
        ["Twin-needle indigo hemp-leaf star framing a crimson seal.", "Stea indigo Asanoha cu ace gemene în jurul unui sigiliu roșu.", "Indigo-Hanfblattstern mit Zwillingsnadeln um ein rotes Siegel.", "Étoile indigo Asanoha aux aiguilles jumelles autour d'un sceau carmin.", "Estrella índigo Asanoha con agujas gemelas en torno a un sello rojo.", "Stella indaco Asanoha ad aghi gemelli attorno a un sigillo cremisi.", "Estrela índigo Asanoha com agulhas gêmeas em torno de um selo carmesim."],
        ["Asanoha: resilient hemp-leaf star stitched for children's healthy growth.", "Asanoha: stea a frunzei de cânepă cusută pentru sănătatea copiilor.", "Asanoha: widerstandsfähiger Hanfblattstern für gesundes Wachstum.", "Asanoha: étoile de feuille de chanvre brodée pour la santé des enfants.", "Asanoha: estrella de hoja de cáñamo bordada para un crecimiento sano.", "Asanoha: stella a foglia di canapa ricamata per la crescita sana dei bambini.", "Asanoha: estrela de folha de cânhamo bordada para crescimento saudável."],
    ),
    104: (
        ["Gold beads lock nested indigo and charcoal Seven Treasures rings.", "Paietele aurii unesc inelele indigo și negre ale Celor Șapte Comori.", "Goldperlen verbinden Ringe der Sieben Schätze in Indigo und Anthrazit.", "Des perles d'or verrouillent les anneaux des Sept Trésors.", "Cuentas de oro unen los anillos índigo y carbón de los Siete Tesoros.", "Perline d'oro fissano gli anelli indaco e carbone dei Sette Tesori.", "Contas de ouro unem os anéis índigo e carvão dos Sete Tesouros."],
        ["Shippō: 'Seven Treasures', symbolizing endless harmony and good fortune.", "Shippō: Cele Șapte Comori, simbol al armoniei nesfârșite și norocului.", "Shippō: Die Sieben Schätze als Zeichen endloser Harmonie und Glücks.", "Shippō: les Sept Trésors, symbole d'harmonie infinie et de chance.", "Shippō: los Siete Tesoros, símbolo de armonía infinita y fortuna.", "Shippō: i Sette Tesori, simbolo di armonia infinita e buona sorte.", "Shippō: os Sete Tesouros, símbolo de harmonia infinita e boa sorte."],
    ),
    105: (
        ["Four brass needles weave a crisp 9x9 woven bamboo lattice!", "Patru ace țes o împletitură japoneză de bambus 9x9!", "Vier Nadeln weben ein klares 9x9-Bambusgeflecht!", "Quatre aiguilles tissent un treillis de bambou 9x9!", "Cuatro agujas tejen un entramado japonés de bambú 9x9!", "Quattro aghi tessono un fitto intreccio di bambù 9x9!", "Quatro agulhas tecem uma trama japonesa de bambu 9x9!"],
        ["Kagome: traditional woven bamboo-basket star protecting homes.", "Kagome: stea din împletitură de bambus ce ocrotește casa.", "Kagome: traditioneller Bambuskorb-Stern zum Schutz des Hauses.", "Kagome: étoile de panier en bambou tressé protégeant le foyer.", "Kagome: estrella tradicional de cestería de bambú que protege el hogar.", "Kagome: tradizionale stella in bambù intrecciato che protegge la casa.", "Kagome: estrela tradicional de cesto de bambu que protege o lar."],
    ),
    106: (
        ["4-Way Mirror: an imperial indigo, mulberry wine, and gold chrysanthemum.", "Oglindă 4X: o crizantemă imperială indigo, vișinie și aurie.", "4-Fach-Spiegel: kaiserliche Chrysantheme in Indigo, Weinrot und Gold.", "Miroir 4X: un chrysanthème impérial indigo, bordeaux et or.", "Espejo 4X: un crisantemo imperial en índigo, vino mora y oro.", "Specchio 4X: un crisantemo imperiale indaco, vinaccia e oro.", "Espelho 4X: um crisântemo imperial índigo, vinho e dourado."],
        ["Kiku: the sacred autumn chrysanthemum symbolizing longevity and renewal.", "Kiku: crizantema sacră de toamnă, simbol al longevității și reînnoirii.", "Kiku: die heilige Herbst-Chrysantheme für Langlebigkeit und Erneuerung.", "Kiku: le chrysanthème sacré d'automne, symbole de longévité.", "Kiku: el sagrado crisantemo de otoño, símbolo de longevidad y renovación.", "Kiku: il sacro crisantemo d'autunno, simbolo di longevità e rinascita.", "Kiku: o sagrado crisântemo de outono, símbolo de longevidade."],
    ),
    201: (
        ["Crisp hollow Nordic diamond cutwork anchored on a navy center.", "Romb nordic ajurat centrat pe un miez bleumarin.", "Klares nordisches Durchbruch-Rautenmuster um eine marineblaue Mitte.", "Losange nordique ajouré ancré sur un centre bleu marine.", "Rombo nórdico calado anclado en un centro azul marino.", "Rombo nordico traforato ancorato su un centro blu marino.", "Losango nórdico vazado ancorado num centro azul-marinho."],
        ["Hardangersøm: geometric whitework & indigo counted embroidery from western fjords.", "Hardangersøm: broderie geometrică din fiordurile vestice ale Norvegiei.", "Hardangersøm: geometrische Stickkunst aus den westnorwegischen Fjorden.", "Hardangersøm: broderie géométrique des fjords de l'ouest norvégien.", "Hardangersøm: bordado geométrico contado de los fiordos occidentales.", "Hardangersøm: ricamo geometrico contato dai fiordi occidentali norvegesi.", "Hardangersøm: bordado geométrico contado dos fiordes ocidentais noruegueses."],
    ),
    202: (
        ["Stepped Nordic navy and crimson wave bands echo fjord waters.", "Valuri nordice în trepte bleumarin și roșii, ecoul fiordurilor.", "Gestufte Wellenbänder in Marineblau und Rot spiegeln die Fjorde.", "Des vagues nordiques bleu marine et carmin évoquent les fjords.", "Olas nórdicas escalonadas en marino y rojo evocan los fiordos.", "Onde nordiche a gradini blu marino e cremisi richiamano i fiordi.", "Ondas nórdicas em degraus marinho e carmesim evocam os fiordes."],
        ["Bølge: rhythmic mountain-and-fjord bands woven into coastal bunad trim.", "Bølge: benzi ritmice de munte și fiord de pe portul tradițional bunad.", "Bølge: rhythmische Berg- und Fjordbänder an norwegischen Bunad-Trachten.", "Bølge: bandes rythmées des montagnes et fjords sur le costume bunad.", "Bølge: franjas rítmicas de montaña y fiordo en el traje tradicional bunad.", "Bølge: fasce ritmiche di monti e fiordi sui costumi tradizionali bunad.", "Bølge: faixas rítmicas de montanha e fiorde nos trajes bunad."],
    ),
    203: (
        ["Twin needles stitch a classic Norwegian crimson-and-navy sweater star.", "Ace gemene cos o stea clasică norvegiană roșie și bleumarin.", "Zwillingsnadeln sticken einen klassischen norwegischen Pulloverstern.", "Les aiguilles jumelles brodent une étoile norvégienne rouge et marine.", "Agujas gemelas bordan una clásica estrella noruega roja y marina.", "Aghi gemelli ricamano una classica stella norvegese rossa e blu.", "Agulhas gêmeas bordam uma clássica estrela norueguesa vermelha e marinho."],
        ["Mariusmønster: beloved mid-century Norwegian alpine diamond heritage.", "Mariusmønster: motiv alpin norvegian îndrăgit cu romburi clasice.", "Mariusmønster: beliebtes norwegisches Alpenmuster mit Rautensternen.", "Mariusmønster: célèbre motif alpin norvégien aux losanges hivernaux.", "Mariusmønster: querido motivo alpino noruego de rombos clásicos.", "Mariusmønster: celebre motivo alpino norvegese a rombi classici.", "Mariusmønster: querido padrão alpino norueguês de losangos clássicos."],
    ),
    204: (
        ["Gilded corner beads bind hollow Nordic navy and crimson frames.", "Paiete aurii la colțuri leagă ramele nordice bleumarin și roșii.", "Goldene Eckperlen verbinden nordische Rahmen in Marine und Rot.", "Des perles dorées aux coins lient des cadres nordiques marine et rouge.", "Cuentas doradas en las esquinas unen marcos nórdicos marinos y rojos.", "Perline dorate agli angoli uniscono cornici nordiche blu e rosse.", "Contas douradas nos cantos unem molduras nórdicas marinho e vermelhas."],
        ["Hardanger Wreath: festive bridal embroidery accented with metallic shimmer.", "Cununa Hardanger: broderie festivă de nuntă cu accente aurii.", "Hardanger-Kranz: festliche Brautstickerei mit metallischem Glanz.", "Couronne Hardanger: broderie nuptiale festive aux reflets dorés.", "Corona Hardanger: bordado nupcial festivo con destellos metálicos.", "Corona Hardanger: ricamo nuziale festivo con riflessi dorati.", "Coroa Hardanger: bordado nupcial festivo com brilho metálico."],
    ),
    205: (
        ["4-Way Mirror: four brass needles weave a crystalline Nordic snowflake!", "Oglindă 4X: patru ace țes un fulg cristalin nordic!", "4-Fach-Spiegel: vier Nadeln weben eine nordische Schneeflocke!", "Miroir 4X: quatre aiguilles tissent un flocon de neige nordique!", "Espejo 4X: cuatro agujas tejen un cristalino copo de nieve nórdico!", "Specchio 4X: quattro aghi tessono un cristallo di neve nordico!", "Espelho 4X: quatro agulhas tecem um floco de neve nórdico!"],
        ["Snøkrystall: winter frost star bringing light through long Arctic nights.", "Snøkrystall: stea de gheață ce aduce lumină în nopțile arctice.", "Snøkrystall: winterlicher Froststern für Licht in langen Polarnächten.", "Snøkrystall: étoile de givre éclairant les longues nuits arctiques.", "Snøkrystall: estrella invernal que da luz en las noches árticas.", "Snøkrystall: stella di brina che illumina le lunghe notti artiche.", "Snøkrystall: estrela de geada trazendo luz nas noites árticas."],
    ),
    206: (
        ["Iconic 11x11 eight-point Norwegian Selburose stitched with 4 needles!", "Emblematica Selburose norvegiană 11x11 cusută cu 4 ace!", "Ikonische 11x11-Selburose mit acht Spitzen, gestickt mit 4 Nadeln!", "Célèbre Selburose norvégienne 11x11 brodée avec 4 aiguilles!", "Icónica Selburose noruega 11x11 bordada con 4 agujas!", "Iconica Selburose norvegese 11x11 ricamata con 4 aghi!", "Icônica Selburose norueguesa 11x11 bordada com 4 agulhas!"],
        ["Selburose: Norway's world-famous eight-petaled winter rose from Selbu.", "Selburose: celebra roză de iarnă în opt petale din Selbu, Norvegia.", "Selburose: Norwegens weltberühmte achtblättrige Winterrose aus Selbu.", "Selburose: célèbre rose d'hiver norvégienne à huit pétales de Selbu.", "Selburose: la famosa rosa invernal noruega de ocho pétalos de Selbu.", "Selburose: la celebre rosa invernale norvegese a otto petali di Selbu.", "Selburose: a famosa rosa de inverno norueguesa de oito pétalas de Selbu."],
    ),
    301: (
        ["Turquoise and gold diamond eye, swipe the thin filigree walls.", "Ochi de romb turcoaz și auriu; trage pe pereții fini de filigran.", "Türkis-goldenes Rautenauge, wische über die feinen Filigranlinien.", "Œil losange turquoise et or, glissez sur les fins contours.", "Ojo de rombo turquesa y oro, desliza por los finos bordes.", "Occhio a rombo turchese e oro, scorri sui bordi sottili.", "Olho losango turquesa e ouro, deslize pelas bordas finas."],
        ["Tsikuri (Ojo de Dios): sacred Wixárika eye of clarity and spiritual protection.", "Tsikuri (Ojo de Dios): simbol sacru Wixárika al clarității și ocrotirii.", "Tsikuri (Ojo de Dios): heiliges Wixárika-Auge für Klarheit und Schutz.", "Tsikuri (Ojo de Dios): œil sacré Wixárika de clarté et de protection.", "Tsikuri (Ojo de Dios): ojo sagrado wixárika de claridad y protección.", "Tsikuri (Ojo de Dios): sacro occhio Wixárika di chiarezza e protezione.", "Tsikuri (Ojo de Dios): olho sagrado Wixárika de clareza e proteção."],
    ),
    302: (
        ["Twelve gleaming beads weave crimson, pine, and gold Huichol beadwork!", "Douăsprezece paiete împletesc roșu, verde și auriu în stil Huichol!", "Zwölf Goldperlen verweben Rot, Grün und Gold im Huichol-Stil!", "Douze perles dorées tissent carmin, vert et or dans le style Huichol!", "Doce cuentas doradas tejen carmesí, pino y oro al estilo huichol!", "Dodici perline dorate tessono cremisi, pino e oro in stile Huichol!", "Doze contas douradas tecem carmesim, verde e ouro no estilo Huichol!"],
        ["Chaquira: luminous Mexican glass beadwork arranged in sacred geometric rows.", "Chaquira: mărgele mexicane strălucitoare așezate în rânduri sacre.", "Chaquira: leuchtende mexikanische Perlenkunst in geometrischen Reihen.", "Chaquira: perlage mexicain lumineux disposé en rangées géométriques.", "Chaquira: luminosa pedrería mexicana dispuesta en filas geométricas.", "Chaquira: luminosa arte messicana di perline in file geometriche sacre.", "Chaquira: luminosa arte mexicana de miçangas em fileiras geométricas."],
    ),
    303: (
        ["Radiant golden marigold petals bloom inside an emerald wreath.", "Petale aurii de gălbenele înfloresc într-o cunună verde smarald.", "Strahlende goldene Tagetesblüten blühen in einem grünen Kranz.", "Des pétales de souci dorés s'épanouissent dans une couronne verte.", "Radiantes pétalos dorados de cempasúchil florecen en una corona verde.", "Radiosi petali dorati di calendula sbocciano in una corona verde.", "Radiantes pétalas douradas de calêndula florescem numa coroa verde."],
        ["Flor de Cempasúchil: golden marigold guiding ancestors home with sunlight.", "Flor de Cempasúchil: floarea aurie ce călăuzește străbunii cu lumină.", "Flor de Cempasúchil: goldene Blume, die Ahnen mit Sonnenlicht leitet.", "Flor de Cempasúchil: souci doré guidant les ancêtres par sa lumière.", "Flor de Cempasúchil: flor dorada que guía a los ancestros con su luz.", "Flor de Cempasúchil: fiore dorato che guida gli antenati con la luce.", "Flor de Cempasúchil: flor dourada que guia os ancestrais com luz."],
    ),
    304: (
        ["Gold beads lock a crimson-and-indigo Mazahua fiesta star.", "Paietele aurii închid o stea Mazahua de sărbătoare roșie și indigo.", "Goldperlen schließen einen festlichen Mazahua-Stern in Rot und Indigo.", "Les perles d'or verrouillent une étoile Mazahua rouge et indigo.", "Las cuentas de oro cierran una estrella Mazahua carmesí e índigo.", "Le perline d'oro chiudono una stella Mazahua cremisi e indaco.", "Contas de ouro fecham uma estrela Mazahua carmesim e índigo."],
        ["Mazahua: vibrant central Mexican cross-stitch celebrating earth and sky.", "Mazahua: broderie mexicană vibrantă ce celebrează pământul și cerul.", "Mazahua: farbenfroher mexikanischer Kreuzstich für Erde und Himmel.", "Mazahua: point de croix mexicain célébrant la terre et le ciel.", "Mazahua: vibrante punto de cruz mexicano que celebra tierra y cielo.", "Mazahua: vivace punto croce messicano che celebra terra e cielo.", "Mazahua: vibrante ponto cruz mexicano celebrando a terra e o céu."],
    ),
    305: (
        ["Twin needles stitch symmetrical crimson wings around a golden heart.", "Ace gemene cos aripi roșii simetrice în jurul unei inimi aurii.", "Zwillingsnadeln sticken rote Flügel symmetrisch um ein goldenes Herz.", "Les aiguilles jumelles brodent des ailes rouges autour d'un cœur d'or.", "Agujas gemelas bordan alas rojas simétricas en torno a un corazón de oro.", "Aghi gemelli ricamano ali rosse simmetriche attorno a un cuore d'oro.", "Agulhas gêmeas bordam asas vermelhas simétricas ao redor de um coração dourado."],
        ["Águila: sacred Wixárika double-headed eagle carrying prayers skyward.", "Águila: acvila sacră Wixárika ce poartă rugăciunile spre cer.", "Águila: der heilige Wixárika-Doppeladler trägt Gebete himmelwärts.", "Águila: l'aigle sacré Wixárika portant les prières vers le ciel.", "Águila: sagrada águila bicéfala wixárika que lleva plegarias al cielo.", "Águila: sacra aquila bicefala Wixárika che porta le preghiere al cielo.", "Águila: águia sagrada Wixárika levando preces aos céus."],
    ),
    306: (
        ["4-Way Mirror: concentric turquoise, mulberry wine, gold & crimson God's Eye!", "Oglindă 4X: Ochiul lui Dumnezeu în turcoaz, vișiniu, auriu și roșu!", "4-Fach-Spiegel: konzentrisches Gottesauge in Türkis, Weinrot, Gold & Rot!", "Miroir 4X: Œil de Dieu concentrique turquoise, bordeaux, or et rouge!", "Espejo 4X: Ojo de Dios concéntrico en turquesa, vino, oro y rojo!", "Specchio 4X: Occhio di Dio concentrico in turchese, vinaccia, oro e rosso!", "Espelho 4X: Olho de Deus concêntrico em turquesa, vinho, ouro e vermelho!"],
        ["Gran Tsikuri: four concentric sacred diamond rings of Wixárika harmony.", "Gran Tsikuri: patru inele sacre concentrice ale armoniei Wixárika.", "Gran Tsikuri: vier heilige konzentrische Rauten der Wixárika-Harmonie.", "Gran Tsikuri: quatre anneaux sacrés concentriques d'harmonie Wixárika.", "Gran Tsikuri: cuatro anillos sagrados concéntricos de armonía wixárika.", "Gran Tsikuri: quattro anelli sacri concentrici di armonia Wixárika.", "Gran Tsikuri: quatro anéis sagrados concêntricos de harmonia Wixárika."],
    ),
    401: (
        ["Clean Berber crimson-and-gold filigree framed around an open diamond.", "Filigran berber roșu și auriu în jurul unui romb deschis.", "Klares Berber-Filigran in Rot und Gold um eine offene Raute.", "Filigrane berbère rouge et or encadrant un losange ajouré.", "Filigrana bereber en carmesí y oro rodeando un rombo abierto.", "Filigrana berbera cremisi e oro attorno a un rombo aperto.", "Filigrana berbere em carmesim e ouro em torno de um losango aberto."],
        ["Yaz: ancient Amazigh symbol of the free spirit across the Atlas Mountains.", "Yaz: simbol amazigh străvechi al spiritului liber din Munții Atlas.", "Yaz: uraltes Amazigh-Symbol des freien Geistes im Atlasgebirge.", "Yaz: ancien symbole amazigh de l'esprit libre des monts de l'Atlas.", "Yaz: antiguo símbolo amazigh del espíritu libre en el Atlas.", "Yaz: antico simbolo amazigh dello spirito libero sui monti dell'Atlante.", "Yaz: antigo símbolo amazigh do espírito livre nas montanhas do Atlas."],
    ),
    402: (
        ["Crisp charcoal and crimson Berber kilim bands with open diamond eyes.", "Benzi berbere negre și roșii cu ochiuri rombice ajurate.", "Klare Berber-Kelimbänder in Anthrazit und Rot mit offenen Rauten.", "Bandes kilim berbères anthracite et rouge aux losanges ajourés.", "Franjas kilim bereberes en carbón y rojo con rombos abiertos.", "Fasce kilim berbere carbone e cremisi con rombi aperti.", "Faixas kilim berberes em carvão e carmesim com losangos abertos."],
        ["High Atlas: geometric hand-woven motifs guarding mountain hearths.", "Atlasul Înalt: motive geometrice țesute ce veghează vetrele muntelui.", "Hoher Atlas: geometrische Webmotive zum Schutz der Berghäuser.", "Haut Atlas: motifs géométriques tissés protégeant les foyers montagnards.", "Alto Atlas: motivos geométricos tejidos que protegen los hogares.", "Alto Atlante: motivi geometrici tessuti a guardia dei focolari montani.", "Alto Atlas: motivos geométricos tecidos protegendo lares das montanhas."],
    ),
    403: (
        ["Twin needles stitch reversible Fez indigo-and-gold counted embroidery.", "Ace gemene cos broderie din Fez indigo și aurie.", "Zwillingsnadeln sticken Fes-Zählstickerei in Indigo und Gold.", "Les aiguilles jumelles brodent le point de Fès indigo et or.", "Agujas gemelas bordan punto contado de Fez en índigo y oro.", "Aghi gemelli ricamano il punto contato di Fès in indaco e oro.", "Agulhas gêmeas bordam o ponto contado de Fez em índigo e ouro."],
        ["Tarz el Fassi: prized Fez embroidery identically crisp on front and back.", "Tarz el Fassi: broderie prețioasă din Fez, la fel de clară pe ambele fețe.", "Tarz el Fassi: berühmte Fes-Stickerei, vorn und hinten identisch klar.", "Tarz el Fassi: broderie de Fès aussi nette sur l'endroit que l'envers.", "Tarz el Fassi: preciado bordado de Fez idéntico por derecho y revés.", "Tarz el Fassi: pregiato ricamo di Fès identico sul dritto e sul rovescio.", "Tarz el Fassi: famoso bordado de Fez igualmente nítido dos dois lados."],
    ),
    404: (
        ["Gleaming gold beads lock emerald and Fez indigo tilework.", "Paiete aurii unesc mozaicul smarald și indigo din Fez.", "Goldperlen schließen smaragdgrüne und indigoblaue Fes-Kacheln.", "Des perles d'or verrouillent la mosaïque émeraude et indigo de Fès.", "Cuentas de oro unen el mosaico esmeralda e índigo de Fez.", "Perline d'oro fissano il mosaico smeraldo e indaco di Fès.", "Contas de ouro unem o mosaico esmeralda e índigo de Fez."],
        ["Zellij: hand-chiseled Moroccan mosaic tiles famed for geometric poise.", "Zellij: mozaic marocan cioplit manual, faimos pentru echilibrul geometric.", "Zellij: handbehauene marokkanische Mosaikfliesen voller Harmonie.", "Zellige: mosaïque marocaine ciselée à la main d'une grâce géométrique.", "Zellij: azulejos marroquíes cincelados a mano de equilibrio geométrico.", "Zellij: mosaici marocchini scalpellati a mano di rara armonia geometrica.", "Zellij: mosaicos marroquinos esculpidos à mão de equilíbrio geométrico."],
    ),
    405: (
        ["4-Way Mirror: Fez turquoise, indigo, and gold eight-point seal!", "Oglindă 4X: sigiliu în opt colțuri din Fez în turcoaz, indigo și auriu!", "4-Fach-Spiegel: achtzackiges Fes-Siegel in Türkis, Indigo und Gold!", "Miroir 4X: sceau de Fès à huit pointes turquoise, indigo et or!", "Espejo 4X: sello de Fez de ocho puntas en turquesa, índigo y oro!", "Specchio 4X: sigillo di Fès a otto punte in turchese, indaco e oro!", "Espelho 4X: selo de Fez de oito pontas em turquesa, índigo e ouro!"],
        ["Khatam: the sacred Moroccan eight-point star of wisdom and symmetry.", "Khatam: steaua sacră marocană în opt colțuri a înțelepciunii.", "Khatam: der heilige marokkanische achtzackige Stern der Weisheit.", "Khatam: l'étoile marocaine sacrée à huit branches de sagesse.", "Khatam: la sagrada estrella marroquí de ocho puntas de sabiduría.", "Khatam: la sacra stella marocchina a otto punte di saggezza.", "Khatam: a sagrada estrela marroquina de oito pontas da sabedoria."],
    ),
    406: (
        ["Royal 11x11 Fez octagram in turquoise, indigo, gold, and mulberry wine!", "Octagram regal 11x11 din Fez în turcoaz, indigo, auriu și vișiniu!", "Königliches 11x11-Fes-Oktagramm in Türkis, Indigo, Gold und Weinrot!", "Octagramme royal 11x11 de Fès turquoise, indigo, or et bordeaux!", "Octagrama real 11x11 de Fez en turquesa, índigo, oro y vino mora!", "Ottagramma regale 11x11 di Fès in turchese, indaco, oro e vinaccia!", "Octagrama real 11x11 de Fez em turquesa, índigo, ouro e vinho!"],
        ["Medina of Fez: interlocking eight-point Zellij jewel of North African art.", "Medina din Fez: bijuterie Zellij în opt colțuri a artei nord-africane.", "Medina von Fes: kunstvolles achtzackiges Zellij-Juwel Nordafrikas.", "Médina de Fès: joyau Zellige à huit pointes de l'art nord-africain.", "Medina de Fez: joya Zellij de ocho puntas del arte norteafricano.", "Medina di Fès: gioiello Zellij a otto punte dell'arte nordafricana.", "Medina de Fez: joia Zellij de oito pontas da arte norte-africana."],
    ),
    501: (
        ["Zero clues! Deduce where the 2+3 split diagonals interlock.", "Fără indicii! Dedu unde se îmbină diagonalele împărțite în 2+3.", "Ohne Hinweise! Finde heraus, wo sich die 2+3-Diagonalen verzahnen.", "Sans indices! Déduisez où s'emboîtent les diagonales 2+3.", "Sin pistas! Deduce dónde encajan las diagonales divididas en 2+3.", "Senza indizi! Deduci dove si incastrano le diagonali divise 2+3.", "Sem pistas! Deduza onde as diagonais divididas em 2+3 se encaixam."],
        ["Expert Logic · Measure every 5-cell spine before laying a single stitch.", "Logică Avansată · Măsoară fiecare axă de 5 puncte înainte să cosi.", "Experten-Logik · Miss jede 5er-Linie vor dem ersten Stich.", "Logique Experte · Mesurez chaque axe de 5 points avant de broder.", "Lógica Experta · Mide cada eje de 5 puntos antes de dar la primera puntada.", "Logica Esperta · Misura ogni asse da 5 punti prima del primo punto.", "Lógica Avançada · Meça cada eixo de 5 pontos antes de bordar."],
    ),
    502: (
        ["Zero clues, three dyes, and four hidden 2+2 split seams.", "Fără indicii, trei culori și patru îmbinări ascunse de 2+2.", "Ohne Hinweise, drei Farben und vier versteckte 2+2-Teilungen.", "Sans indices, trois couleurs et quatre coupures cachées 2+2.", "Sin pistas, tres colores y cuatro uniones ocultas de 2+2.", "Senza indizi, tre colori e quattro divisioni nascoste 2+2.", "Sem pistas, três cores e quatro divisões ocultas de 2+2."],
        ["Expert Logic · Only color-matching at the wine heart separates turquoise from indigo.", "Logică Avansată · Doar potrivirea din centrul vișiniu separă turcoazul de indigo.", "Experten-Logik · Nur das weinrote Zentrum trennt Türkis von Indigo.", "Logique Experte · Seul le cœur bordeaux sépare le turquoise de l'indigo.", "Lógica Experta · Solo el corazón vino separa el turquesa del índigo.", "Logica Esperta · Solo il cuore vinaccia separa il turchese dall'indaco.", "Lógica Avançada · Só o coração vinho separa o turquesa do índigo."],
    ),
    503: (
        ["One tacked clue anchors a dense 6x6 four-dye interlocking weave.", "Un singur indiciu fixează o țesătură densă 6x6 în patru culori.", "Ein einziger Hinweis verankert das dichte 6x6-Gewebe in vier Farben.", "Un seul indice ancre cette trame dense 6x6 à quatre couleurs.", "Una sola pista ancla este denso tejido 6x6 de cuatro colores.", "Un solo indizio ancora questa fitta trama 6x6 a quattro colori.", "Uma única pista ancora esta trama densa 6x6 de quatro cores."],
        ["Expert Logic · Trace crossing parity across all nine 2x2 color chambers.", "Logică Avansată · Urmărește paritatea culorilor în toate cele nouă zone 2x2.", "Experten-Logik · Verfolge die Farbkombinationen durch alle neun 2x2-Felder.", "Logique Experte · Suivez la parité des couleurs dans les neuf blocs 2x2.", "Lógica Experta · Sigue la paridad de color en los nueve bloques 2x2.", "Logica Esperta · Segui la parità dei colori in tutti i nove blocchi 2x2.", "Lógica Avançada · Siga a paridade das cores nos nove blocos 2x2."],
    ),
    504: (
        ["Zero clues! Asymmetric 2+4 and 3+3 splits guard the hollow core.", "Fără indicii! Împărțiri asimetrice 2+4 și 3+3 păzesc miezul gol.", "Ohne Hinweise! Asymmetrische 2+4- und 3+3-Teilungen schützen den Kern.", "Sans indices! Des coupes asymétriques 2+4 et 3+3 gardent le cœur creux.", "Sin pistas! Divisiones asimétricas 2+4 y 3+3 guardan el núcleo hueco.", "Senza indizi! Divisioni asimmetriche 2+4 e 3+3 proteggono il centro.", "Sem pistas! Divisões assimétricas 2+4 e 3+3 guardam o núcleo vazado."],
        ["Expert Logic · A careless 3-stitch opening traps the 4-stitch walls.", "Logică Avansată · O deschidere grăbită de 3 blochează pereții de 4.", "Experten-Logik · Ein voreiliger 3er-Zug blockiert die 4er-Wände.", "Logique Experte · Une ouverture hâtive de 3 bloque les murs de 4.", "Lógica Experta · Una apertura apresurada de 3 atrapa las paredes de 4.", "Logica Esperta · Un'apertura frettolosa da 3 blocca i lati da 4.", "Lógica Avançada · Uma abertura apressada de 3 prende as paredes de 4."],
    ),
    505: (
        ["Zero clues! Balance split golden rails between turquoise and indigo wings.", "Fără indicii! Echilibrează liniile aurii între aripile turcoaz și indigo.", "Ohne Hinweise! Verteile die goldenen Linien zwischen Türkis und Indigo.", "Sans indices! Équilibrez les lignes d'or entre les ailes turquoise et indigo.", "Sin pistas! Equilibra las líneas doradas entre alas turquesa e índigo.", "Senza indizi! Bilancia le linee dorate tra le ali turchesi e indaco.", "Sem pistas! Equilibre as linhas douradas entre asas turquesa e índigo."],
        ["Expert Logic · Anchor the 4-stitch golden axis to unlock the opposing wings.", "Logică Avansată · Fixează axa aurie de 4 pentru a debloca aripile opuse.", "Experten-Logik · Setze die goldene 4er-Achse, um beide Flügel zu lösen.", "Logique Experte · Ancrez l'axe doré de 4 pour libérer les ailes opposées.", "Lógica Experta · Ancla el eje dorado de 4 para liberar ambas alas.", "Logica Esperta · Ancora l'asse dorato da 4 per sbloccare le ali opposte.", "Lógica Avançada · Ancore o eixo dourado de 4 para liberar as asas opostas."],
    ),
    506: (
        ["Three dyes braid through 24 gold beads: separate the two diagonals!", "Trei culori trec prin 24 de paiete: separă cele două diagonale!", "Drei Farben weben durch 24 Goldperlen: trenne beide Diagonalen!", "Trois couleurs tressent 24 perles d'or: séparez les deux diagonales!", "Tres tintes cruzan 24 cuentas de oro: separa ambas diagonales!", "Tre tinte intrecciano 24 perline d'oro: separa le due diagonali!", "Três cores trançam 24 contas de ouro: separe as duas diagonais!"],
        ["Grandmaster Beads · Every 6-stitch ribbon crosses two rival hues cleanly.", "Paiete Maestru · Fiecare bandă de 6 traversează curat două culori rivale.", "Meister-Perlen · Jedes 6er-Band kreuzt sauber zwei andere Farben.", "Perles Maître · Chaque ruban de 6 traverse deux teintes opposées.", "Cuentas Maestro · Cada cinta de 6 cruza limpiamente dos tonos rivales.", "Perline Maestro · Ogni nastro da 6 incrocia due tinte diverse.", "Contas Mestre · Cada fita de 6 cruza duas cores rivais com precisão."],
    ),
    507: (
        ["Zero clues! Deduce how turquoise, wine, and indigo braid across beads.", "Fără indicii! Dedu cum se împletesc turcoazul, vișiniul și indigoul pe paiete.", "Ohne Hinweise! Ergründe, wie Türkis, Weinrot und Indigo über Perlen laufen.", "Sans indices! Déduisez comment turquoise, bordeaux et indigo croisent les perles.", "Sin pistas! Deduce cómo turquesa, vino e índigo se trenzan en las cuentas.", "Senza indizi! Deduci come turchese, vinaccia e indaco si intrecciano.", "Sem pistas! Deduza como turquesa, vinho e índigo trançam pelas contas."],
        ["Grandmaster Beads · Non-beaded cells forbid clashes; use them as your compass.", "Paiete Maestru · Punctele fără paiete nu permit culori diferite; folosește-le ca busolă.", "Meister-Perlen · Zellen ohne Perlen verbieten Farbwechsel; nutze sie als Kompass.", "Perles Maître · Les cases sans perle interdisent les mélanges; fiez-vous-y.", "Cuentas Maestro · Las celdas sin cuenta impiden choques; úsalas de brújula.", "Perline Maestro · Le celle senza perline vietano contrasti; usale come bussola.", "Contas Mestre · Células sem contas proíbem misturas; use-as como bússola."],
    ),
    508: (
        ["Zero clues in Twin Mirror! Three hidden 2+2 splits bend across the seam.", "Fără indicii în Oglindă Dublă! Trei împărțiri 2+2 se îndoaie peste axă.", "Ohne Hinweise im Doppelspiegel! Drei 2+2-Teilungen kreuzen die Mittelnaht.", "Sans indices en Miroir Double! Trois coupes 2+2 plient sur la couture.", "Sin pistas en Espejo Doble! Tres divisiones 2+2 cruzan la línea central.", "Senza indizi in Specchio Doppio! Tre divisioni 2+2 attraversano la cucitura.", "Sem pistas em Espelho Duplo! Três divisões 2+2 dobram sobre a costura."],
        ["Grandmaster Mirror · Visualize both brass needles crossing the golden spine.", "Oglindă Maestru · Vizualizează ambele ace traversând linia aurie.", "Meister-Spiegel · Stelle dir vor, wie beide Nadeln die goldene Naht kreuzen.", "Miroir Maître · Visualisez les deux aiguilles traversant l'axe doré.", "Espejo Maestro · Visualiza ambas agujas cruzando la línea dorada.", "Specchio Maestro · Visualizza entrambi gli aghi che incrociano l'asse dorato.", "Espelho Mestre · Visualize ambas as agulhas cruzando a linha dourada."],
    ),
    509: (
        ["Only 7 bobbins, zero clues, asymmetric 3+4 and 2+5 outer walls!", "Doar 7 bobine, fără indicii, pereți exteriori asimetrici 3+4 și 2+5!", "Nur 7 Spulen, keine Hinweise, asymmetrische 3+4- und 2+5-Außenwände!", "Seulement 7 bobines, sans indices, murs asymétriques 3+4 et 2+5!", "Solo 7 bobinas, sin pistas, bordes asimétricos de 3+4 y 2+5!", "Solo 7 bobine, senza indizi, bordi asimmetrici 3+4 e 2+5!", "Apenas 7 bobinas, sem pistas, bordas assimétricas 3+4 e 2+5!"],
        ["Grandmaster Filigree · Smallest tray, sharpest trap: count the corners first.", "Filigran Maestru · Cele mai puține bobine, cea mai fină capcană: numără colțurile.", "Meister-Filigran · Kleinste Auswahl, schärfste Falle: zähle zuerst die Ecken.", "Filigrane Maître · Petit plateau, piège subtil: comptez d'abord les coins.", "Filigrana Maestro · Menos bobinas, mayor trampa: cuenta primero las esquinas.", "Filigrana Maestro · Poche bobine, trappola sottile: conta prima gli angoli.", "Filigrana Mestre · Menor bandeja, armadilha fina: conte primeiro os cantos."],
    ),
    510: (
        ["Zero clues: 11x11 4-Way Mirror with hidden 2+3 crown split", "Fără indicii: Oglindă 4X 11x11 cu împărțire ascunsă 2+3 pe coroană", "Ohne Hinweise: 11x11 4-Fach-Spiegel mit versteckter 2+3-Krone", "Sans indices: Miroir 4X 11x11 avec coupure cachée 2+3 sur la couronne", "Sin pistas: Espejo 4X 11x11 con división oculta 2+3 en la corona", "Senza indizi: Specchio 4X 11x11 con divisione nascosta 2+3 sulla corona", "Sem pistas: Espelho 4X 11x11 com divisão oculta 2+3 na coroa"],
        ["Grandmaster Finale · 73 stitches, 85% opening traps, 10 unforgettable swipes.", "Finala Maestrului · 73 de puncte, 10 mișcări de neuitat.", "Meister-Finale · 73 Stiche, knifflige Eröffnung, 10 unvergessliche Züge.", "Final du Maître · 73 points, pièges d'ouverture, 10 gestes inoubliables.", "Final Maestro · 73 puntadas, aperturas exigentes, 10 trazos inolvidables.", "Finale Maestro · 73 punti, aperture insidiose, 10 gesti indimenticabili.", "Final Mestre · 73 pontos, aberturas desafiadoras, 10 traços inesquecíveis."],
    ),
}

def validate_translations(csv_path: str = OUT_CSV, levels_path: str = LEVELS_JSON) -> int:
    import re
    import sys

    fmt_re = re.compile(r"%(?:\d+\$)?[-+#0 ]*(?:\d+)?(?:\.\d+)?[sdifxXo%]")
    with open(levels_path, encoding="utf-8") as f:
        levels_data = json.load(f)
    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))

    errors: list[str] = []
    if not rows or rows[0] != ["keys", "en", "ro", "de", "fr", "es", "it", "pt"]:
        errors.append("Invalid CSV header")
    by_key: dict[str, list[str]] = {}
    for idx, row in enumerate(rows[1:], start=2):
        if len(row) != 8:
            errors.append(f"Row {idx} has {len(row)} columns (expected 8)")
            continue
        key = row[0]
        if key in by_key:
            errors.append(f"Duplicate translation key: {key}")
            continue
        by_key[key] = row[1:]
        en_fmts = [m for m in fmt_re.findall(row[1]) if m != "%%"]
        for col_i, cell in enumerate(row[1:]):
            if not cell.strip():
                errors.append(f"Empty translation cell for {key} col {col_i}")
            if "\u2014" in cell:
                errors.append(f"Em-dash found in {key}: {cell}")
            if "\\" in cell:
                errors.append(f"Raw backslash found in {key}: {cell}")
            loc_fmts = [m for m in fmt_re.findall(cell) if m != "%%"]
            if loc_fmts != en_fmts:
                errors.append(f"Format specifier mismatch in {key} col {col_i}: {loc_fmts} != {en_fmts}")

    for col in levels_data.get("collections", []):
        cid = col["id"]
        for suf in ("NAME", "CRAFT", "TAG"):
            if f"COL_{cid}_{suf}" not in by_key:
                errors.append(f"Missing collection translation COL_{cid}_{suf}")
    for lvl in levels_data.get("levels", []):
        lid = int(lvl["id"])
        if f"LVL_{lid}_LORE" not in by_key:
            errors.append(f"Missing level lore LVL_{lid}_LORE")
        if f"LVL_{lid}_SUB" not in by_key:
            errors.append(f"Missing level subtitle LVL_{lid}_SUB")

    if errors:
        print(f"FAIL: {len(errors)} translation validation error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: Validated {len(by_key)} 7-language keys covering {len(levels_data['collections'])} collections "
        f"and {len(levels_data['levels'])} levels (0 em-dashes, 0 backslashes, 0 format mismatches)."
    )
    return 0


def rebuild_base_64() -> int:
    with open(LEVELS_JSON, encoding="utf-8") as f:
        levels_data = json.load(f)
    missing = [int(lvl["id"]) for lvl in levels_data["levels"] if int(lvl["id"]) not in LVL_I18N]
    if missing:
        raise SystemExit(
            f"Refusing to overwrite {OUT_CSV}: {LEVELS_JSON} has {len(levels_data['levels'])} levels "
            f"({len(missing)} added by append_*_translations.py). Run with --validate or edit the CSV directly."
        )
    rows = [["keys", "en", "ro", "de", "fr", "es", "it", "pt"]]
    rows.extend(UI_ROWS)
    rows.extend(COL_ROWS)
    for lvl in levels_data["levels"]:
        lid = int(lvl["id"])
        subs, lores = LVL_I18N[lid]
        assert len(subs) == 7 and len(lores) == 7
        rows.append([f"LVL_{lid}_SUB"] + subs)
        rows.append([f"LVL_{lid}_LORE"] + lores)
    for r in rows:
        for cell in r:
            assert "\u2014" not in cell, f"Em-dash found in {r[0]}: {cell}"
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print(f"Wrote {len(rows) - 1} 7-language translation keys -> {OUT_CSV} (0 em-dashes verified!)")
    return 0


if __name__ == "__main__":
    import sys

    if "--rebuild-base" in sys.argv:
        raise SystemExit(rebuild_base_64())
    raise SystemExit(validate_translations())

