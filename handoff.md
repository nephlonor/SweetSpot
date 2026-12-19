# Handoff

Nur offene Tasks hier. Was erledigt ist, gehört nach `docs/CHANGELOG.md` (und wird hier gelöscht).

MODELL: claude-sonnet-5-5
STATUS: OPEN
PUSH: ja

# SentryWorld, Stevens Point (WI), seit Build 16.0 für alle spielbar, „im Bau“-Hinweis an
- Pipeline `tools/course-pipeline/sentryworld/` (Kopie von Eisenhower, Reihenfolge im README). OSM vollständig (inkl. Blumenbeete `landuse=flowerbed` am 16.), LiDAR 3DEP `USGS_LPC_WI_Portage_2016`. Zwischendaten (npy, Luftbilder, OSM) sind nicht im Repo: Pipeline neu laufen lassen.
- Scorecard GolfPass Black/Blue/White (7102/6543/5961 yd, Summen stimmen; die Tee-Tabelle dort nennt 7145 yd für Black, eine andere Kartenversion). Gespielt 6536 m gegen 6494 m Karte.
- Abschläge verlängert: 16 um 23 m, 7 um 9 m, 11 und 14 um 4 m. Auf den Luftbildern prüfen (`tcrop.py`), ggf. `TEE_BOX`. Loch 13: Black und Blue gleich lang (419 yd), so auf der Karte.
- Abschlag 1 von Hand gesetzt (16.1, `TEE_BOX`; die Suche nach Kartenlänge hatte den vorderen Abschlag von 17 genommen). Übrige Löcher auf Fremd-Abschläge geprüft: 8 (47 m hinter OSM, eigene Box im Wald), 6 und 12 (eigene Boxen) ok.
- Wassergraben an 9 (OSM `waterway=ditch`) seit 16.1 mit `creek: true`: 0,6–1 m tief, Penalty Area. Grabenbreite 4 m (Guide-Bachbreite), echt schmaler; falls zu breit: `buffer_line(cur, 4.0)` in `build.py`.
- Farben (`SW_OFF`) aus dem Esri-Luftbild abgeleitet, nicht aus Fotos: Abgleich mit Club-/Spielerfotos offen (Guide Schritt 9). Fahnenfarbe nicht angepasst (Standard rot), unbestätigt.
- Bäume: 60 % Nadelbäume (Rot-/Weymouthskiefer), aus Kronenform geschätzt; mit Fotos prüfen. Blumenbeet am 16.: ca. 1500 Pflanzen in vier Farbgruppen, Lage aus OSM.
- Noch nicht gemacht (Guide Schritte 2–7): Grüns von Hand nachzeichnen, Bunker-Review, Baum-Tweaks pro Abschlag, Mähmuster, Drohnenansicht.
- Daily-Rotation ab 10.01.2027 (zuerst), gleich in `index.html`, `leaderboard.yml`, `daily-overall.js`.

# Eisenhower Golf Club, Silver (CO), seit Build 15.0 für alle spielbar, „im Bau“-Hinweis an
- Heimplatz von TYWO. Pipeline `tools/course-pipeline/eisenhower/` (Kopie von Sawgrass): OSM vollständig (Blue und Silver teilen sich den Umriss, `parse.py` behält die Löcher „Silver N“, `prep.py` nur Features, die näher an Silver- als an Blue-Linien liegen), LiDAR 3DEP `CO_Eastern_ElPaso_2018`. Reihenfolge: OSM bbox `-104.882,38.997,-104.842,39.010` → `r.osm`, `LAT0=39.0031 LON0=-104.8698 CNAME=Eisenhower python3 parse.py`, `python3 ept.py 13 && python3 chm.py && python3 gnd.py && python3 mkgrids.py`, `python3 gme.py -1000 -600 1000 600 19 0.5 course_esri.jpg`, `python3 prep.py`, `python3 build.py`.
- Scorecard: GolfLink Blue/White/Red (6519/6017/5479 yd, Summen stimmen), Handicap von GolfPass (deren Yardages weichen ab). Gespielt 5970 m gegen 5961 m Karte.
- Abschläge verlängert: 16 um 53 m (OSM-Linie 287 m, Karte 342 m; steht dadurch im Wald, Schneise frei), 5 um 36 m, 1 um 29 m, 14 um 27 m, 17 um 26 m. Auf den Luftbildern prüfen (`tcrop2.py`), ggf. `TEE_BOX`.
- Farben (`FOOT_OFF`) nur aus dem Esri-Luftbild abgeleitet, nicht aus Fotos: Farbabgleich mit Spielerfotos/Club-Fotos offen (Guide Schritt 9). Das native Gras (DEEP) wirkt in den Renderings fast wie Erde, evtl. heller/grüner.
- Abschlag 1 seit 16.2 von Hand auf der erhöhten OSM-Box (TYWO: eben, Gefälle direkt davor), 29 m kürzer als die Karte.
- Fahne Air-Force-Blau mit weisser Zahl: unbestätigt (TYWO fragen). Rampart Range/Pikes Peak am Horizont im Westen.
- Noch nicht gemacht (Guide Schritte 2–7): Grüns von Hand nachzeichnen, Bunker-Review, Baum-Tweaks pro Abschlag, Mähmuster, Drohnenansicht.
- Daily-Rotation ab 27.12.2026 (zuerst).

