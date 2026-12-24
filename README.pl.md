<div align="center">

# Night City Chrome Theme

**Surowy, żółto-czarny motyw do Google Chrome, inspirowany Cyberpunkiem 2077.**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![CI](https://github.com/pi0trdotsys/chrome-theme-night-city/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/chrome-theme-night-city/actions/workflows/ci.yml)
![Chrome](https://img.shields.io/badge/Chrome-theme-4285F4?logo=googlechrome&logoColor=white)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
[![Licencja](https://img.shields.io/github/license/pi0trdotsys/chrome-theme-night-city)](LICENSE)

[Instalacja](#jak-zacząć) · [Zmiana grafik](#własna-wersja) · [Zgłoś problem](https://github.com/pi0trdotsys/chrome-theme-night-city/issues)

</div>

Zdarty żółty pasek narzędzi, czarna ramka okna z pasami ostrzegawczymi i nocne miasto ze świecącym słońcem na każdej nowej karcie. Grafika jest autorska. Rysuje ją skrypt, więc możesz ją zmienić i zbudować własną wersję.

## Zrzuty ekranu

<p align="center">
  <img src="docs/screenshots/new-tab-background.png" alt="Tło nowej karty: czarna panorama miasta z oświetlonymi oknami na tle wielkiego żółtego słońca, z liniami zakłóceń i pasem ostrzegawczym na dole" width="100%"><br>
  <sub>Tło strony nowej karty</sub>
</p>

| Ramka okna | Pasek narzędzi |
|:---:|:---:|
| <img src="theme/images/frame.png" alt="Czarna, porysowana faktura z krótkimi żółtymi kreskami i żółto-czarnym pasem ostrzegawczym wzdłuż dolnej krawędzi" width="400"> | <img src="theme/images/toolbar.png" alt="Jaskrawożółta faktura z drobnymi rysami i śladami zdartej farby" width="400"> |

## Funkcje

- **Czarna ramka okna** z rysami i pasem ostrzegawczym przy kartach.
- **Zdarty żółty pasek narzędzi i zakładek** (`#FCEE09`) z czarnym tekstem.
- **Czarny pasek adresu** z żółtym tekstem.
- **Miasto na nowej karcie:** panorama, słońce, linie obrazu i zakłócenia. Brzegi przechodzą w kolor strony, więc na szerokich ekranach nie widać twardych pasów.
- **Dopasowane szczegóły:** błękitne linki i czerwone nagłówki na nowej karcie.
- **Tylko obrazy i kolory.** Motyw nie ma żadnego kodu, który działałby w przeglądarce.

## Jak zacząć

### Instalacja

1. Pobierz projekt: `git clone https://github.com/pi0trdotsys/chrome-theme-night-city.git` albo **Code → Download ZIP** na GitHubie i rozpakuj plik.
2. Otwórz `chrome://extensions` i włącz **Tryb dewelopera**.
3. Kliknij **Załaduj rozpakowane** i wskaż folder [`theme`](theme).

Zostaw ten folder na dysku, bo Chrome wczytuje z niego motyw.

### Aktualizacja

Uruchom `git pull`, a potem ponownie wczytaj folder `theme`.

### Usuwanie

Otwórz `chrome://settings/appearance` i zresetuj motyw.

## Własna wersja

Grafiki rysuje skrypt, nie powstały ręcznie. Potrzebujesz Pythona 3.12.

```bash
pip install --require-hashes -r tools/requirements.txt
python tools/generate_images.py
python tools/check_theme.py
```

Uruchamiaj polecenia w głównym folderze. Pierwszy skrypt zastępuje obrazy w `theme/images` i podgląd w `docs/screenshots`. Drugi sprawdza manifest i obrazy. Grafika nowej karty ma 3840×1440.

Po każdej zmianie podnieś `version` w [`theme/manifest.json`](theme/manifest.json), zanim ponownie wczytasz motyw. Chrome zapamiętuje zbudowany motyw dla danej wersji.

## Technologie

- Motyw Chrome, Manifest V3
- Python i Pillow do grafik

## Dla deweloperów

```
theme/                  motyw: manifest.json i obrazy
tools/                  generator grafik i testy
docs/screenshots/       podgląd do tego README
```

Skrypt tworzy dokładnie takie same pliki w Windows, macOS i Linuksie. [CI](.github/workflows/ci.yml) sprawdza to na wszystkich trzech systemach, więc razem ze zmianą dodaj do commita wygenerowane obrazy. Ten sam test uruchomisz poleceniem `python tools/check_theme.py --reproduce`.

## Status projektu

Gotowy do użycia. Motyw wczytujesz z folderu, bo nie ma gotowej paczki do pobrania.

## Licencja

[MIT](LICENSE)

Projekt fanowski, niezwiązany z CD PROJEKT RED i przez tę firmę niewspierany. Grafika jest autorska i generowana skryptem.
