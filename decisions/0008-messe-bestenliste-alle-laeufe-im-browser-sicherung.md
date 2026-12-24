---
status: entschieden
version: 1
datum: 2026-12-14
basiert-auf: 5@v1, 7@v2
tags: daten
betrifft: messe/Ablesetour-Messe.html
---

# Messe-Bestenliste: alle Läufe im Browser, Sicherung als Textdatei

## Frage

Wie werden die Läufe am Messestand gespeichert und gesichert?

## Entscheidung

Jeder abgeschlossene Lauf wird sofort im localStorage unter ablesetour.messe.laeufe gespeichert (id, Name, Gesamtzeit, Fahrt, Haus, Strafzeit, Patzer, Zeitstempel), auch ohne Namen. Die Bestenliste zeigt nur Läufe mit Namen, als Heute und Gesamt. In der Verwaltung (Strg+Alt+B oder Titel 3 s halten) lässt sich eine UTF-8-Textdatei herunterladen: lesbare Gesamtwertung und Wertung je Tag, darunter ein Datenblock (Kennung ABLESETOUR-MESSE-DATEN v1, JSON in einer Zeile). Beim Einlesen werden Läufe über die id zusammengeführt, doppelte übersprungen.

## Begründung

Kein Server nötig, und der Nutzer will die Sicherung ohne Werkzeug lesen können. Der Datenblock in derselben Datei erlaubt trotzdem, die Liste auf einen anderen Rechner zu übertragen oder nach Datenverlust wiederherzustellen.

## Konsequenzen

Gilt nur für einen Browser auf einem Gerät; wer die Browserdaten löscht, verliert alles seit der letzten Sicherung. Die Sicherung muss man selbst herunterladen (kein automatisches Speichern auf Platte). Der Datenblock darf nicht von Hand verändert werden. Die Verwaltung hat keinen PIN, nur einen versteckten Zugang.

## Alternativen

CSV-Export (in Excel je nach Ländereinstellung unlesbar, Umlaute); reines JSON (nicht ohne Werkzeug lesbar); Speichern auf einen Server (Netz am Stand unzuverlässig); Bestenliste nur Top 10 wie im normalen Spiel (dann gehen Läufe verloren).

## Verlauf

- 2026-12-23 · Code geprüft: messe/Ablesetour-Messe.html (nicht committet) · Manuel
  > Notiz: Bestenliste unverändert, nur Grafik
- 2026-12-14 · bestätigt nach Änderung von #7 v2 · Manuel
  > Notiz: Ränge spielen für die Speicherung keine Rolle
- 2026-12-14 · Code geprüft: messe/Ablesetour-Messe.html (nicht committet) · Manuel
  > Notiz: Speicherung unverändert
- 2026-12-14 · Code geprüft: messe/Ablesetour-Messe.html (nicht committet) · Manuel
  > Notiz: Messe-Datei: nur Grafik und Test-Hooks, Speicherung unverändert
- 2026-12-14 · v1 entschieden · Manuel
