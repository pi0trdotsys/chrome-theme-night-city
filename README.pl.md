# Night City Chrome Theme

**Raw yellow Chrome theme inspired by Cyberpunk 2077 · Surowy, żółty motyw Chrome inspirowany Cyberpunkiem 2077**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![License](https://img.shields.io/github/license/pi0trdotsys/chrome-theme-night-city)](LICENSE)
![Chrome](https://img.shields.io/badge/browser-Chrome-4285F4)
![Python](https://img.shields.io/badge/generator-Python-3776AB)

Surowy, żółto-czarny motyw do Google Chrome. Zdarta żółta belka narzędzi, czarna ramka z hazard stripes i nocne miasto ze świecącym słońcem na nowej karcie.

![Tło nowej karty](docs/screenshots/new-tab-background.png)

## Funkcje

- Czarna ramka okna z rysami i paskiem hazard przy kartach.
- Zdarta, surowa żółć (`#FCEE09`) na pasku narzędzi i zakładek z czarnym tekstem.
- Czarny pasek adresu z żółtym tekstem.
- Tło nowej karty: skyline, słońce, scanlines i glitch, rozmyte do koloru strony, więc na szerokich ekranach nie ma twardych pasów.
- Cyjanowe linki i czerwone nagłówki na nowej karcie.

## Instalacja

1. Wejdź na `chrome://extensions` i włącz **Tryb dewelopera**.
2. Kliknij **Załaduj rozpakowane** i wskaż folder [`theme`](theme).
3. Żeby wrócić do poprzedniego wyglądu, otwórz `chrome://settings/appearance` i zresetuj motyw.

Po zmianie plików podnieś `version` w [`theme/manifest.json`](theme/manifest.json). Chrome zapamiętuje zbudowany motyw dla danej wersji.

## Generowanie grafik

Grafiki są generowane skryptem, nie rysowane ręcznie.

```bash
pip install pillow
python tools/generate_images.py
```

Uruchamiaj z katalogu głównego repo. Skrypt nadpisuje `theme/images/*.png` oraz `docs/screenshots/new-tab-background.png`. Grafika nowej karty ma 3840x1440; skrypt używa czcionek Windows (`impact.ttf`, `consola.ttf`), a gdy ich nie ma, domyślnej.

## Struktura projektu

```text
theme/                  motyw Chrome (manifest.json + grafiki)
tools/                  generator grafik (Python, Pillow)
docs/screenshots/       podgląd użyty w README
```

## Uwagi

Projekt fanowski, niezwiązany z CD PROJEKT RED i przez nią niewspierany. Grafika jest autorska i generowana skryptem.

## Licencja

MIT - zobacz [LICENSE](LICENSE).
