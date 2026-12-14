#!/usr/bin/env python3
"""Append complete 7-locale (en, ro, de, fr, es, it, pt) translations for Phase 2:
  - Contrast Beads & Chalk Dye Dots UI tips, hints, badges, errors, and Daily subtitles
  - Scotland & Portugal World Collections and their 4 regional chapters
  - All 44 new levels (1201..1220, 1301..1320, 529..532)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "assets" / "i18n" / "translations.csv"
LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"
LOCALES = ["en", "ro", "de", "fr", "es", "it", "pt"]
BANNED = ("marius", "voroneț", "voronet", "paiete", "berber", "huichol", "să cosi")

STATIC_KEYS: dict[str, list[str]] = {
    "UI_BADGE_CONTRAST": [
        "CONTRAST",
        "CONTRAST",
        "KONTRAST",
        "CONTRASTE",
        "CONTRASTE",
        "CONTRASTO",
        "CONTRASTE",
    ],
    "UI_BADGE_CHALK": [
        "CHALK DOTS",
        "CRETĂ",
        "KREIDE",
        "CRAIE",
        "TIZA",
        "GESSO",
        "GIZ",
    ],
    "UI_TIP_CONTRAST": [
        "Contrast beads: crossing threads on an obsidian diamond bead must be two different colors.",
        "Mărgele contrast: firele încrucișate pe un romb negru trebuie să aibă culori diferite.",
        "Kontrastperlen: Gekreuzte Fäden auf einer schwarzen Raute müssen zwei verschiedene Farben haben.",
        "Perles contraste : deux fils croisés sur un losange noir doivent être de couleurs différentes.",
        "Cuentas contraste: los hilos que se cruzan en un rombo negro deben ser de distinto color.",
        "Perline contrasto: i fili incrociati su un rombo nero devono avere due colori diversi.",
        "Contas contraste: os fios cruzados num losango preto devem ter duas cores diferentes.",
    ],
    "UI_TIP_CHALK": [
        "Chalk dots: stitch each chalk-marked cell with the matching thread color.",
        "Puncte de cretă: coase fiecare loc marcat cu cretă folosind firul de aceeași culoare.",
        "Kreidepunkte: Besticke jedes markierte Feld mit der passenden Garnfarbe.",
        "Points de craie : brode chaque case marquée avec la couleur de fil correspondante.",
        "Puntos de tiza: borda cada casilla marcada con el hilo del mismo color.",
        "Punti di gesso: ricama ogni casella segnata con il filo del colore corrispondente.",
        "Pontos de giz: borde cada espaço marcado com a cor de linha correspondente.",
    ],
    "UI_HINT_CONTRAST": [
        "Dark diamond beads require two different thread colors to cross.",
        "Romburile negre cer încrucișarea a două culori diferite.",
        "Dunkle Rautenperlen verlangen zwei verschiedene Fadenfarben.",
        "Les perles noires exigent le croisement de deux couleurs différentes.",
        "Las cuentas negras exigen cruzar dos colores distintos.",
        "Le perline nere richiedono l'incrocio di due colori diversi.",
        "As contas pretas exigem o cruzamento de duas cores diferentes.",
    ],
    "UI_HINT_CHALK": [
        "Match every colored chalk spot with the same thread color.",
        "Potrivește fiecare punct de cretă cu firul de aceeași culoare.",
        "Stimme jeden farbigen Kreidepunkt mit der gleichen Garnfarbe ab.",
        "Associe chaque point de craie coloré au fil de la même couleur.",
        "Haz coincidir cada punto de tiza con el hilo del mismo color.",
        "Abbina ogni punto di gesso colorato al filo dello stesso colore.",
        "Combine cada ponto de giz colorido com a mesma cor de linha.",
    ],
    "UI_HINT_CONTRAST_CHALK": [
        "Match chalk spots and cross different colors on dark contrast beads.",
        "Potrivește creta și încrucișează culori diferite pe romburile negre.",
        "Beachte Kreidepunkte und kreuze verschiedene Farben auf dunklen Perlen.",
        "Respecte la craie et croise deux couleurs sur les perles noires.",
        "Respeta la tiza y cruza distintos colores en las cuentas negras.",
        "Rispetta il gesso e incrocia colori diversi sulle perline nere.",
        "Respeite o giz e cruze cores diferentes nas contas pretas.",
    ],
    "UI_ERR_CONTRAST_SAME": [
        "Contrast beads need two different thread colors.",
        "Mărgelele contrast cer două culori diferite de fir.",
        "Kontrastperlen brauchen zwei verschiedene Garnfarben.",
        "Les perles contraste exigent deux couleurs différentes.",
        "Las cuentas contraste necesitan dos colores distintos.",
        "Le perline contrasto richiedono due colori diversi.",
        "As contas contraste exigem duas cores diferentes.",
    ],
    "UI_ERR_CHALK_COLOR": [
        "Match the chalk dot color on this stitch.",
        "Potrivește culoarea punctului de cretă pe acest ochi.",
        "Wähle die Farbe des Kreidepunkts für diesen Stich.",
        "Utilise la couleur du point de craie sur cette case.",
        "Usa el color del punto de tiza en esta puntada.",
        "Usa il colore del punto di gesso su questo punto.",
        "Use a cor do ponto de giz neste ponto.",
    ],
    "DAILY_SUB_CONTRAST": [
        "Contrast beads daily · %s",
        "Mărgele contrast zilnice · %s",
        "Tägliche Kontrastperlen · %s",
        "Perles contraste du jour · %s",
        "Cuentas contraste diarias · %s",
        "Perline contrasto del giorno · %s",
        "Contas contraste do dia · %s",
    ],
    "DAILY_SUB_CHALK": [
        "Chalk dye dots daily · %s",
        "Cretă zilnică · %s",
        "Tägliche Kreidepunkte · %s",
        "Points de craie du jour · %s",
        "Puntos de tiza diarios · %s",
        "Punti di gesso del giorno · %s",
        "Pontos de giz do dia · %s",
    ],
    "COL_scotland_NAME": [
        "Scotland", "Scoția", "Schottland", "Écosse", "Escocia", "Scozia", "Escócia",
    ],
    "COL_scotland_CRAFT": [
        "Highland Tartan",
        "Tartan Scoțian",
        "Highland-Tartan",
        "Tartan des Highlands",
        "Tartán Escocés",
        "Tartan Scozzese",
        "Tartan Escocês",
    ],
    "COL_scotland_TAG": [
        "Obsidian contrast beads, woven clan tartans & highland crossings",
        "Mărgele negre de contrast, tartane de clan și țesături scoțiene",
        "Schwarze Kontrastperlen, gewebte Clan-Tartans & Highland-Kreuzungen",
        "Perles contraste noires, tartans de clan et tissages des Highlands",
        "Cuentas negras de contraste, tartanes de clan y cruces escoceses",
        "Perline nere a contrasto, tartan dei clan e intrecci scozzesi",
        "Contas pretas de contraste, tartans de clã e tramas escocesas",
    ],
    "COL_portugal_NAME": [
        "Portugal", "Portugalia", "Portugal", "Portugal", "Portugal", "Portogallo", "Portugal",
    ],
    "COL_portugal_CRAFT": [
        "Azulejo & Viana",
        "Azulejo & Viana",
        "Azulejo & Viana",
        "Azulejo & Viana",
        "Azulejo y Viana",
        "Azulejo e Viana",
        "Azulejo e Viana",
    ],
    "COL_portugal_TAG": [
        "Chalk dye dots, Viana heart linen & cobalt Azulejo tiles",
        "Puncte de cretă, broderie Viana și motive Azulejo în cobalt",
        "Kreidepunkte, Viana-Leinenstickerei & kobaltblaue Azulejo-Kacheln",
        "Points de craie, broderie de Viana et carreaux Azulejo cobalt",
        "Puntos de tiza, bordado de Viana y azulejos cobalto",
        "Punti di gesso, ricamo di Viana e maioliche Azulejo cobalto",
        "Pontos de giz, bordado de Viana e azulejos cobalto",
    ],
    "CH_Highlands_Tartan_Weave": [
        "Highlands · Tartan Weave",
        "Highlands · Țesătură Tartan",
        "Highlands · Tartan-Gewebe",
        "Highlands · Tissage Tartan",
        "Highlands · Tejido Tartán",
        "Highlands · Trama Tartan",
        "Highlands · Trama Tartan",
    ],
    "CH_Isles_Clans_Loom": [
        "Isles · Clans & Loom",
        "Insule · Clanuri & Război",
        "Inseln · Clans & Webstuhl",
        "Îles · Clans & Métier",
        "Islas · Clanes y Telar",
        "Isole · Clan e Telaio",
        "Ilhas · Clãs e Tear",
    ],
    "CH_Viana_Chalk_Stencils": [
        "Viana · Chalk Stencils",
        "Viana · Tipare cu Cretă",
        "Viana · Kreideschablonen",
        "Viana · Pochoirs à la Craie",
        "Viana · Plantillas de Tiza",
        "Viana · Disegni a Gesso",
        "Viana · Riscos a Giz",
    ],
    "CH_Lisbon_Azulejo_Tile": [
        "Lisbon · Azulejo Tile",
        "Lisabona · Mozaic Azulejo",
        "Lissabon · Azulejo-Kacheln",
        "Lisbonne · Carreaux Azulejo",
        "Lisboa · Mosaico Azulejo",
        "Lisbona · Maiolica Azulejo",
        "Lisboa · Mosaico Azulejo",
    ],
}

LEVEL_LORE_I18N: dict[int, list[str]] = {
    1201: [
        "Introductory Highland tartan square where obsidian contrast beads require crimson and forest green to cross.",
        "Pătrat scoțian introductiv în care mărgelele negre cer încrucișarea roșului cu verdele de pădure.",
        "Einführendes Highland-Tartan, bei dem schwarze Kontrastperlen Karmesin und Waldgrün kreuzen.",
        "Tartan d'initiation où les perles noires imposent le croisement du cramoisi et du vert forêt.",
        "Tartán inicial donde las cuentas negras exigen cruzar carmesí con verde bosque.",
        "Tartan introduttivo in cui le perline nere richiedono l'incrocio tra cremisi e verde bosco.",
        "Tartan inicial onde as contas pretas exigem cruzar carmesim com verde floresta.",
    ],
    1202: [
        "Classic dark navy and pine tartan weave introducing crisp two-color contrast crossings.",
        "Țesătură clasică bleumarin și verde brad cu încrucișări clare în două culori contrastante.",
        "Klassisches Marineblau-Tannengrün-Gewebe mit klaren Zweifarben-Kontrastkreuzungen.",
        "Tissage classique marine et sapin introduisant des croisements bicolores contrastés.",
        "Tejido clásico azul marino y pino con cruces contrastados de dos colores.",
        "Classica trama blu navy e pino con nitidi incroci bicolori a contrasto.",
        "Trama clássica azul-marinho e pinho com cruzamentos contrastantes em duas cores.",
    ],
    1203: [
        "Highland valley tartan pairing deep crimson warps with charcoal wefts across obsidian clasps.",
        "Tartan din Glen Coe îmbinând urzeala roșie cu bătătura cărbune peste mărgele de obsidian.",
        "Tartan aus Glen Coe mit karmesinroter Kette und schwarzem Schuss über Obsidianperlen.",
        "Tartan de Glen Coe associant chaîne cramoisie et trame charbon sur perles d'obsidienne.",
        "Tartán de Glen Coe que une urdimbre carmesí y trama carbón sobre cuentas de obsidiana.",
        "Tartan di Glen Coe che abbina ordito cremisi e trama antracite su perline d'ossidiana.",
        "Tartan de Glen Coe unindo urdidura carmesim e trama carvão sobre contas de obsidiana.",
    ],
    1204: [
        "Isle of Skye woven check contrasting sea cobalt and warm heather gold at every crossing.",
        "Carouri țesute din Insula Skye ce pun în contrast albastrul marin și auriul cald.",
        "Gewebtes Karo von der Isle of Skye mit Kontrast aus Kobaltblau und Heidegold.",
        "Damier de l'île de Skye opposant bleu cobalt marin et or bruyère à chaque croisement.",
        "Cuadro tejido de la isla de Skye que contrasta cobalto marino y oro cálido.",
        "Quadrettato dell'isola di Skye che contrappone blu cobalto e oro caldo a ogni incrocio.",
        "Xadrez tecido da Ilha de Skye contrastando azul cobalto e ouro quente em cada cruzamento.",
    ],
    1205: [
        "Lakeside plaid tartan balancing pine green, burgundy wine, and crisp contrast crossings.",
        "Plaid de la Loch Lomond echilibrând verdele brad, vișiniul și încrucișările în contrast.",
        "Plaid vom Loch Lomond mit Tannengrün, Weinrot und klaren Kontrastkreuzungen.",
        "Plaid du Loch Lomond équilibrant vert pin, lie-de-vin et croisements contrastés.",
        "Tartán de Loch Lomond que equilibra verde pino, vino borgoña y cruces en contraste.",
        "Plaid di Loch Lomond che bilancia verde pino, bordeaux e nitidi incroci a contrasto.",
        "Xadrez de Loch Lomond equilibrando verde pinho, vinho e cruzamentos contrastantes.",
    ],
    1206: [
        "Mountain wool tartan intersecting ruby crimson, navy blue, and golden overchecks.",
        "Tartan montan de lână ce intersectează rubiniul, bleumarinul și accentele aurii.",
        "Bergwoll-Tartan, das Rubinrot, Marineblau und goldene Überkaros kreuzt.",
        "Tartan de montagne croisant rubis, marine et surquadrillages dorés.",
        "Tartán de montaña que cruza rubí, azul marino y cuadros dorados.",
        "Tartan di montagna che incrocia rubino, blu navy e quadri dorati.",
        "Tartan de montanha cruzando rubi, azul-marinho e xadrezes dourados.",
    ],
    1207: [
        "Outer Hebrides tweed lattice weaving teal, charcoal, and rust across obsidian contrast beads.",
        "Grilaj tweed din Hebride împletind turcoaz, negru și roșu peste mărgele contrast.",
        "Tweed-Gitter der Hebriden mit Türkis, Anthrazit und Rostrot auf Kontrastperlen.",
        "Treillis tweed des Hébrides tissant turquoise, charbon et rouille sur perles contraste.",
        "Celosía tweed de las Hébridas con turquesa, carbón y rojo sobre cuentas contraste.",
        "Traliccio tweed delle Ebridi con turchese, antracite e rosso su perline contrasto.",
        "Treliça tweed das Hébridas tecendo turquesa, carvão e vermelho sobre contas contraste.",
    ],
    1208: [
        "Peninsula heritage plaid forcing contrasting forest, navy, and gold crossing pairs.",
        "Tartan tradițional din Kintyre ce impune perechi contrastante de verde, indigo și auriu.",
        "Traditionelles Kintyre-Plaid mit erzwungenen Kontrasten in Waldgrün, Marine und Gold.",
        "Plaid patrimonial de Kintyre imposant des paires contrastées forêt, marine et or.",
        "Tartán tradicional de Kintyre que impone pares contrastados de bosque, marino y oro.",
        "Plaid storico del Kintyre che impone coppie contrastanti verde, blu e oro.",
        "Xadrez tradicional de Kintyre exigindo pares contrastantes de floresta, marinho e ouro.",
    ],
    1209: [
        "Festive ceremonial tartan weaving scarlet, pine, and gold variegated bands through contrast beads.",
        "Tartan ceremonial de sărbătoare îmbinând benzi degrade roșu, verde și auriu prin mărgele contrast.",
        "Festliches Zeremonial-Tartan mit Farbverlaufsbändern in Scharlach, Grün und Gold.",
        "Tartan cérémoniel tissant des bandes nuancées écarlate, pin et or sur perles contraste.",
        "Tartán ceremonial que teje bandas matizadas escarlata, pino y oro sobre cuentas contraste.",
        "Tartan cerimoniale con fasce sfumate scarlatto, pino e oro attraverso perline contrasto.",
        "Tartan cerimonial tecendo faixas mescladas escarlate, pinho e ouro nas contas contraste.",
    ],
    1210: [
        "Historic Stirling wool weave locking deep indigo and madder crimson at silver-rimmed beads.",
        "Țesătură istorică din Stirling ce blochează indigo și roșu aprins pe mărgele cu contur argintiu.",
        "Historisches Stirling-Gewebe, das Indigo und Karmesin an silbergesäumten Perlen verbindet.",
        "Tissage historique de Stirling unissant indigo et garance sur des perles cerclées d'argent.",
        "Tejido histórico de Stirling que cruza índigo y carmesí en cuentas con borde plateado.",
        "Storica trama di Stirling che blocca indaco e cremisi su perline bordate d'argento.",
        "Trama histórica de Stirling cruzando índigo e carmesim em contas de borda prateada.",
    ],
    1211: [
        "Northern island tartan contrasting peat charcoal, sea teal, and sunlit ochre floss.",
        "Tartan insular din Orkney opunând negru cărbune, turcoaz marin și fir ocru luminos.",
        "Nordisches Insel-Tartan mit Kontrasten aus Torfschwarz, Meertürkis und Sonnenocker.",
        "Tartan des Orcades opposant charbon de tourbe, turquoise marin et ocre lumineux.",
        "Tartán de las Orcadas que contrasta carbón, turquesa marino y ocre luminoso.",
        "Tartan delle Orcadi che contrappone antracite, turchese marino e ocra solare.",
        "Tartan das Órcades contrastando carvão, turquesa marinho e ocre ensolarado.",
    ],
    1212: [
        "Iconic Highland tartan centerpiece pairing crimson, forest green, cobalt, and obsidian beads.",
        "Piesă centrală de tartan scoțian îmbinând roșu, verde, cobalt și mărgele de obsidian.",
        "Ikonisches Highland-Mittelstück aus Karmesin, Waldgrün, Kobalt und Obsidianperlen.",
        "Pièce maîtresse des Highlands unissant cramoisi, vert forêt, cobalt et perles d'obsidienne.",
        "Pieza central escocesa que combina carmesí, verde bosque, cobalto y cuentas de obsidiana.",
        "Motivo centrale delle Highlands con cremisi, verde bosco, cobalto e perline d'ossidiana.",
        "Peça central das Highlands unindo carmesim, verde floresta, cobalto e contas de obsidiana.",
    ],
    1213: [
        "Highland capital woven tartan testing four-dye contrast crossings across long diagonals.",
        "Tartan din Inverness ce testează încrucișări contrastante în patru culori pe diagonale lungi.",
        "Tartan aus Inverness mit anspruchsvollen Vierfarben-Kontrasten auf langen Diagonalen.",
        "Tartan d'Inverness mettant à l'épreuve quatre teintes contrastées sur de longues diagonales.",
        "Tartán de Inverness que pone a prueba cruces de cuatro tonos en largas diagonales.",
        "Tartan di Inverness che mette alla prova incroci a quattro tinte su lunghe diagonali.",
        "Tartan de Inverness testando cruzamentos contrastantes de quatro cores em diagonais longas.",
    ],
    1214: [
        "Isle of Mull heather tartan interlocking mulberry wine, emerald, and gilded checks.",
        "Tartan din Insula Mull împletind vișiniu, smarald și carouri aurite.",
        "Heide-Tartan der Isle of Mull mit Weinrot, Smaragd und vergoldeten Karos.",
        "Tartan de l'île de Mull entrelaçant lie-de-vin, émeraude et carreaux dorés.",
        "Tartán de la isla de Mull que entrelaza vino, esmeralda y cuadros dorados.",
        "Tartan dell'isola di Mull che intreccia vinaccia, smeraldo e quadri dorati.",
        "Tartan da Ilha de Mull entrelaçando vinho, esmeralda e xadrezes dourados.",
    ],
    1215: [
        "Northeastern granite-and-crimson plaid with dense obsidian contrast bead matrices.",
        "Plaid din Aberdeen în tonuri de granit și roșu cu rețea densă de mărgele negre.",
        "Plaid aus Aberdeen in Granit und Karmesin mit dichter Obsidianperlen-Matrix.",
        "Plaid d'Aberdeen granit et cramoisi au réseau dense de perles contraste.",
        "Tartán de Aberdeen en granito y carmesí con densa matriz de cuentas contraste.",
        "Plaid di Aberdeen granito e cremisi con fitta matrice di perline contrasto.",
        "Xadrez de Aberdeen em granito e carmesim com densa matriz de contas contraste.",
    ],
    1216: [
        "Lochside fortress weave layering cobalt, scarlet, and pine across dual contrast rows.",
        "Țesătură de la Eilean Donan suprapunând cobalt, stacojiu și verde pe rânduri de contrast.",
        "Gewebe von Eilean Donan mit Kobalt, Scharlach und Kiefer über doppelte Kontrastreihen.",
        "Tissage d'Eilean Donan superposant cobalt, écarlate et pin sur doubles rangs contrastés.",
        "Tejido de Eilean Donan con capas de cobalto, escarlata y pino en filas de contraste.",
        "Trama di Eilean Donan con cobalto, scarlatto e pino su doppie file a contrasto.",
        "Trama de Eilean Donan sobrepondo cobalto, escarlate e pinho em filas contrastantes.",
    ],
    1217: [
        "Northern island grand lattice combining variegated yarn bands with zero-clue contrast logic.",
        "Mare grilaj din Shetland combinând fire degrade cu deducție pură de contrast fără indicii.",
        "Großes Shetland-Gitter mit Farbverlaufsgarn und reiner Kontrastlogik ohne Vorgaben.",
        "Grand treillis des Shetland mêlant fil nuancé et logique de contraste sans indice.",
        "Gran celosía de Shetland que combina hilo matizado y lógica de contraste sin pistas.",
        "Grande traliccio delle Shetland con fili sfumati e logica a contrasto senza indizi.",
        "Grande treliça de Shetland combinando fios mesclados e lógica de contraste sem pistas.",
    ],
    1218: [
        "Lofty Highland master tartan demanding strict opposite-color deduction across nine bars.",
        "Tartan maestru Ben Nevis cerând deducție strictă de culori opuse pe nouă benzi.",
        "Anspruchsvolles Ben-Nevis-Meistertartan mit strenger Gegenfarben-Logik über neun Bahnen.",
        "Tartan de maître du Ben Nevis exigeant une déduction stricte de couleurs opposées.",
        "Tartán maestro de Ben Nevis que exige deducción estricta de colores opuestos.",
        "Tartan maestro del Ben Nevis che richiede deduzione rigorosa di colori opposti.",
        "Tartan mestre de Ben Nevis exigindo dedução rigorosa de cores opostas.",
    ],
    1219: [
        "Capital ceremonial tartan weaving four clan dyes through obsidian contrast beads without clues.",
        "Tartan regal din Edinburgh împletind patru culori de clan prin mărgele negre fără indicii.",
        "Zeremonielles Edinburgh-Tartan mit vier Clanfarben durch Kontrastperlen ohne Vorgaben.",
        "Tartan royal d'Édimbourg tissant quatre teintes de clan sans aucun indice.",
        "Tartán real de Edimburgo que teje cuatro tonos de clan sin pistas previas.",
        "Tartan reale di Edimburgo che intreccia quattro tinte di clan senza indizi.",
        "Tartan real de Edimburgo tecendo quatro cores de clã sem pistas.",
    ],
    1220: [
        "Pinnacle Scottish heirloom tartan uniting scarlet, forest, indigo, and gold contrast weaves.",
        "Capodoperă scoțiană de patrimoniu unind stacojiu, verde, indigo și auriu în contrast.",
        "Krönung der schottischen Tartankunst in Scharlach, Grün, Indigo und Goldkontrast.",
        "Chef-d'œuvre écossais unissant écarlate, forêt, indigo et or en tissage contrasté.",
        "Obra maestra escocesa que une escarlata, bosque, índigo y oro en cruce de contraste.",
        "Capolavoro scozzese che unisce scarlatto, bosco, indaco e oro in trama a contrasto.",
        "Obra-prima escocesa unindo escarlate, floresta, índigo e ouro em trama contrastante.",
    ],
    1301: [
        "Introductory Viana do Castelo linen motif where tailor's chalk dots guide crimson and cobalt dyes.",
        "Motiv introductiv din Viana do Castelo unde punctele de cretă ghidează firele roșii și cobalt.",
        "Einführendes Viana-Motiv, bei dem Kreidepunkte Karmesin und Kobalt sicher lenken.",
        "Motif d'initiation de Viana do Castelo où la craie guide les fils cramoisi et cobalt.",
        "Motivo inicial de Viana do Castelo donde la tiza guía los hilos carmesí y cobalto.",
        "Motivo iniziale di Viana do Castelo dove il gesso guida i fili cremisi e cobalto.",
        "Motivo inicial de Viana do Castelo onde o giz guia os fios carmesim e cobalto.",
    ],
    1302: [
        "Northern Minho embroidery diamond solved by propagating color from four crisp chalk dots.",
        "Romb brodat din Minho rezolvat prin propagarea culorilor din patru puncte de cretă.",
        "Stickraute aus dem Minho, gelöst durch Farbweitergabe ab vier klaren Kreidepunkten.",
        "Losange brodé du Minho résolu en propageant la couleur depuis quatre points de craie.",
        "Rombo bordado del Miño resuelto propagando colores desde cuatro puntos de tiza.",
        "Rombo ricamato del Minho risolto propagando i colori da quattro nitidi punti di gesso.",
        "Losango bordado do Minho resolvido propagando as cores a partir de quatro pontos de giz.",
    ],
    1303: [
        "Classic Porto ceramic tile star anchored by cobalt blue and warm ochre chalk transfer marks.",
        "Stea clasică de azulejo din Porto ancorată prin semne de cretă cobalt și ocru cald.",
        "Klassischer Kachelstern aus Porto, verankert durch Kreidemarken in Kobalt und Ocker.",
        "Étoile d'azulejo de Porto ancrée par des repères de craie bleu cobalt et ocre chaud.",
        "Estrella clásica de azulejo de Oporto guiada por marcas de tiza cobalto y ocre.",
        "Classica stella di azulejo di Porto ancorata con segni di gesso cobalto e ocra.",
        "Estrela clássica de azulejo do Porto guiada por marcas de giz cobalto e ocre.",
    ],
    1304: [
        "Symmetric Braga linen medallion mirroring chalk-anchored indigo and crimson threads.",
        "Medalion simetric din Braga oglindind fire indigo și roșii ghidate de cretă.",
        "Symmetrisches Leinenmedaillon aus Braga mit gespiegelten Kreide-Ankerpunkten.",
        "Médaillon symétrique de Braga reflétant des fils indigo et cramoisi ancrés à la craie.",
        "Medallón simétrico de Braga que refleja hilos índigo y carmesí fijados con tiza.",
        "Medaglione simmetrico di Braga che specchia fili indaco e cremisi guidati dal gesso.",
        "Medalhão simétrico de Braga espelhando fios índigo e carmesim guiados por giz.",
    ],
    1305: [
        "Traditional Minho sweetheart handkerchief diamond with ruby, pine, and gold chalk clues.",
        "Romb inspirat din batistele tradiționale din Minho cu puncte de cretă rubin, verde și auriu.",
        "Traditionelle Minho-Tuchraute mit Kreidehinweisen in Rubin, Kieferngrün und Gold.",
        "Losange inspiré des mouchoirs du Minho aux repères de craie rubis, pin et or.",
        "Rombo tradicional de pañuelo del Miño con pistas de tiza en rubí, pino y oro.",
        "Rombo tradizionale dei fazzoletti del Minho con punti di gesso rubino, pino e oro.",
        "Losango de lenço de namorados do Minho com pontos de giz rubi, pinho e ouro.",
    ],
    1306: [
        "University-city glazed tile motif propagating turquoise, navy, and gold from chalk dots.",
        "Motiv ceramic din Coimbra propagând turcoaz, bleumarin și auriu din puncte de cretă.",
        "Glasurkachel-Motiv aus Coimbra mit Farbdeduktion in Türkis, Marine und Gold.",
        "Motif de faïence de Coimbra propageant turquoise, marine et or depuis la craie.",
        "Motivo cerámico de Coímbra que propaga turquesa, marino y oro desde puntos de tiza.",
        "Motivo ceramico di Coimbra che propaga turchese, blu e oro dai punti di gesso.",
        "Motivo cerâmico de Coimbra propagando turquesa, azul-marinho e ouro a partir do giz.",
    ],
    1307: [
        "Historic northern linen weave solved purely by matching scattered tailor's chalk spots.",
        "Țesătură istorică din Guimarães rezolvată exclusiv după punctele presărate de cretă.",
        "Historisches Leinengewebe aus Guimarães, rein über verstreute Kreidepunkte gelöst.",
        "Tissage historique de Guimarães résolu uniquement grâce aux points de craie épars.",
        "Tejido histórico de Guimarães resuelto solo emparejando los puntos de tiza.",
        "Storica trama di Guimarães risolta solo abbinando i punti di gesso sparsi.",
        "Trama histórica de Guimarães resolvida apenas combinando os pontos de giz.",
    ],
    1308: [
        "Coastal Aveiro mirrored rosette combining twin needles with cobalt and saffron chalk anchors.",
        "Rozetă oglindită din Aveiro îmbinând acele gemene cu puncte de cretă cobalt și șofran.",
        "Gespiegelte Rosette aus Aveiro mit Zwillingsnadeln sowie Kobalt- und Safrankreide.",
        "Rosace miroir d'Aveiro combinant double aiguille et repères de craie cobalt et safran.",
        "Roseta espejo de Aveiro que combina aguja doble con anclas de tiza cobalto y azafrán.",
        "Rosone specchiato di Aveiro con doppio ago e punti di gesso cobalto e zafferano.",
        "Roseta espelhada de Aveiro combinando agulha dupla com pontos de giz cobalto e açafrão.",
    ],
    1309: [
        "Alentejo wool-stitch tapestry blending emerald, terracotta, and gold variegated floss via chalk dots.",
        "Tapiserie Arraiolos îmbinând fire degrade smarald, teracotă și auriu ghidate de cretă.",
        "Wollstickerei aus Arraiolos mit Farbverlauf in Smaragd, Terrakotta und Gold nach Kreide.",
        "Tapisserie d'Arraiolos mêlant émeraude, terre cuite et or nuancés guidés à la craie.",
        "Tapiz de Arraiolos con hilo matizado esmeralda, terracota y oro guiado por tiza.",
        "Arazzo di Arraiolos in seta sfumata smeraldo, terracotta e oro guidato dal gesso.",
        "Tapete de Arraiolos unindo esmeralda, terracota e ouro mesclados guiados por giz.",
    ],
    1310: [
        "Vila do Conde lace-inspired geometric star guided by sparse indigo and crimson chalk spots.",
        "Stea geometrică inspirată din dantela Vila do Conde, ghidată de rare puncte de cretă.",
        "Geometrischer Spitzenstern mit sparsamen Kreidepunkten in Indigo und Karmesin.",
        "Étoile géométrique de dentelle guidée par de rares points de craie indigo et cramoisi.",
        "Estrella geométrica de encaje guiada por escasos puntos de tiza índigo y carmesí.",
        "Stella geometrica a merletto guidata da rari punti di gesso indaco e cremisi.",
        "Estrela geométrica de renda de bilros guiada por raros pontos de giz índigo e carmesim.",
    ],
    1311: [
        "Palace tile lattice pairing golden bead crossings with cobalt and ochre chalk anchors.",
        "Grilaj regal din Sintra îmbinând mărgele aurii cu ancore de cretă cobalt și ocru.",
        "Palastkachel-Gitter aus Sintra mit Goldperlen und Kreidepunkten in Kobalt und Ocker.",
        "Treillis du palais de Sintra unissant perles d'or et repères de craie cobalt et ocre.",
        "Celosía palaciega de Sintra que une cuentas doradas con puntos de tiza cobalto y ocre.",
        "Traliccio reale di Sintra che abbina perline d'oro e punti di gesso cobalto e ocra.",
        "Treliça palaciana de Sintra unindo contas douradas com pontos de giz cobalto e ocre.",
    ],
    1312: [
        "Iconic Lisbon glazed azulejo star propagating deep blue, turquoise, and gold without free strokes.",
        "Celebra stea azulejo din Lisabona propagând albastru, turcoaz și auriu fără fire date.",
        "Ikonischer Azulejo-Stern aus Lissabon in Tiefblau, Türkis und Gold ohne freie Stiche.",
        "Étoile azulejo emblématique de Lisbonne propageant bleu, turquoise et or sans fil offert.",
        "Icónica estrella azulejo de Lisboa que propaga azul, turquesa y oro sin pistas gratis.",
        "Iconica stella azulejo di Lisbona in blu, turchese e oro senza punti gratuiti.",
        "Icônica estrela azulejo de Lisboa propagando azul, turquesa e ouro sem pontos prontos.",
    ],
    1313: [
        "Tagus riverfront tilework uniting beaded intersections and crimson-blue chalk transfer dots.",
        "Mozaic de pe malul Tajului unind mărgele aurii și puncte de cretă roșu-albastru.",
        "Tejo-Kachelmosaik mit Perlenkreuzungen und Kreidepunkten in Karmesin und Blau.",
        "Mosaïque des rives du Tage unissant perles d'or et points de craie cramoisi et bleu.",
        "Mosaico del Tajo que une cuentas doradas con puntos de tiza carmesí y azul.",
        "Mosaico del Tago che unisce perline dorate e punti di gesso cremisi e blu.",
        "Mosaico do Tejo unindo contas douradas e pontos de giz carmesim e azul.",
    ],
    1314: [
        "Twin-needle mirrored Jerónimos cloister pattern anchored by gilded variegated chalk dots.",
        "Motiv oglindit din claustrele Belém ancorat prin puncte de cretă și fire degrade aurite.",
        "Gespiegeltes Kreuzgang-Motiv aus Belém mit zweifarbigen Fäden und Kreidepunkten.",
        "Motif miroir du cloître de Belém ancré par la craie et la soie nuancée dorée.",
        "Motivo espejo del claustro de Belém guiado por tiza y seda dorada matizada.",
        "Motivo a specchio del chiostro di Belém guidato da gesso e seta dorata sfumata.",
        "Motivo espelhado do claustro de Belém guiado por giz e seda dourada mesclada.",
    ],
    1315: [
        "Southern Algarve mosaic combining turquoise, ruby, and sunlit gold beads with chalk spots.",
        "Mozaic din Algarve combinând turcoaz, rubin și mărgele aurii cu puncte de cretă.",
        "Algarve-Mosaik aus Türkis, Rubin, Goldperlen und gezielten Kreidepunkten.",
        "Mosaïque d'Algarve associant turquoise, rubis, perles d'or et points de craie.",
        "Mosaico del Algarve que combina turquesa, rubí, cuentas doradas y puntos de tiza.",
        "Mosaico dell'Algarve che combina turchese, rubino, perline d'oro e punti di gesso.",
        "Mosaico do Algarve combinando turquesa, rubi, contas douradas e pontos de giz.",
    ],
    1316: [
        "Intricate Lisbon hillside rosette testing multi-band variegated deduction from chalk anchors.",
        "Rozetă fină din Alfama ce testează deducția firelor degrade pornind de la cretă.",
        "Feine Rosette aus Alfama für anspruchsvolle Farbverlaufs-Logik ab Kreidepunkten.",
        "Rosace d'Alfama mettant à l'épreuve les fils nuancés depuis des repères de craie.",
        "Roseta de Alfama que exige deducción matizada a partir de puntos de tiza.",
        "Intricato rosone di Alfama che sfida la deduzione sfumata dai punti di gesso.",
        "Roseta de Alfama testando dedução de fios mesclados a partir dos pontos de giz.",
    ],
    1317: [
        "Royal palace ceramic panel uniting dual-color beads, variegated silk, and chalk color anchors.",
        "Panou ceramic regal unind mărgele bicolore, mătase degrade și puncte de cretă.",
        "Königliches Kachelfeld mit Goldperlen, Farbverlaufsseide und Kreidepunkten.",
        "Panneau royal unissant perles bicolores, soie nuancée et repères de craie.",
        "Panel cerámico real que une cuentas bicolores, seda matizada y puntos de tiza.",
        "Pannello ceramico reale con perline bicolori, seta sfumata e punti di gesso.",
        "Painel cerâmico real unindo contas bicolores, seda mesclada e pontos de giz.",
    ],
    1318: [
        "Refined Madeira island masterwork propagating four luminous dyes from minimal chalk dots.",
        "Capodoperă rafinată din Madeira propagând patru culori luminoase din puține puncte de cretă.",
        "Feines Meisterwerk aus Madeira, das vier leuchtende Farben aus minimaler Kreide ableitet.",
        "Chef-d'œuvre de Madère propageant quatre teintes lumineuses depuis peu de craie.",
        "Obra refinada de Madeira que propaga cuatro tonos luminosos desde mínimos puntos de tiza.",
        "Raffinato capolavoro di Madera che propaga quattro tinte da minimi punti di gesso.",
        "Obra refinada da Madeira propagando quatro tons luminosos de poucos pontos de giz.",
    ],
    1319: [
        "Colorful Sintra hilltop mosaic combining gold beads, variegated bands, and tailor's chalk.",
        "Mozaic colorat din Palatul Pena îmbinând mărgele aurii, benzi degrade și cretă.",
        "Farbenfrohes Mosaik vom Palácio da Pena mit Goldperlen, Farbverlauf und Kreide.",
        "Mosaïque colorée du palais de Pena unissant perles d'or, bandes nuancées et craie.",
        "Colorido mosaico del Palacio da Pena con cuentas doradas, bandas matizadas y tiza.",
        "Colorato mosaico del Palazzo da Pena con perline d'oro, fasce sfumate e gesso.",
        "Colorido mosaico do Palácio da Pena com contas douradas, faixas mescladas e giz.",
    ],
    1320: [
        "Master Portuguese heirloom tile tapestry uniting cobalt, turquoise, crimson, and gold chalk logic.",
        "Capodoperă lusitană de azulejo unind cobalt, turcoaz, roșu și auriu prin logica cretei.",
        "Portugiesisches Meisterwerk in Kobalt, Türkis, Karmesin und Gold nach reiner Kreidelogik.",
        "Chef-d'œuvre lusitanien d'azulejo unissant cobalt, turquoise, cramoisi et or par la craie.",
        "Obra maestra portuguesa de azulejo que une cobalto, turquesa, carmesí y oro con tiza.",
        "Capolavoro lusitano di azulejo che unisce cobalto, turchese, cremisi e oro col gesso.",
        "Obra-prima lusitana de azulejo unindo cobalto, turquesa, carmesim e ouro na lógica do giz.",
    ],
    529: [
        "Zero-clue deduction uniting Scottish obsidian contrast beads with Portuguese tailor's chalk dots.",
        "Deducție fără indicii unind mărgelele contrast scoțiene cu punctele de cretă portugheze.",
        "Logik ohne Vorgaben: schottische Kontrastperlen treffen auf portugiesische Kreidepunkte.",
        "Déduction sans indice unissant perles contraste écossaises et points de craie portugais.",
        "Deducción sin pistas que une cuentas contraste escocesas y puntos de tiza portugueses.",
        "Deduzione senza indizi che unisce perline contrasto scozzesi e punti di gesso portoghesi.",
        "Dedução sem pistas unindo contas contraste escocesas e pontos de giz portugueses.",
    ],
    530: [
        "Interlaced master lattice mixing permissive Gold Beads, strict Contrast Beads, and chalk anchors.",
        "Grilaj maestru ce combină mărgele aurii permisive, mărgele negre stricte și cretă.",
        "Meistergitter aus Goldperlen, strengen Kontrastperlen und gezielten Kreidepunkten.",
        "Treillis de maître mêlant perles d'or, perles contraste strictes et repères de craie.",
        "Celosía maestra que mezcla cuentas doradas, cuentas contraste estrictas y tiza.",
        "Traliccio maestro che alterna perline d'oro, perline contrasto rigorose e gesso.",
        "Treliça mestre misturando contas douradas, contas contraste rigorosas e giz.",
    ],
    531: [
        "Grand synthesis combining Venetian cutwork bridges, Hungarian brass pins, and chalk dye dots.",
        "Sinteză grandioasă combinând ajur venețian, bolduri maghiare și puncte de cretă.",
        "Große Synthese aus venezianischen Lochbrücken, ungarischen Nadeln und Kreidepunkten.",
        "Grande synthèse mêlant ponts ajourés vénitiens, épingles hongroises et points de craie.",
        "Gran síntesis que une calados venecianos, alfileres húngaros y puntos de tiza.",
        "Grande sintesi che unisce trafori veneziani, spilli ungheresi e punti di gesso.",
        "Grande síntese combinando crivos venezianos, alfinetes húngaros e pontos de giz.",
    ],
    532: [
        "Pinnacle Folkstitch triumph uniting cutwork bridges, brass pins, contrast beads, and chalk dots.",
        "Triumful suprem Folkstitch unind ajur, bolduri, mărgele contrast și puncte de cretă.",
        "Höhepunkt von Folkstitch: Lochbrücken, Messingnadeln, Kontrastperlen und Kreide vereint.",
        "Sommet de Folkstitch réunissant ajouré, épingles, perles contraste et points de craie.",
        "Cumbre de Folkstitch que reúne calados, alfileres, cuentas contraste y puntos de tiza.",
        "Apice di Folkstitch che riunisce trafori, spilli, perline contrasto e punti di gesso.",
        "Auge do Folkstitch reunindo crivos, alfinetes, contas contraste e pontos de giz.",
    ],
}


def main() -> None:
    rows: list[list[str]] = []
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                rows.append(row)

    header = rows[0]
    assert header == ["keys"] + LOCALES, f"Unexpected header: {header}"
    key_to_idx = {r[0]: i for i, r in enumerate(rows)}

    additions: dict[str, list[str]] = dict(STATIC_KEYS)
    for lid, vals in LEVEL_LORE_I18N.items():
        additions[f"LVL_{lid}_LORE"] = vals
        if 1201 <= lid <= 1220:
            additions[f"LVL_{lid}_SUB"] = STATIC_KEYS["UI_HINT_CONTRAST"]
        elif 1301 <= lid <= 1320:
            additions[f"LVL_{lid}_SUB"] = STATIC_KEYS["UI_HINT_CHALK"]
        else:
            additions[f"LVL_{lid}_SUB"] = STATIC_KEYS["UI_HINT_CONTRAST_CHALK"]

    for k, vals in additions.items():
        assert len(vals) == len(LOCALES), f"Wrong locale count for {k}"
        for v in vals:
            assert "—" not in v, f"Em-dash in {k}: {v}"
            assert "\\" not in v, f"Backslash in {k}: {v}"
            low = v.lower()
            for term in BANNED:
                assert term not in low, f"Banned term {term} in {k}: {v}"
        new_row = [k] + vals
        if k in key_to_idx:
            rows[key_to_idx[k]] = new_row
        else:
            key_to_idx[k] = len(rows)
            rows.append(new_row)

    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    for lv in data["levels"]:
        lid = lv["id"]
        lk = f"LVL_{lid}_LORE"
        assert lk in key_to_idx and all(rows[key_to_idx[lk]][1:]), f"Missing/empty {lk}!"

    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    print(f"SUCCESS: Wrote {len(rows) - 1} translation keys covering all {len(data['levels'])} levels!")


if __name__ == "__main__":
    main()