# Nächster neuer Platz
- Kandidat: **Hidden Valley (Pennsylvania)**, Heimplatz von ULRICH. Welcher Hidden-Valley-Platz genau, ist offen (beim User/ULRICH bestätigen).
- Der neue Platz bekommt den „im Bau“-Hinweis (`PBN_SHOW.<key>: true`).

# Four Mile Ranch
- Seit 16.2: Gebäude vor Abschlag 7 und 16 entfernt (TYWO), jeder Ball in der Wüste neben dem Gras wird gesucht (`lostDeep`). Gebäude 23 m seitlich vom Abschlag 13 ist noch drin: auf dem Luftbild prüfen, ob es echt ist.

# Ziel
Westminster National (MD) und Landmand (NE) fertigbauen. Beide sind für alle spielbar (seit Build 11.0), der „im Bau“-Hinweis ist seit Build 11.9 aus, seit 08.11.2026 in der Daily-Rotation.

# Offen
- **Landmand-Gelände:** Das LiDAR (USGS NE Northeast 2020) zeigt den Platz noch im Bau: Das Großrelief stimmt, die Konturen der Grüns und Bunker fehlen weitgehend. Prüfen, ob es neueres LiDAR gibt; sonst Grüns und Bunker formen.
- **Landmand-Routing:** Im Luftbild liegen zwischen den 18 OSM-Löchern weitere Spielbahnen (vermutlich Kurzplatz oder Putting-Kurs). Prüfen, ob die Zuordnung stimmt.
- **Westminster-Abschläge:** 6, 11, 13, 14 und 15 wurden auf Kartenlänge nach hinten verlängert (14/15 um 57–59 m); 6, 11, 13 und 15 stehen dadurch im Wald (Schneise, Sicht frei). Die echten Abschläge auf den Luftbildern prüfen (`tcrop2.py`) und wie Loch 7 per `TEE_BOX` setzen.
- Noch nicht gemacht (Guide Schritte 2–7): Grüns von Hand nachzeichnen, Bunker-Review, Baum-Tweaks pro Abschlag, Mähmuster, Drohnenansicht, Kartentest (`mapt.js`), Klangpegel (`snd.js`).

# TPC Sawgrass (FL), seit Build 14.0 für alle spielbar, „im Bau“-Hinweis seit 14.10 aus
- Pipeline `tools/course-pipeline/sawgrass/` (Reihenfolge im README). OSM vollständig, LiDAR 3DEP St Johns 2018. Tribünen von `build.py` automatisch gesetzt (nicht die echten Turnier-Standorte), Publikum-Jubel in `crowdReact`/`crowdBuf`.
- Auf echten Geräten prüfen: Lautstärke der Publikums-Aufnahmen (14.2) gegen Musik/Schlag, Bildrate an 16–18 (bis ~2500 Fans je Loch), Erzeugung der Klangpuffer (~0,8 s in Headless, wird 2,5 s nach Lochaufbau vorab gerechnet).
- Noch nicht gemacht (Guide Schritte 2–7, 9): Grüns von Hand nachzeichnen, Bunker-Review, Abschläge auf den Luftbildern prüfen (2, 6, 9, 12 um 15–23 m verlängert), Baum-Tweaks pro Abschlag, Mähmuster, Drohnenansicht, Farbvergleich mit Fotos, Fahnenfarbe (rot mit weißer Zahl, unbestätigt).
- Seit 14.12.2026 in der Daily-Rotation.

