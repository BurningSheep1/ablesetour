# Ablesetour

Ein kleines 3D-Browserspiel über den Alltag im Messdienst. Du bist auf Herbsttour für den „Zählwerk Messdienst“: Wasserzähler ablesen, Heizkostenverteiler tauschen, Rauchwarnmelder prüfen. Und das so schnell wie möglich, ohne Bewohner umzurennen oder über Spielzeug zu stolpern.

Das ganze Spiel steckt in einer einzigen HTML-Datei. Es gibt keinen Build-Schritt und keine Installation.

## Starten

`Ablesetour-Desktop.html` im Browser öffnen, fertig.

Für die 3D-Grafik wird [three.js](https://threejs.org/) (r128) von cdnjs geladen, die Schriften kommen von Google Fonts. Beim ersten Start braucht das Spiel deshalb eine Internetverbindung.

## Steuerung

| Aktion | Tastatur | Touch |
| --- | --- | --- |
| Laufen / Fahren | `WASD` oder Pfeiltasten | links ziehen |
| Arbeiten (Gerät ablesen, tauschen, prüfen, parken) | `Leertaste`, `E` oder `Enter` gedrückt halten | rechts „Halten“ |
| Pause | `P` oder `Esc` | Pause-Knopf |
| Auftrag im Menü wählen | `1` bis `9`, `0` | antippen |
| Auftrag starten / nochmal | `Enter` | |
| Nächster Auftrag (Ergebnisbildschirm) | `N` | |
| Zurück zur Übersicht | `Esc` | |

## Spielprinzip

Jeder Auftrag ist ein Haus, in dem alle Geräte abgearbeitet werden müssen. Gewertet wird die Gesamtzeit aus **Laufzeit + Strafzeit**. Strafzeit gibt es zum Beispiel für Zusammenstöße mit Bewohnern und Tieren, für Unfälle beim Fahren, für Blitzer und geschlossene Schranken, für eine ausgelöste Alarmanlage oder wenn das Baby aufwacht.

Je nach Gesamtzeit gibt es einen Rang:

- **Obermonteur**
- **Monteur**
- **Azubi**
- **Praktikant**

Die Bestzeiten pro Auftrag speichert der Browser lokal (`localStorage`).

Jeder Auftrag hat außerdem eine eigene **Rangliste** mit den zehn schnellsten Läufen. Schafft eine Zeit es in die Top 10, kann man auf dem Ergebnisbildschirm seinen Namen eintragen. Die Top 3 stehen zusätzlich im Auftragsbriefing. Auch die Rangliste liegt nur im Browser (`localStorage`) und gilt deshalb pro Gerät.

### Geräte

| Gerät | Tätigkeit |
| --- | --- |
| Wasserzähler | Ablesen |
| Heizkostenverteiler | Tauschen |
| Rauchwarnmelder | Prüfen |
| Heizungsanlage | Ablesen |
| Rohrbruch | Abdichten |
| Parkplatz | Parken (in den Fahrleveln) |

### Aufträge

1. **Lindenweg 4**: Einfamilienhaus
2. **Hafenstraße 12**: Mehrfamilienhaus, 2. OG
3. **Stadtfahrt**: Innenstadt im Feierabendverkehr
4. **Am Schlossberg 7**: Altbau, 5er-WG
5. **Gartenstraße 3**: Messiewohnung, EG
6. **Baustellenfahrt**: Großbaustelle zur Rushhour
7. **Uferweg 1**: Atriumbungalow am Fluss
8. **Mühlweg 21, Keller**: Kellergeschoss mit Heizungsraum, im Dunkeln
9. **Hafenfahrt**: Containerhafen im Regen
10. **Birkenallee 9**: Doppelhaushälfte, Baby schläft
11. **Villa Sonnenhang**: Smart Home mit Alarmanlage
12. **Weihnachtsfahrt**: Altstadt bei Nacht im Schnee
13. **Hof Brandstätter**: Vierseithof im Januar

In den Fahrleveln steuerst du den Firmenwagen durch den Verkehr und musst am Ende einen Parkplatz finden.

## Messe-Version

Für einen Messestand gibt es im Ordner [`messe/`](messe/) eine eigene Fassung: `messe/Ablesetour-Messe.html` im Browser öffnen (am besten im Vollbild, `F11`). Den ganzen Ordner mitnehmen, die HTML-Datei allein reicht nicht.

**Ablauf:** Eine feste Tour aus zwei Teilen, zusammen etwa zwei bis drei Minuten:

1. **Anfahrt**: kurze Fahrt durchs Viertel mit Ampeln, einem Blitzer und einem Zebrastreifen, am Ende einparken.
2. **Lindenweg 4**: das Einfamilienhaus mit sechs Geräten und Hund Bruno.

Gewertet wird die Gesamtzeit beider Teile (jeweils Laufzeit + Strafzeit). Ränge wie im normalen Spiel gibt es hier nicht, es zählt nur der Platz in der Bestenliste. Zwischen den Teilen zeigt ein kurzes Zwischenbild die Zwischenzeit, danach geht es von selbst weiter.

**Bestenliste:** Der Startbildschirm zeigt die zehn besten Touren, abwechselnd von heute und gesamt. Nach jeder Tour kann man seinen Namen eintragen. Gespeichert werden alle Läufe im Browser (`localStorage`, Schlüssel `ablesetour.messe.laeufe`), auch die ohne Namen; in der Bestenliste stehen nur Läufe mit Namen.

**Für den Stand:**

- Bleibt ein Lauf 45 Sekunden ohne Eingabe, bricht er ab und das Spiel kehrt zum Start zurück. Der Ergebnisbildschirm geht nach 60 Sekunden von selbst zurück.
- Mit `Enter` startet die Tour, auf dem Ergebnisbildschirm startet `Enter` die nächste Tour.
- Die **Verwaltung** öffnet sich mit `Strg` + `Alt` + `B` oder indem man den Titel „Ablesetour“ drei Sekunden gedrückt hält. Dort gibt es:
  - **Sicherung herunterladen**: eine Textdatei mit Gesamtwertung und Wertung je Tag, lesbar in jedem Editor. Unten steht ein Datenblock, mit dem sich die Sicherung wieder einlesen lässt.
  - **Sicherung einlesen**: übernimmt die Läufe aus einer Sicherung, doppelte werden übersprungen. So lässt sich die Liste auch auf einen anderen Rechner umziehen.
  - einzelne Läufe löschen (z. B. unpassende Namen) und alle Läufe löschen.
- Die Messe-Version braucht kein Internet: three.js (MIT) liegt als `messe/three.min.js` daneben, die Schriften Barlow, Barlow Condensed und Lilita One (SIL Open Font License) stecken in der HTML-Datei.
- Die Grafik der Messe-Version ist überarbeitet (abgerundete Spielzeug-Optik, Figuren mit Gesicht, Fahrzeuge mit Glanzlack und Felgen, Texturen für Böden, Gras, Asphalt und Fenster). Die meisten Formen und Texturen entstehen im Code; dazu kommen Bilder aus der medien-werkstatt (FLUX): das Maskottchen auf dem Startbildschirm, vier Wandbilder und zwei Teppiche im Haus (`messe/bilder.js`).
- **3D-Modelle:** Figuren, Hund Bruno, Transporter, Autos, Messgeräte, Möbel, Fenster, Bäume und Büsche sind richtige 3D-Modelle (`messe/modelle.js`, geladen mit `messe/three-gltf.js`). Gebaut werden sie mit `messe/modelle/bauen.sh` aus `messe/modelle/szene.py`; dafür braucht es Blender und das Repo medien-werkstatt, zum Spielen beides nicht. Fehlt `modelle.js`, zeigt das Spiel die einfachen Formen aus dem Code.
- **Licht:** Eine kleine Lichtumgebung spiegelt sich in Metall, Lack und Glas. Die Wände sind schmal (36 cm im Spielmaß), jede Seite trägt die Farbe ihres Raums. Einrichtung an den Wänden steht im Auftrag unter `deko`.
- **Bildrate messen:** `Ablesetour-Messe.html?fps` zeigt oben links Bilder je Sekunde, das längste Bild und ob die Bildeffekte an sind.
- **Bildeffekte:** weiche Schatten in Ecken und unter Möbeln (Umgebungsverdeckung, SAO), Farbabstimmung und Vignette über die Nachbearbeitung von three.js (`messe/three-effekte.js`). Ruckelt das Spiel dauerhaft, schalten sich die Effekte von selbst ab; in der Verwaltung lassen sie sich auch von Hand aus- und einschalten.
- Die Funksprüche der Zentrale (`messe/ansagen.js`) sind mit der medien-werkstatt am PC erzeugt (Qwen3-TTS, Stimme „kumpel“). Fehlt die Datei, läuft das Spiel ohne Ansagen.

Tipp: Am Ende jedes Messetags die Sicherung herunterladen. Browserdaten löschen oder ein anderes Browserprofil bedeutet sonst eine leere Liste.

## Technik

- Reines HTML, CSS und JavaScript in einer Datei
- 3D-Darstellung mit three.js r128
- Läuft am Rechner und auf dem Smartphone (Touch-Steuerung, Vibration, Safe-Area-Unterstützung)

## Lizenz

[MIT](LICENSE)
