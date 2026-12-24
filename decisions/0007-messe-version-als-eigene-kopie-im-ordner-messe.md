---
status: entschieden
version: 2
datum: 2026-12-14
basiert-auf: 1@v1, 4@v1, 3@v1
tags: architektur
betrifft: messe/
---

# Messe-Version als eigene Kopie im Ordner messe

## Frage

Wie wird die Messe-Fassung (feste Tour aus Fahrt und Haus, Bestenliste, Kiosk-Betrieb) gebaut, ohne das normale Spiel zu verändern?

## Entscheidung

Eigene Datei messe/Ablesetour-Messe.html als Kopie von Ablesetour-Desktop.html mit eigenen Änderungen. Die Tour sind zwei eigene Einträge in LEVELS (messe:true): die kurze Anfahrt (3x3-Stadt, ein Blitzer, ein Zebrastreifen) und Lindenweg 4. Gewertet wird die Summe beider Teile; Ränge (Obermonteur bis Praktikant) gibt es in der Messe-Version nicht, der Ergebnis-Stempel zeigt nur die Plätze 1 bis 3 des Tages. Die Messe-Fassung läuft ohne Internet: three.js r128 liegt als messe/three.min.js daneben (bewusst ohne CDN-Rückfall), die Schriften sind als base64 in die HTML-Datei eingebettet, Ansagen in messe/ansagen.js.

## Begründung

Nutzer (14.12.): Ränge braucht es in der Messe-Version nicht; am Stand zählt nur der Platz in der Bestenliste.

## Konsequenzen

Zwei Dateien mit viel gleichem Code: Spielkorrekturen müssen bei Bedarf in beiden nachgezogen werden. Die Messe-Fassung ist ein Ordner, nicht eine einzelne Datei; die Schrift-Einbettung macht die HTML-Datei rund 170 KB größer. Schriften per file:// aus eigenen Dateien laden blockiert Chrome, daher die Einbettung.

## Alternativen

Messe-Modus per Schalter in der Desktop-Datei (vermischt Kiosk-Logik mit dem normalen Spiel); Build-Schritt, der beide Fassungen erzeugt (widerspricht #1); alles inklusive three.js in eine Datei einbetten (600 KB Bibliothek in der HTML-Datei, schwer zu bearbeiten).

## Verlauf

- 2026-12-23 · Code geprüft: messe/ (nicht committet) · Manuel
  > Notiz: Weiter ein Ordner ohne Internet, drei Teile mehr (modelle.js, three-gltf.js, modelle/)
- 2026-12-14 · v2 neu entschieden · Manuel
  > vorher (v1): Eigene Datei messe/Ablesetour-Messe.html als Kopie von Ablesetour-Desktop.html mit eigenen Änderungen. Die Tour sind zwei eigene Einträge in LEVELS (messe:true): die kurze Anfahrt (3x3-Stadt, ein Blitzer, ein Zebrastreifen) und Lindenweg 4. Gewertet wird die Summe beider Teile, Rang aus der Summe der Zeitschwellen. Die Messe-Fassung läuft ohne Internet: three.js r128 liegt als messe/three.min.js daneben (bewusst ohne CDN-Rückfall), die Schriften sind als base64 in die HTML-Datei eingebettet, Ansagen in messe/ansagen.js.
  > Begründung: Am Messestand ist das WLAN unzuverlässig, und das normale Spiel mit 13 Aufträgen soll unverändert bleiben. Eine Kopie lässt sich frei auf den Stand zuschneiden (Startbildschirm mit Bestenliste, Leerlauf-Rücksprung, Verwaltung).
- 2026-12-14 · Code geprüft: messe/ (nicht committet) · Manuel
  > Notiz: Weiter ein Ordner ohne Internet, zwei Dateien mehr (bilder.js, three-effekte.js)
- 2026-12-14 · basiert jetzt auf #3 · Manuel
- 2026-12-14 · basiert jetzt auf #4 · Manuel
- 2026-12-14 · v1 entschieden · Manuel
