#!/usr/bin/env python3
"""Vorschauseiten für geteilte Links: go/<ziel>/ (de) und go/<sprache>/<ziel>/.

Vorschau-Roboter führen kein JavaScript aus und sehen weder #ziel noch ?lang=. Darum hat jedes Ziel eine
kleine Seite mit eigenen Meta-Tags und Bild (og/<ziel>.jpg, 1200×630), die Besucher ins Museum weiterleitet.
Nach neuen oder umbenannten Zielen (DESTINATIONS in index.html) neu laufen lassen.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://helmutqualtinger.github.io/Museum3d/'

# Kennung → deutscher Name (Schlüssel in i18n/*.json)
DESTINATIONS = {
    'saal1': 'Saal I — Porträt', 'saal2': 'Saal II — Landschaft', 'saal3': 'Saal III — Moderne',
    'saal4': 'Saal IV — Skulptur', 'saal5': 'Saal V — Gauguin', 'saal6': 'Saal VI — Höhlenmalerei',
    'terrasse': 'Dachterrasse', 'raketenstart': 'Raketenstart', 'pyramiden': 'Pyramiden von Gizeh',
    'montezuma': 'Federkrone des Moctezuma', 'kolosseum': 'Kolosseum', 'eiffelturm': 'Eiffelturm',
    'burj-khalifa': 'Burj Khalifa',
}
# Sprache → (Name der Galerie, Beschreibung, Locale)
LANGS = {
    'de': ('Galerie der Meister', 'Begehbares 3D-Museum im Browser, direkt zum Ziel: {}.', 'de_DE'),
    'en': ('Gallery of the Masters', 'A walkable 3D museum in your browser, straight to: {}.', 'en_GB'),
    'fr': ('Galerie des Maîtres', 'Un musée 3D à parcourir dans le navigateur, directement vers : {}.', 'fr_FR'),
    'it': ('Galleria dei Maestri', 'Un museo 3D da percorrere nel browser, direttamente a: {}.', 'it_IT'),
}

PAGE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site}">
<meta property="og:locale" content="{locale}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{image}">
<script>location.replace('{target}');</script>
</head>
<body><a href="{target}">{title}</a></body>
</html>
"""

for lang, (site, desc, locale) in LANGS.items():
    words = {} if lang == 'de' else json.loads((ROOT / f'i18n/{lang}.json').read_text())['s']
    for ident, german in DESTINATIONS.items():
        name = words.get(german, german)
        path = f'go/{ident}/' if lang == 'de' else f'go/{lang}/{ident}/'
        up = '../' * path.count('/')
        folder = ROOT / path
        folder.mkdir(parents=True, exist_ok=True)
        esc = lambda t: html.escape(t, quote=True)
        (folder / 'index.html').write_text(PAGE.format(
            lang=lang, locale=locale, site=esc(site), title=esc(f'{name} · {site}'), desc=esc(desc.format(name)),
            url=BASE + path, image=f'{BASE}og/{ident}.jpg', target=f'{up}?lang={lang}#{ident}'))
print(len(LANGS) * len(DESTINATIONS), 'Seiten geschrieben')
