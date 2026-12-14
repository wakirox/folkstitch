#!/usr/bin/env python3
"""Append complete 7-locale (en, ro, de, fr, es, it, pt) translations for:
  - Openwork Bridges (Cutwork) & Brass Tack Pins UI tips, hints, badges, errors, and Daily subtitles
  - Italy & Hungary World Collections and their 4 regional chapters
  - All 44 new levels (1001..1020, 1101..1120, 525..528)
Idempotent: updates existing keys in place or appends new rows cleanly.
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
    "UI_BADGE_CUTWORK": [
        "CUTWORK",
        "AJUR",
        "LOCHSTICKEREI",
        "AJOURÉ",
        "CALADO",
        "TRAFORO",
        "CRIVO",
    ],
    "UI_BADGE_PINS": [
        "BRASS PINS",
        "BOLDURI",
        "STECKNADELN",
        "ÉPINGLES",
        "ALFILERES",
        "SPILLI",
        "ALFINETES",
    ],
    "UI_TIP_CUTWORK": [
        "Cutwork holes: swipe across a hole to pass thread underneath without spending a stitch.",
        "Găuri ajur: trage firul peste o gaură pentru a trece pe dedesubt fără a consuma un punct.",
        "Lochstickerei: Streiche über ein Loch, um den Faden ohne Stich darunter durchzuziehen.",
        "Trous ajourés : glisse sur un trou pour passer le fil dessous sans dépenser de point.",
        "Calados: desliza sobre un hueco para pasar el hilo por debajo sin gastar puntada.",
        "Trafori: scorri su un foro per far passare il filo sotto senza consumare un punto.",
        "Crivos: deslize sobre um furo para passar a linha por baixo sem gastar ponto.",
    ],
    "UI_TIP_PINS": [
        "Brass pins: threads must start or end on a pin and cannot pass straight through it.",
        "Bolduri de alamă: firele trebuie să înceapă sau să se termine pe bold, fără a trece prin el.",
        "Messingnadeln: Fäden müssen an einer Nadel beginnen oder enden und dürfen sie nicht durchqueren.",
        "Épingles en laiton : un fil doit commencer ou finir sur une épingle, jamais la traverser.",
        "Alfileres de latón: los hilos deben empezar o terminar en un alfiler sin atravesarlo.",
        "Spilli d'ottone: i fili devono iniziare o finire sullo spillo senza attraversarlo.",
        "Alfinetes de latão: os fios devem começar ou terminar no alfinete sem atravessá-lo.",
    ],
    "UI_HINT_CUTWORK": [
        "Swipe across cutwork holes to carry thread underneath.",
        "Trage firul peste găurile ajur pentru a trece pe dedesubt.",
        "Ziehe Fäden unter Lochstickerei-Ösen hindurch.",
        "Passe le fil sous les trous ajourés en glissant dessus.",
        "Pasa el hilo por debajo de los huecos calados.",
        "Fai passare il filo sotto i fori di traforo.",
        "Passe a linha por baixo dos furos de crivo.",
    ],
    "UI_HINT_PINS": [
        "Threads must start or end on brass pins, never pass through.",
        "Firele încep sau se opresc pe bolduri, fără a trece prin ele.",
        "Fäden beginnen oder enden an Nadeln und laufen nie hindurch.",
        "Les fils commencent ou finissent sur les épingles sans les traverser.",
        "Los hilos empiezan o terminan en alfileres sin atravesarlos.",
        "I fili iniziano o finiscono sugli spilli senza attraversarli.",
        "Os fios começam ou terminam nos alfinetes sem atravessá-los.",
    ],
    "UI_HINT_CUTWORK_PINS": [
        "Bridge under cutwork holes and stop cleanly on brass pins.",
        "Treci pe sub găurile ajur și oprește firele pe bolduri.",
        "Überbrücke Lochösen und halte Fäden an Messingnadeln an.",
        "Passe sous les trous ajourés et arrête les fils sur les épingles.",
        "Cruza bajo los calados y detén cada hilo en los alfileres.",
        "Passa sotto i trafori e ferma i fili sugli spilli d'ottone.",
        "Passe sob os crivos e pare os fios nos alfinetes de latão.",
    ],
    "UI_ERR_PIN_BLOCK": [
        "Threads cannot pass through a brass pin (start or end on it).",
        "Firul nu poate trece prin bold (începe sau termină pe el).",
        "Fäden dürfen keine Nadel durchqueren (dort starten oder enden).",
        "Un fil ne peut pas traverser une épingle (début ou fin ici).",
        "El hilo no puede atravesar un alfiler (empieza o termina ahí).",
        "Il filo non può attraversare lo spillo (inizia o finisce lì).",
        "A linha não pode atravessar o alfinete (comece ou termine nele).",
    ],
    "DAILY_SUB_CUTWORK": [
        "Cutwork bridges daily · %s",
        "Ajur zilnic · %s",
        "Tägliche Lochstickerei · %s",
        "Ajouré du jour · %s",
        "Calado diario · %s",
        "Traforo del giorno · %s",
        "Crivo do dia · %s",
    ],
    "DAILY_SUB_PINS": [
        "Brass pins daily · %s",
        "Bolduri zilnice · %s",
        "Tägliche Stecknadeln · %s",
        "Épingles du jour · %s",
        "Alfileres diarios · %s",
        "Spilli del giorno · %s",
        "Alfinetes do dia · %s",
    ],
    "COL_italy_NAME": [
        "Italy", "Italia", "Italien", "Italie", "Italia", "Italia", "Itália",
    ],
    "COL_italy_CRAFT": [
        "Reticella & Punto Antico",
        "Reticella & Punto Antico",
        "Reticella & Punto Antico",
        "Reticella & Punto Antico",
        "Reticella y Punto Antico",
        "Reticella e Punto Antico",
        "Reticella e Punto Antico",
    ],
    "COL_italy_TAG": [
        "Venetian cutwork eyelets, drawn-thread bridges & lace stars",
        "Găuri ajur venețiene, punți pe sub pânză și stele de dantelă",
        "Venezianische Lochstickerei, Fadenbrücken & Spitzensterne",
        "Œillets ajourés vénitiens, ponts sous toile et étoiles de dentelle",
        "Calados venecianos, puentes bajo tela y estrellas de encaje",
        "Trafori veneziani, ponti sotto tela e stelle di merletto",
        "Crivos venezianos, pontes sob o linho e estrelas de renda",
    ],
    "COL_hungary_NAME": [
        "Hungary", "Ungaria", "Ungarn", "Hongrie", "Hungría", "Ungheria", "Hungria",
    ],
    "COL_hungary_CRAFT": [
        "Matyó & Kalocsa",
        "Matyó & Kalocsa",
        "Matyó & Kalocsa",
        "Matyó & Kalocsa",
        "Matyó y Kalocsa",
        "Matyó e Kalocsa",
        "Matyó e Kalocsa",
    ],
    "COL_hungary_TAG": [
        "Kalocsa pinned borders, Matyó rosettes & festive silk",
        "Chenare Kalocsa cu bolduri, rozete Matyó și mătase de sărbătoare",
        "Gesteckte Kalocsa-Borten, Matyó-Rosetten & festliche Seide",
        "Bordures épinglées de Kalocsa, rosaces Matyó et soie festive",
        "Bordes de Kalocsa con alfileres, rosetas Matyó y seda festiva",
        "Bordi Kalocsa con spilli, rosoni Matyó e seta festiva",
        "Bordas Kalocsa com alfinetes, rosetas Matyó e seda festiva",
    ],
    "CH_Venice_Reticella_Lace": [
        "Venice · Reticella Lace",
        "Veneția · Dantelă Reticella",
        "Venedig · Reticella-Spitze",
        "Venise · Dentelle Reticella",
        "Venecia · Encaje Reticella",
        "Venezia · Merletto Reticella",
        "Veneza · Renda Reticella",
    ],
    "CH_Sicily_Sfilato_Ajur": [
        "Sicily · Sfilato & Ajur",
        "Sicilia · Sfilato & Ajur",
        "Sizilien · Sfilato & Ajour",
        "Sicile · Sfilato & Ajouré",
        "Sicilia · Sfilato y Calado",
        "Sicilia · Sfilato e Traforo",
        "Sicília · Sfilato e Crivo",
    ],
    "CH_Kalocsa_Pinned_Borders": [
        "Kalocsa · Pinned Borders",
        "Kalocsa · Chenare cu Bolduri",
        "Kalocsa · Stecknadel-Borten",
        "Kalocsa · Bordures Épinglées",
        "Kalocsa · Bordes con Alfileres",
        "Kalocsa · Bordi con Spilli",
        "Kalocsa · Bordas com Alfinetes",
    ],
    "CH_Mezokovesd_Matyo_Silk": [
        "Mezőkövesd · Matyó Silk",
        "Mezőkövesd · Mătase Matyó",
        "Mezőkövesd · Matyó-Seide",
        "Mezőkövesd · Soie Matyó",
        "Mezőkövesd · Seda Matyó",
        "Mezőkövesd · Seta Matyó",
        "Mezőkövesd · Seda Matyó",
    ],
}

# Authentic localized lore templates for the 44 new motifs (Italy 1001..1020, Hungary 1101..1120, Master 525..528)
LEVEL_LORE_I18N: dict[int, list[str]] = {
    1001: [
        "Introductory Venetian Reticella linen eyelet where crimson silk bridges a central cutwork opening.",
        "Motiv introductiv venețian Reticella în care mătasea roșie trece pe sub un ochi ajur central.",
        "Einführendes venezianisches Reticella-Motiv, bei dem karmesinrote Seide eine zentrale Öse überbrückt.",
        "Motif vénitien Reticella d'initiation où la soie cramoisie franchit un œillet ajouré central.",
        "Motivo veneciano Reticella inicial donde la seda carmesí cruza bajo un ojal calado central.",
        "Motivo veneziano Reticella iniziale in cui la seta cremisi passa sotto un foro centrale.",
        "Motivo veneziano Reticella inicial onde a seda carmesim passa sob um furo de crivo central.",
    ],
    1002: [
        "Renaissance Tuscan drawn-thread diamond pairing ochre silk with twin openwork linen holes.",
        "Romb toscan renascentist din fire trase, îmbinând mătasea ocru cu două găuri ajur.",
        "Toskanische Renaissance-Raute aus Durchbrucharbeit mit Ockerseide und doppelten Lochösen.",
        "Losange toscan de la Renaissance associant soie ocre et deux ouvertures ajourées.",
        "Rombo toscano renacentista que une seda ocre con dos huecos calados en lino.",
        "Rombo toscano rinascimentale che abbina seta ocra e due fori di traforo su lino.",
        "Losango toscano renascentista unindo seda ocre com dois furos de crivo em linho.",
    ],
    1003: [
        "Burano lagoon lace medallion carrying cobalt diagonals cleanly beneath two stitched eyelets.",
        "Medalion de dantelă din Burano cu diagonale cobalt trecând curat pe sub două găuri festonate.",
        "Spitzenmedaillon aus Burano mit Kobaltdiagonalen unter zwei gesäumten Ösen.",
        "Médaillon de dentelle de Burano guidant le fil cobalt sous deux œillets brodés.",
        "Medallón de encaje de Burano con diagonales cobalto pasando bajo dos ojales bordados.",
        "Medaglione di merletto di Burano con diagonali cobalto che passano sotto due occhielli.",
        "Medalhão de renda de Burano levando diagonais cobalto sob dois ilhoses bordados.",
    ],
    1004: [
        "Umbrian Assisi-inspired openwork window framing warm crimson and olive linen bridges.",
        "Fereastră ajur inspirată din Assisi, cu punți simetrice în roșu cald și verde măsliniu.",
        "Umbrisches Lochfenster nach Assisi-Art mit symmetrischen Karmesin- und Olivbrücken.",
        "Fenêtre ajourée d'inspiration d'Assise aux ponts symétriques cramoisis et olive.",
        "Ventana calada de inspiración de Asís con puentes simétricos en carmesí y oliva.",
        "Finestra traforata ispirata ad Assisi con ponti simmetrici cremisi e oliva.",
        "Janela de crivo inspirada em Assis com pontes simétricas em carmesim e oliva.",
    ],
    1005: [
        "Gilded Venetian needle-lace border woven across four balanced drawn-thread openings.",
        "Chenar venețian auriu din dantelă la ac, țesut peste patru deschideri ajur echilibrate.",
        "Vergoldete venezianische Nadelspitzenborte über vier ausgewogene Lochöffnungen.",
        "Bordure vénitienne dorée en dentelle à l'aiguille tissée sur quatre jours équilibrés.",
        "Borde veneciano dorado de encaje a la aguja tejido sobre cuatro calados simétricos.",
        "Bordo veneziano dorato in merletto ad ago tessuto su quattro trafori bilanciati.",
        "Borda veneziana dourada de renda à agulha tecida sobre quatro aberturas de crivo.",
    ],
    1006: [
        "Tuscan palio star stitched in mulberry wine and terracotta across stepped cutwork gaps.",
        "Stea toscană cusută în vișiniu și teracotă peste trepte de găuri ajur.",
        "Toskanischer Stern in Weinrot und Terrakotta über gestufte Durchbruchlücken.",
        "Étoile toscane brodée de lie-de-vin et terre cuite à travers des jours en gradins.",
        "Estrella toscana bordada en vino y terracota cruzando calados escalonados.",
        "Stella toscana ricamata in vinaccia e terracotta attraverso trafori a gradini.",
        "Estrela toscana bordada em vinho e terracota cruzando crivos em degraus.",
    ],
    1007: [
        "Florentine linen trellis balancing deep indigo silk strands over openwork eyelets.",
        "Grilaj florentin pe pânză de in ce echilibrează fire indigo peste găuri ajur.",
        "Florentiner Leinengitter mit tiefblauer Indigoseide über feinen Durchbruchösen.",
        "Treillis florentin en lin équilibrant des fils indigo sur des œillets ajourés.",
        "Celosía florentina de lino que equilibra hilos índigo sobre ojales calados.",
        "Traliccio fiorentino su lino che bilancia fili indaco su occhielli traforati.",
        "Treliça florentina em linho equilibrando fios índigo sobre ilhoses de crivo.",
    ],
    1008: [
        "Symmetric Emilian lace rosette mirroring twin silk bridges across drawn-thread windows.",
        "Rozetă simetrică din Emilia cu punți gemene de mătase oglindite peste ferestre ajur.",
        "Symmetrische Spitzenrosette aus der Emilia mit gespiegelten Seidenbrücken.",
        "Rosace de dentelle d'Émilie reflétant deux ponts de soie sur des jours symétriques.",
        "Roseta simétrica de Emilia con puentes gemelos de seda reflejados sobre calados.",
        "Rosone simmetrico emiliano con ponti di seta specchiati su finestre traforate.",
        "Roseta simétrica da Emília espelhando pontes gêmeas de seda sobre crivos.",
    ],
    1009: [
        "Adriatic fishing-town lace motif uniting pine green, cobalt, and saffron cutwork bridges.",
        "Motiv de dantelă adriatică din Chioggia unind verde brad, cobalt și șofran peste ajur.",
        "Adriatisches Spitzenmotiv aus Chioggia mit Kieferngrün, Kobalt und Safran über Ösen.",
        "Motif de dentelle de Chioggia mêlant vert pin, cobalt et safran sur des ponts ajourés.",
        "Motivo de encaje de Chioggia que une verde pino, cobalto y azafrán sobre calados.",
        "Motivo di merletto di Chioggia che unisce verde pino, cobalto e zafferano su trafori.",
        "Motivo de renda de Chioggia unindo verde pinho, cobalto e açafrão sobre crivos.",
    ],
    1010: [
        "Stepped Veronese courtyard arch bridged by long variegated crimson and gold silk strokes.",
        "Arc veronez în trepte traversat de fire lungi degrade în roșu și auriu.",
        "Gestufter Veroneser Bogen, überspannt von langen zweifarbigen Karmesin-Gold-Fäden.",
        "Arche véronaise en gradins franchie par de longs fils nuancés cramoisi et or.",
        "Arco veronés escalonado unido por largas puntadas matizadas en carmesí y oro.",
        "Arco veronese a gradini attraversato da lunghi fili sfumati cremisi e oro.",
        "Arco veronês em degraus cruzado por longos fios mesclados carmesim e ouro.",
    ],
    1011: [
        "Classic Sicilian drawn-thread lattice weaving crimson and cobalt across golden beads and eyelets.",
        "Grilaj sicilian clasic Sfilato îmbinând roșu și cobalt peste mărgele aurii și găuri ajur.",
        "Klassisches sizilianisches Sfilato-Gitter mit Karmesin, Kobalt, Goldperlen und Ösen.",
        "Treillis sicilien Sfilato tissant cramoisi et cobalt sur perles d'or et œillets.",
        "Celosía siciliana Sfilato que teje carmesí y cobalto sobre cuentas doradas y calados.",
        "Traliccio siciliano Sfilato che intreccia cremisi e cobalto tra perline d'oro e fori.",
        "Treliça siciliana Sfilato tecendo carmesim e cobalto sobre contas douradas e crivos.",
    ],
    1012: [
        "Heirloom Palermo cutwork flower combining open linen bridges with vibrant Mediterranean silk.",
        "Floare de patrimoniu din Palermo îmbinând punți de in ajur cu mătase mediteraneană.",
        "Traditionelle Durchbruchblüte aus Palermo mit offenen Leinenbrücken und lebhafter Seide.",
        "Fleur ajourée de Palerme mariant ponts de lin ouverts et soie méditerranéenne.",
        "Flor calada tradicional de Palermo que une puentes de lino con seda mediterránea.",
        "Fiore traforato di Palermo che unisce ponti di lino aperto e vivace seta mediterranea.",
        "Flor de crivo tradicional de Palermo unindo pontes de linho e seda mediterrânea.",
    ],
    1013: [
        "Amalfi coast geometric cross-lace pairing deep sea blue and lemon gold across cutwork gaps.",
        "Cruce geometrică de pe coasta Amalfi în albastru marin și galben auriu peste goluri ajur.",
        "Geometrische Spitze der Amalfiküste in Meerblau und Zitronengold über Durchbruchösen.",
        "Croix géométrique d'Amalfi associant bleu marin et or citron sur des jours de toile.",
        "Cruz geométrica de Amalfi en azul marino y oro limón cruzando huecos calados.",
        "Croce geometrica di Amalfi in blu marino e oro limone attraverso fori di traforo.",
        "Cruz geométrica de Amalfi unindo azul marinho e ouro limão sobre furos de crivo.",
    ],
    1014: [
        "Intricate Orvieto cutwork collar using twin-needle mirror symmetry over drawn-thread windows.",
        "Guler elaborat din Orvieto cu oglindire dublă peste ferestre de pânză ajur.",
        "Kunstvoller Durchbruchkragen aus Orvieto mit Zwillingsnadel-Spiegelung über Lochfenstern.",
        "Col ajouré d'Orvieto utilisant la symétrie miroir au-dessus de fenêtres tirées.",
        "Cuello calado de Orvieto con simetría de espejo sobre ventanas de hilo tirado.",
        "Colletto traforato di Orvieto con simmetria a specchio su finestre a fili tirati.",
        "Gola de crivo de Orvieto usando simetria de espelho sobre janelas de fio puxado.",
    ],
    1015: [
        "Sunlit Syracuse openwork star studded with golden beads along bridged crimson diagonals.",
        "Stea solară din Siracuza cu mărgele aurii de-a lungul diagonalelor roșii cu punți ajur.",
        "Sonniger Durchbruchstern aus Syrakus mit Goldperlen auf überbrückten Karmesindiagonalen.",
        "Étoile ajourée de Syracuse sertie de perles d'or le long de diagonales cramoisies.",
        "Estrella calada de Siracusa con cuentas doradas en diagonales carmesí con puente.",
        "Stella traforata di Siracusa con perline dorate lungo diagonali cremisi a ponte.",
        "Estrela de crivo de Siracusa com contas douradas ao longo de diagonais carmesim.",
    ],
    1016: [
        "Sicilian ceremonial crown testing long silk bridge deduction across variegated borders.",
        "Coroană ceremonială siciliană ce testează deducția punților lungi pe chenare în degrade.",
        "Sizilianische Festkrone mit anspruchsvollen langen Seidenbrücken und Farbverlauf.",
        "Couronne sicilienne de fête mettant à l'épreuve les longs ponts de soie nuancée.",
        "Corona ceremonial siciliana que exige deducción de puentes largos en bordes matizados.",
        "Corona cerimoniale siciliana che sfida la deduzione di lunghi ponti in seta sfumata.",
        "Coroa cerimonial siciliana testando pontes longas de seda mesclada.",
    ],
    1017: [
        "Baroque Ragusa drawn-thread tapestry crossing turquoise and crimson over cutwork holes.",
        "Tapiserie barocă din Ragusa ce încrucișează turcoaz și roșu peste găuri ajur.",
        "Barocker Wandteppich aus Ragusa mit Türkis und Karmesin über Lochstickerei.",
        "Tapisserie baroque de Raguse croisant turquoise et cramoisi sur des œillets ajourés.",
        "Tapiz barroco de Ragusa que cruza turquesa y carmesí sobre calados.",
        "Arazzo barocco di Ragusa che incrocia turchese e cremisi su fori di traforo.",
        "Tapeçaria barroca de Ragusa cruzando turquesa e carmesim sobre furos de crivo.",
    ],
    1018: [
        "Dense Taormina openwork medallion blending emerald, ruby, and saffron variegated silk.",
        "Medalion dens din Taormina îmbinând smarald, rubin și șofran în mătase degrade.",
        "Dichtes Durchbruchmedaillon aus Taormina mit Smaragd, Rubin und Safran-Farbverlauf.",
        "Médaillon dense de Taormine mêlant soie nuancée émeraude, rubis et safran.",
        "Denso medallón calado de Taormina con seda matizada esmeralda, rubí y azafrán.",
        "Fitto medaglione traforato di Taormina in seta sfumata smeraldo, rubino e zafferano.",
        "Denso medalhão de crivo de Taormina unindo esmeralda, rubi e açafrão mesclados.",
    ],
    1019: [
        "Grand Sicilian baroque lace lattice combining dual-color beads, zero clues, and cutwork bridges.",
        "Mare grilaj baroc sicilian combinând mărgele bicolore, zero indicii și punți ajur.",
        "Großes sizilianisches Barockgitter mit Goldperlen, ohne Vorgaben und mit Lochbrücken.",
        "Grand treillis baroque sicilien mêlant perles d'or, zéro indice et ponts ajourés.",
        "Gran celosía barroca siciliana con cuentas doradas, sin pistas y puentes calados.",
        "Grande traliccio barocco siciliano con perline d'oro, zero indizi e ponti traforati.",
        "Grande treliça barroca siciliana com contas douradas, sem pistas e pontes de crivo.",
    ],
    1020: [
        "Master Venetian heirloom cutwork sampler uniting intricate linen bridges and gilded silk.",
        "Capodoperă venețiană de ajur ce reunește punți complexe pe in și mătase aurită.",
        "Venezianisches Meisterwerk der Lochstickerei mit komplexen Brücken und Goldseide.",
        "Chef-d'œuvre vénitien de Reticella unissant ponts de lin complexes et soie dorée.",
        "Obra maestra veneciana de calado que une puentes complejos de lino y seda dorada.",
        "Capolavoro veneziano di Reticella che unisce intricati ponti di lino e seta dorata.",
        "Obra-prima veneziana de crivo unindo pontes complexas de linho e seda dourada.",
    ],
    1101: [
        "Introductory Kalocsa border where antique brass pins mark crisp endpoints for paprika crimson silk.",
        "Chenar introductiv din Kalocsa unde boldurile de alamă fixează capetele firelor roșii.",
        "Einführende Kalocsa-Borte, bei der Messingnadeln klare Endpunkte für Paprikarot setzen.",
        "Bordure d'initiation de Kalocsa où les épingles marquent la fin des fils rouge paprika.",
        "Borde inicial de Kalocsa donde los alfileres marcan extremos precisos para la seda roja.",
        "Bordo introduttivo di Kalocsa dove gli spilli d'ottone fissano le estremità dei fili rossi.",
        "Borda inicial de Kalocsa onde alfinetes de latão marcam pontas precisas na seda vermelha.",
    ],
    1102: [
        "Northeastern Bereg counted cross-stitch diamond segmented cleanly by twin brass tack pins.",
        "Romb din Bereg împărțit curat prin două bolduri de alamă pe diagonalele cusute.",
        "Kreuzstichraute aus Bereg, sauber geteilt durch zwei Messingnadeln.",
        "Losange de Bereg au point compté segmenté nettement par deux épingles en laiton.",
        "Rombo contado de Bereg dividido con precisión por dos alfileres de latón.",
        "Rombo a punto contato di Bereg diviso con precisione da due spilli d'ottone.",
        "Losango de ponto contado de Bereg dividido por dois alfinetes de latão.",
    ],
    1103: [
        "Western Hungarian folk star dividing crimson and indigo diagonals at balanced brass pins.",
        "Stea populară din Rábaköz împărțind diagonalele roșii și indigo la bolduri echilibrate.",
        "Westungarischer Volksstern, der Karmesin und Indigo an Messingnadeln teilt.",
        "Étoile folklorique de Rábaköz divisant cramoisi et indigo sur des épingles équilibrées.",
        "Estrella tradicional de Rábaköz que divide diagonales carmesí e índigo con alfileres.",
        "Stella popolare di Rábaköz che divide diagonali cremisi e indaco su spilli bilanciati.",
        "Estrela folclórica de Rábaköz dividindo diagonais carmesim e índigo nos alfinetes.",
    ],
    1104: [
        "Transylvanian-Hungarian Kalotaszeg mirror motif with symmetric brass pin split points.",
        "Motiv oglindit din Kalotaszeg cu puncte de oprire simetrice marcate cu bolduri.",
        "Spiegelmotiv aus Kalotaszeg mit symmetrischen Teilungspunkten aus Messingnadeln.",
        "Motif miroir de Kalotaszeg aux points d'arrêt symétriques marqués d'épingles.",
        "Motivo espejo de Kalotaszeg con cortes simétricos marcados por alfileres.",
        "Motivo a specchio di Kalotaszeg con punti di divisione simmetrici su spilli.",
        "Motivo espelhado de Kalotaszeg com divisões simétricas em alfinetes de latão.",
    ],
    1105: [
        "Danube Sárköz festive apron border anchored by four brass pins in wine, gold, and charcoal.",
        "Chenar de sărbătoare din Sárköz ancorat cu patru bolduri în vișiniu, auriu și negru.",
        "Festliche Schürzenborte aus Sárköz mit vier Messingnadeln in Weinrot, Gold und Schwarz.",
        "Bordure de tablier de Sárköz ancrée par quatre épingles en lie-de-vin, or et charbon.",
        "Borde festivo de Sárköz sujeto por cuatro alfileres en vino, oro y carbón.",
        "Bordo festivo del Sárköz fissato da quattro spilli in vinaccia, oro e antracite.",
        "Borda festiva de Sárköz ancorada por quatro alfinetes em vinho, ouro e carvão.",
    ],
    1106: [
        "Northern highland Palóc linen diamond pairing forest green and scarlet split segments.",
        "Romb Palóc pe pânză de in ce combină segmente împărțite în verde pădure și stacojiu.",
        "Palóc-Leinenraute mit geteilten Segmenten in Waldgrün und Scharlachrot.",
        "Losange de lin Palóc associant des segments partagés vert forêt et écarlate.",
        "Rombo de lino Palóc que une tramos divididos en verde bosque y escarlata.",
        "Rombo di lino Palóc con segmenti divisi in verde bosco e scarlatto.",
        "Losango de linho Palóc unindo segmentos divididos em verde floresta e escarlate.",
    ],
    1107: [
        "Transdanubian floral cross-stitch frame forcing exact thread stops at pinned intersections.",
        "Ramă florală din Somogy ce impune opriri exacte ale firelor la intersecțiile cu bolduri.",
        "Blumenrahmen aus Somogy mit exakten Fadenstopps an gesteckten Kreuzungen.",
        "Cadre floral de Somogy imposant des arrêts exacts aux intersections épinglées.",
        "Marco floral de Somogy que exige detener los hilos en las intersecciones con alfiler.",
        "Cornice floreale di Somogy che impone arresti esatti agli incroci con spilli.",
        "Moldura floral de Somogy exigindo paradas exatas nos cruzamentos com alfinetes.",
    ],
    1108: [
        "Great Plain shepherd star mirrored across twin needles with crisp brass tack pins.",
        "Stea ciobănească din Kiskunság cusută în oglindă dublă cu bolduri de alamă.",
        "Hirtenstern der Tiefebene mit Zwillingsnadel-Spiegelung und präzisen Messingnadeln.",
        "Étoile de berger du Kiskunság brodée en miroir avec des épingles en laiton.",
        "Estrella pastoril de Kiskunság reflejada con aguja doble y alfileres de latón.",
        "Stella pastorale del Kiskunság a doppio specchio con precisi spilli d'ottone.",
        "Estrela pastoril de Kiskunság espelhada com agulha dupla e alfinetes de latão.",
    ],
    1109: [
        "Iconic Mezőkövesd Matyó rose blending paprika red, charcoal, and variegated gold silk.",
        "Celebra roză Matyó din Mezőkövesd în roșu paprika, negru și mătase aurie degrade.",
        "Ikonische Matyó-Rose aus Mezőkövesd in Paprikarot, Schwarz und zweifarbiger Goldseide.",
        "Rose Matyó emblématique de Mezőkövesd mêlant rouge paprika, charbon et soie nuancée.",
        "Icónica rosa Matyó de Mezőkövesd en rojo pimentón, carbón y seda dorada matizada.",
        "Iconica rosa Matyó di Mezőkövesd in rosso paprika, antracite e seta dorata sfumata.",
        "Icônica rosa Matyó de Mezőkövesd em vermelho páprica, carvão e seda dourada mesclada.",
    ],
    1110: [
        "Tisza riverfolk garland alternating pine green and crimson variegated splits at brass pins.",
        "Ghirlandă de pe Tisa alternând segmente degrade în verde brad și roșu la bolduri.",
        "Theiß-Girlande mit wechselnden Farbverlauf-Teilungen in Kieferngrün und Karmesin.",
        "Guirlande de la Tisza alternant vert pin et cramoisi nuancés sur des épingles.",
        "Guirnalda del Tisza que alterna verde pino y carmesí matizados en los alfileres.",
        "Ghirlanda del Tibisco che alterna verde pino e cremisi sfumati sugli spilli.",
        "Guirlanda do Tisza alternando verde pinho e carmesim mesclados nos alfinetes.",
    ],
    1111: [
        "Festive Kalocsa lattice combining golden bead crossings with brass pin split points.",
        "Grilaj festiv din Kalocsa îmbinând încrucișările cu mărgele aurii și bolduri de alamă.",
        "Festliches Kalocsa-Gitter mit Goldperlen-Kreuzungen und Messingnadel-Teilungen.",
        "Treillis festif de Kalocsa mariant perles d'or et points d'arrêt épinglés.",
        "Celosía festiva de Kalocsa que une cuentas doradas con cortes de alfiler.",
        "Traliccio festivo di Kalocsa che unisce perline d'oro e arresti su spilli d'ottone.",
        "Treliça festiva de Kalocsa unindo contas douradas com divisões de alfinetes.",
    ],
    1112: [
        "Ceremonial Matyó festive crown uniting crimson, cobalt, pine, and pinned split deduction.",
        "Coroană de sărbătoare Matyó unind roșu, cobalt, verde brad și logica boldurilor.",
        "Zeremonielle Matyó-Krone mit Karmesin, Kobalt, Grün und Stecknadel-Logik.",
        "Couronne cérémonielle Matyó unissant cramoisi, cobalt, pin et déduction épinglée.",
        "Corona ceremonial Matyó que une carmesí, cobalto, pino y lógica de alfileres.",
        "Corona cerimoniale Matyó che unisce cremisi, cobalto, pino e logica degli spilli.",
        "Coroa cerimonial Matyó unindo carmesim, cobalto, pinho e lógica de alfinetes.",
    ],
    1113: [
        "Traditional Buzsák cross-stitch lattice pairing deep indigo and crimson with gold beads and pins.",
        "Grilaj tradițional din Buzsák îmbinând indigo și roșu cu mărgele aurii și bolduri.",
        "Traditionelles Buzsák-Gitter in Indigo und Karmesin mit Goldperlen und Nadeln.",
        "Treillis traditionnel de Buzsák mêlant indigo et cramoisi aux perles d'or et épingles.",
        "Celosía tradicional de Buzsák en índigo y carmesí con cuentas doradas y alfileres.",
        "Traliccio tradizionale di Buzsák in indaco e cremisi con perline d'oro e spilli.",
        "Treliça tradicional de Buzsák em índigo e carmesim com contas douradas e alfinetes.",
    ],
    1114: [
        "Steppe heirloom medallion with twin-needle mirror symmetry and variegated pinned bands.",
        "Medalion de stepă din Hortobágy cu simetrie în oglindă și benzi degrade cu bolduri.",
        "Steppenmedaillon aus Hortobágy mit Spiegelsymmetrie und gesteckten Farbverlaufsbändern.",
        "Médaillon de Hortobágy à symétrie miroir et bandes nuancées épinglées.",
        "Medallón de Hortobágy con simetría espejo y bandas matizadas con alfileres.",
        "Medaglione di Hortobágy a simmetria speculare con fasce sfumate e spilli.",
        "Medalhão de Hortobágy com simetria de espelho e faixas mescladas com alfinetes.",
    ],
    1115: [
        "Baroque Eger textile star weaving gilded bead crossings alongside strict brass tack pins.",
        "Stea barocă din Eger împletind mărgele aurii alături de bolduri stricte de alamă.",
        "Barocker Textilstern aus Eger mit vergoldeten Perlen und strengen Messingnadeln.",
        "Étoile textile baroque d'Eger mêlant perles dorées et épingles strictes en laiton.",
        "Estrella textil barroca de Eger con cuentas doradas y alfileres precisos de latón.",
        "Stella tessile barocca di Eger che intreccia perline dorate e spilli d'ottone.",
        "Estrela têxtil barroca de Eger tecendo contas douradas junto a alfinetes de latão.",
    ],
    1116: [
        "Rich southern Hungarian embroidery panel testing multi-segment variegated pin logic.",
        "Panou bogat din Szeged ce testează segmente multiple în degrade oprite pe bolduri.",
        "Reiches Stickpaneel aus Szeged für mehrteilige Farbverlaufs-Logik an Nadeln.",
        "Panneau brodé de Szeged mettant à l'épreuve les coupes nuancées sur épingles.",
        "Rico panel bordado de Szeged que reta la lógica matizada con varios alfileres.",
        "Ricco pannello ricamato di Szeged che sfida la logica sfumata su più spilli.",
        "Rico painel bordado de Szeged testando segmentos mesclados em vários alfinetes.",
    ],
    1117: [
        "Dense Danube loom weave combining beaded crossings, variegated floss, and brass tack pins.",
        "Țesătură densă dunăreană ce combină mărgele, fire degrade și bolduri de alamă.",
        "Dichtes Donau-Gewebe mit Perlenkreuzungen, Farbverlaufsgarn und Messingnadeln.",
        "Tissage dense du Danube combinant perles, fil nuancé et épingles en laiton.",
        "Denso tejido del Danubio que combina cuentas, hilo matizado y alfileres de latón.",
        "Fitta trama danubiana che unisce perline, filo sfumato e spilli d'ottone.",
        "Trama densa do Danúbio combinando contas, fio mesclado e alfinetes de latão.",
    ],
    1118: [
        "Heirloom Matyó tapestry demanding exact split planning across four festive folk dyes.",
        "Tapiserie de patrimoniu Matyó cerând planificarea exactă a tăieturilor în patru culori.",
        "Traditioneller Matyó-Teppich mit präziser Teilungsplanung in vier Festfarben.",
        "Tapisserie Matyó exigeant une découpe précise à travers quatre teintes festives.",
        "Tapiz tradicional Matyó que exige planificar cortes exactos en cuatro tonos festivos.",
        "Arazzo tradizionale Matyó che richiede divisioni esatte in quattro tinte festive.",
        "Tapeçaria tradicional Matyó exigindo divisões exatas em quatro tons festivos.",
    ],
    1119: [
        "Royal Kalocsa beadwork lattice with zero clues, variegated silk, and precision brass pins.",
        "Grilaj regal Kalocsa cu mărgele, zero indicii, mătase degrade și bolduri de precizie.",
        "Königliches Kalocsa-Perlengerüst ohne Vorgaben, mit Farbverlauf und Messingnadeln.",
        "Treillis royal de Kalocsa sans indice, mêlant perles, soie nuancée et épingles.",
        "Celosía real de Kalocsa sin pistas, con cuentas, seda matizada y alfileres precisos.",
        "Traliccio reale di Kalocsa senza indizi, con perline, seta sfumata e spilli precisi.",
        "Treliça real de Kalocsa sem pistas, com contas, seda mesclada e alfinetes precisos.",
    ],
    1120: [
        "Grandmaster Hungarian celebration rosette uniting crimson, charcoal, emerald, and brass pins.",
        "Rozetă festivă de mare maestru maghiar în roșu, negru, smarald și bolduri de alamă.",
        "Ungarische Meisterrosette in Karmesin, Schwarz, Smaragd und Messingnadeln.",
        "Rosace de grand maître hongroise unissant cramoisi, charbon, émeraude et épingles.",
        "Roseta gran maestro húngara que une carmesí, carbón, esmeralda y alfileres.",
        "Rosone gran maestro ungherese che unisce cremisi, antracite, smeraldo e spilli.",
        "Roseta grão-mestre húngara unindo carmesim, carvão, esmeralda e alfinetes.",
    ],
    525: [
        "Zero-clue grandmaster study uniting Venetian cutwork bridges with Hungarian brass tack pins.",
        "Studiu de maestru fără indicii unind punțile ajur venețiene cu boldurile de alamă.",
        "Meisterstudie ohne Vorgaben: venezianische Lochbrücken treffen auf ungarische Messingnadeln.",
        "Étude de grand maître sans indice unissant ponts ajourés vénitiens et épingles hongroises.",
        "Estudio gran maestro sin pistas que une puentes calados venecianos y alfileres húngaros.",
        "Studio gran maestro senza indizi che unisce trafori veneziani e spilli ungheresi.",
        "Estudo grão-mestre sem pistas unindo pontes de crivo venezianas e alfinetes húngaros.",
    ],
    526: [
        "Variegated silk lattice where threads bridge drawn-thread eyelets yet halt cleanly at brass pins.",
        "Grilaj în degrade unde firele trec pe sub găuri ajur dar se opresc curat la bolduri.",
        "Farbverlaufs-Gitter, in dem Fäden Lochösen überbrücken und exakt an Nadeln stoppen.",
        "Treillis nuancé où les fils franchissent les œillets tout en s'arrêtant aux épingles.",
        "Celosía matizada donde los hilos cruzan calados pero se detienen en los alfileres.",
        "Traliccio sfumato dove i fili superano i trafori fermandosi sugli spilli d'ottone.",
        "Treliça mesclada onde os fios cruzam crivos mas param nos alfinetes de latão.",
    ],
    527: [
        "Interlaced beadwork combining Gold Beads, openwork linen bridges, and forced pin endpoints.",
        "Țesătură cu mărgele aurii ce îmbină punți de in ajur și capete forțate pe bolduri.",
        "Verflochtene Perlenarbeit mit Goldperlen, Lochbrücken und erzwungenen Nadel-Endpunkten.",
        "Perlage entrelacé mêlant perles d'or, ponts ajourés et arrêts forcés sur épingles.",
        "Entrelazado con cuentas doradas, puentes calados y paradas forzadas en alfileres.",
        "Intreccio con perline d'oro, ponti traforati e arresti forzati sugli spilli.",
        "Entrelace com contas douradas, pontes de crivo e paradas forçadas nos alfinetes.",
    ],
    528: [
        "Ultimate Folkstitch showcase weaving cutwork bridges, brass pins, and variegated silk without clues.",
        "Capodopera supremă Folkstitch unind ajur, bolduri și mătase degrade fără niciun indiciu.",
        "Ultimatives Folkstitch-Meisterwerk aus Lochbrücken, Nadeln und Farbverlauf ohne Vorgaben.",
        "Chef-d'œuvre ultime Folkstitch tissant ajouré, épingles et soie nuancée sans indice.",
        "Obra culminante de Folkstitch que une calados, alfileres y seda matizada sin pistas.",
        "Capolavoro finale Folkstitch che intreccia trafori, spilli e seta sfumata senza indizi.",
        "Obra-prima final Folkstitch tecendo crivos, alfinetes e seda mesclada sem pistas.",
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

    sub_cutwork = STATIC_KEYS["UI_HINT_CUTWORK"]
    sub_pins = STATIC_KEYS["UI_HINT_PINS"]
    sub_both = STATIC_KEYS["UI_HINT_CUTWORK_PINS"]

    additions: dict[str, list[str]] = dict(STATIC_KEYS)
    for lid, vals in LEVEL_LORE_I18N.items():
        additions[f"LVL_{lid}_LORE"] = vals
        if 1001 <= lid <= 1020:
            additions[f"LVL_{lid}_SUB"] = sub_cutwork
        elif 1101 <= lid <= 1120:
            additions[f"LVL_{lid}_SUB"] = sub_pins
        else:
            additions[f"LVL_{lid}_SUB"] = sub_both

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

    # Verify 100% coverage across all 264 levels!
    data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
    for lv in data["levels"]:
        lid = lv["id"]
        lk = f"LVL_{lid}_LORE"
        assert lk in key_to_idx, f"Missing {lk}!"
        assert all(rows[key_to_idx[lk]][1:]), f"Empty locale in {lk}!"

    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    print(f"SUCCESS: Wrote {len(rows) - 1} translation keys covering all {len(data['levels'])} levels!")


if __name__ == "__main__":
    main()