# Fields Ranch East (TX), seit Build 13.0 für alle spielbar, „im Bau“-Hinweis seit 14.0 aus
- Pipeline `tools/course-pipeline/fieldsranch/` (Reihenfolge im README). Kein LiDAR vom gebauten Platz: Gelände Esri World Elevation (vor dem Bau), Bäume aus dem Esri-Luftbild (`chm_img.py`, Wohnsiedlung `RESIDENTIAL` ausgenommen). Wenn TxGIO/3DEP neueres LiDAR veröffentlicht (Kachel 3396501c2), Gelände und Bäume daraus neu bauen; dann fehlen auch die Grün- und Bunkerkonturen nicht mehr.
- Abschläge 10 und 18 per `teeAim` (13.4); alle anderen geprüft: vorgeschlagener Drive landet auf dem Fairway. Bäume halbiert (13.4); falls weitere Abschläge falsch zielen: Ziel per `teeAim` setzen ([m entlang der Linie zum Grün, m links], Lochindex ab 0).
- Grüns auf höchstens 2,5 % Neigung begrenzt (13.3, `greenFlat` in `RDS.fieldsranch`); mit echtem LiDAR später wieder lockern.
- Erledigt in 13.2: Abschläge geprüft (11 von Hand, `TEE_BOX`), Grüns geprüft, 5 Sandflächen ergänzt (`SAND_HAND`), Bäume gesäubert, Farben/Fahne/Mähmuster nach Spielerfotos.
- Längen: 18 spielt 524 m statt 509 m (OSM-Abschlag hinten), 11 nur 334 m statt 358 m (die I-Box liegt nicht weiter hinten; die Kartenlänge gilt wohl für eine Box, die OSM nicht kennt).
- Offen: Baumdichte am Panther Creek grob (aus dem Foto geschätzt, Höhen synthetisch). Grüne Konturen fehlen im Gelände (Vorbau-Relief). Drohnenansicht nicht geprüft.
- Seit 14.12.2026 in der Daily-Rotation.

# Ledgeview (WI), seit Build 12.0 für alle spielbar
- Pipeline `tools/course-pipeline/ledgeview/` (Kopie von Westminster; OSM vollständig, LiDAR `WI_Brown_2_2020` EPT). Daten neu: Skripte in einen Arbeitsordner kopieren, dort `python3 ept.py 13 && python3 chm.py && python3 gnd.py && python3 mkgrids.py`, Luftbild `python3 gme.py -560 -460 560 500 19 0.5 course_esri.jpg`, OSM-Extrakt (`api.openstreetmap.org/api/0.6/map?bbox=-88.004,44.420,-87.982,44.434` → `r.osm`), `LAT0=44.4272 LON0=-87.9936 CNAME=Ledgeview python3 parse.py`, `python3 prep.py`, `python3 build.py`.
- Noch nicht gemacht (Guide Schritte 2–7): Grüns von Hand nachzeichnen, Bunker-Review, Abschläge auf den Luftbildern prüfen (4 und 11 sind um 16 m nach hinten verlängert), Baum-Tweaks pro Abschlag, Drohnenansicht gegen Fotos.
- Unbestätigt: Fahnenfarbe (gold mit grüner Zahl nach den Club-Farben, kein Foto der echten Fahnen gefunden). RED (Heimkurs) fragen.
- Seit 08.11.2026 in der Daily-Rotation.

# Grafik-Update (Builds 13.7, 13.8)
- Auf echten Geräten prüfen (nur im Headless-Chromium getestet): Bildrate auf iPhone/Android in Auto und High, Fernschatten und Boden-Details bei Dawn/Dusk, Blick zur Sonne (Sonnenscheibe, Dunst).
- Farben: Sonne stärker, Himmelslicht kühler, dazu die Farbabstimmung im letzten Durchgang. Die an Fotos abgeglichenen Platzfarben (Fields Ranch, Ledgeview, Landmand …) wirken etwas satter; falls zu kräftig: `hemW`/Sonnenstärke in `updateWeatherVisuals` oder die Grade-Zeilen im Tilt-Shift-Shader zurücknehmen.
- Fernschatten nehmen die Baumhöhe aus dem Kronenradius (echte Plätze) und ignorieren das Gelände; wenn Schatten an Hängen falsch liegen, Höhe in `plan` mitgeben.
- 13.8: Neue Baum-/Fels-/Wolkenmodelle und Unterwuchs nur im Headless-Chromium geprüft. Liegende Stämme, Stümpfe, Farne und Steine haben keine Kollision; falls das beim Spielen stört, Kollider ergänzen oder weiter von der Spiellinie weg setzen (`buildUndergrowth`). Menschengemachte Objekte (Bank, Schilder, Abfalleimer, Gebäude, Brücken) sind noch die alten.
