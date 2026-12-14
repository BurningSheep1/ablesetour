---
status: entschieden
version: 2
datum: 2026-12-14
basiert-auf: 7@v2
tags: grafik
betrifft: messe/Ablesetour-Messe.html, messe/bilder.js, messe/three-effekte.js
---

# Neue Grafik zuerst nur in der Messe-Version

## Entscheidung

Die Messe-Version bekommt eine überarbeitete Darstellung. Modelle und Oberflächen entstehen weiter im Code (abgerundete Bauteile, Spielzeugfiguren mit Gesicht, Fahrzeuge mit Glanzlack, Glas und Felgen, Canvas-Texturen, Sockelleisten, Gegenlicht). Dazu kommen Bilder aus der medien-werkstatt (FLUX, Maskottchen am PC freigestellt) als WebP in messe/bilder.js: Maskottchen auf dem Startbildschirm, vier Wandbilder, zwei Teppiche. Bildeffekte über die three.js-Nachbearbeitung (EffectComposer, SAOPass, eigene Farbabstimmung mit Vignette) aus messe/three-effekte.js; schwebende Symbole und durchsichtige Teile sind von der Schattenberechnung ausgenommen; bei dauerhaft unter etwa 30 Bildern pro Sekunde schalten sich die Effekte ab, in der Verwaltung gibt es einen Schalter. Die Desktop-Datei bleibt vorerst beim alten Aussehen.

## Begründung

Der Nutzer wollte die Medienwerkstatt und Bildeffekte nutzen (14.12.); Bilder bringen Wärme, die im Code schwer zu zeichnen ist, die Nachbearbeitung gibt dem ganzen Bild Tiefe ohne neue Modelle.

## Konsequenzen

Bilder kosten Geld (dieser Satz 0,31 Euro) und liegen als base64 in bilder.js (rund 290 KB). Die Effekte rendern die Szene für Tiefe und Normalen zusätzlich, das kostet Grafikleistung; deshalb Abschaltautomatik. Blender wurde für diesen Schritt bewusst nicht eingesetzt.

## Alternativen

Fertige glTF-Modelle laden (Stilmix, braucht Lader und eingebettete Dateien wegen file://); Grafik gleich in beiden Dateien ändern (doppelte Arbeit vor dem Probespiel).

## Verlauf

- 2026-12-14 · bestätigt nach Änderung von #7 v2 · Manuel
  > Notiz: Grafik unabhängig von den Rängen
- 2026-12-14 · bearbeitet: Betrifft · Manuel
- 2026-12-14 · v2 neu entschieden · Manuel
  > vorher (v1): Die Messe-Version bekommt eine überarbeitete Darstellung, weiterhin vollständig im Code erzeugt: abgerundete Bauteile, Spielzeugfiguren mit Gesicht, Fahrzeuge mit Glanzlack, Glas und Felgen, Canvas-Texturen für Dielen, Fliesen, Putz, Gras, Asphalt und Fensterreihen, Sockelleisten, Gegenlicht. Die Desktop-Datei bleibt vorerst beim alten Aussehen.
  > Begründung: Für die Messe zählt der erste Eindruck; fertige 3D-Modellsammlungen (z. B. Kenney, CC0) decken Innenräume und Messgeräte nicht ab und würden Stile mischen, die Webseite von Kenney war zudem nicht erreichbar.
- 2026-12-14 · v1 entschieden · Manuel
