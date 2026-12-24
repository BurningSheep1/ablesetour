---
status: entschieden
version: 4
datum: 2026-12-24
basiert-auf: 7@v2
tags: grafik
betrifft: messe/Ablesetour-Messe.html, messe/bilder.js, messe/three-effekte.js, messe/three-gltf.js, messe/modelle.js, messe/modelle/
---

# Neue Grafik zuerst nur in der Messe-Version

## Entscheidung

Die Messe-Version bekommt eine überarbeitete Darstellung im Stil eines hochwertigen Miniaturmodells. Figuren (in Gelenkteilen), Hund, Transporter, Autos, Räder, Messgeräte, Möbel, Fenster, Deko, Bäume und Büsche sind eigene 3D-Modelle, gebaut mit Blender und den mw-Hilfen der medien-werkstatt (messe/modelle/szene.py, bauen.sh), als glTF base64 in messe/modelle.js, geladen mit GLTFLoader r128 (messe/three-gltf.js). Materialien mit Namen F_… färbt das Spiel je Exemplar ein. Fehlt ein Modell, baut der Code die bisherige Form. Wände belegen im Raster weiter eine Kachel, werden aber nur 0,36 dick gebaut (WD); Geräte und Möbel rücken an die Wand, die Kollision rechnet mit Rechtecken (hindernisse) statt ganzer Kacheln. Wandseiten in Raumfarben, Böden als zusammengefasste Körper. MeshStandardMaterial mit im Code gebauter Lichtumgebung. Unverändert: Bilder aus der medien-werkstatt (messe/bilder.js) und Bildeffekte SAO, Farbabstimmung, Vignette (messe/three-effekte.js) mit Abschaltautomatik und Schalter. Die Desktop-Datei bleibt beim alten Aussehen.

## Begründung

Der Nutzer fand die Probe-Ecke gut und wollte weiter verschönern, ausdrücklich auch schmalere Wände und die Figur (24.12.). Das Raster bleibt, damit Aufträge als Text lesbar bleiben (#3) und Wege der Bewohner unverändert funktionieren.

## Konsequenzen

modelle.js ist rund 7,7 MB groß. Räume sind begehbar größer als im Raster (bis 0,62 je Wandseite), Laufzeiten können sich leicht ändern; alte Bestzeiten sind nicht ganz vergleichbar. Rund 160.000 Dreiecke im Haus (vorher rund 18.000), Leistung auf dem Messe-Rechner mit ?fps messen. Zum Ändern der Modelle braucht es Blender und das Repo medien-werkstatt, zum Spielen nicht. Die übrigen 13 Aufträge in der Messe-Datei sind mit den schmalen Wänden nicht geprüft, sie sind dort nicht spielbar.

## Alternativen

Nur fertige glTF-Modelle laden (Stilmix); alles weiter im Code bauen (wirkt einfach); Grafik gleich in beiden Dateien ändern (doppelte Arbeit vor dem Probespiel).

## Verlauf

- 2026-12-24 · v4 neu entschieden · Manuel
  > vorher (v3): Die Messe-Version bekommt eine überarbeitete Darstellung im Stil eines hochwertigen Miniaturmodells. Wichtige Objekte sind eigene 3D-Modelle, gebaut mit Blender und den mw-Hilfen der medien-werkstatt (messe/modelle/szene.py, bauen.sh) und als glTF base64 in messe/modelle.js eingebettet; geladen mit GLTFLoader r128 (messe/three-gltf.js). Probe-Ecke: Wasserzähler, Heizkörper, Heizkostenverteiler alt/neu, Sofa. Fehlt ein Modell, baut der Code die bisherige Form. Alle übrigen Formen und Texturen entstehen weiter im Code, jetzt mit MeshStandardMaterial und einer im Code gebauten Lichtumgebung; Wandkronen mit hellem Rand und Füllung. Unverändert: Bilder aus der medien-werkstatt (messe/bilder.js) und Bildeffekte SAO, Farbabstimmung, Vignette (messe/three-effekte.js) mit Abschaltautomatik und Schalter. Die Desktop-Datei bleibt beim alten Aussehen.
  > Begründung: Der Nutzer wollte mehr Hochwertigkeit und hat die Probe-Ecke freigegeben (23.12.). Echte Formen und spiegelnde Materialien sind im Code kaum zu zeichnen; eigene Modelle vermeiden den Stilmix fertiger Sammlungen.
- 2026-12-23 · bearbeitet: Alternativen, Betrifft · Manuel
- 2026-12-23 · v3 neu entschieden · Manuel
  > vorher (v2): Die Messe-Version bekommt eine überarbeitete Darstellung. Modelle und Oberflächen entstehen weiter im Code (abgerundete Bauteile, Spielzeugfiguren mit Gesicht, Fahrzeuge mit Glanzlack, Glas und Felgen, Canvas-Texturen, Sockelleisten, Gegenlicht). Dazu kommen Bilder aus der medien-werkstatt (FLUX, Maskottchen am PC freigestellt) als WebP in messe/bilder.js: Maskottchen auf dem Startbildschirm, vier Wandbilder, zwei Teppiche. Bildeffekte über die three.js-Nachbearbeitung (EffectComposer, SAOPass, eigene Farbabstimmung mit Vignette) aus messe/three-effekte.js; schwebende Symbole und durchsichtige Teile sind von der Schattenberechnung ausgenommen; bei dauerhaft unter etwa 30 Bildern pro Sekunde schalten sich die Effekte ab, in der Verwaltung gibt es einen Schalter. Die Desktop-Datei bleibt vorerst beim alten Aussehen.
  > Begründung: Der Nutzer wollte die Medienwerkstatt und Bildeffekte nutzen (14.12.); Bilder bringen Wärme, die im Code schwer zu zeichnen ist, die Nachbearbeitung gibt dem ganzen Bild Tiefe ohne neue Modelle.
- 2026-12-14 · bestätigt nach Änderung von #7 v2 · Manuel
  > Notiz: Grafik unabhängig von den Rängen
- 2026-12-14 · bearbeitet: Betrifft · Manuel
- 2026-12-14 · v2 neu entschieden · Manuel
  > vorher (v1): Die Messe-Version bekommt eine überarbeitete Darstellung, weiterhin vollständig im Code erzeugt: abgerundete Bauteile, Spielzeugfiguren mit Gesicht, Fahrzeuge mit Glanzlack, Glas und Felgen, Canvas-Texturen für Dielen, Fliesen, Putz, Gras, Asphalt und Fensterreihen, Sockelleisten, Gegenlicht. Die Desktop-Datei bleibt vorerst beim alten Aussehen.
  > Begründung: Für die Messe zählt der erste Eindruck; fertige 3D-Modellsammlungen (z. B. Kenney, CC0) decken Innenräume und Messgeräte nicht ab und würden Stile mischen, die Webseite von Kenney war zudem nicht erreichbar.
- 2026-12-14 · v1 entschieden · Manuel
