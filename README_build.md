# Build .exe (PyInstaller) — notatki wewnętrzne

Dokument dla nas (autorów), nie dla prowadzącego. Opisuje, jak zbudować
pojedynczy plik wykonywalny `program.exe` z `main.py`.

## Wymagania

- Windows + Python 3 (testowane na 3.14).
- `pip` w PATH.

## 1. Instalacja PyInstallera

```
pip install pyinstaller
```

(jednorazowo, do globalnego Pythona albo do venv-a — bez różnicy)

## 2. Build

W katalogu `projekt/`:

```
pyinstaller --onefile --name program main.py
```

- `--onefile` — wszystko (interpreter Pythona + skrypt + biblioteka standardowa)
  pakowane do jednego `.exe`. Nie potrzeba żadnych dodatkowych `.dll` —
  PyInstaller wciąga je do bundla.
- `--name program` — wynikowy plik nazwany `program.exe`.

## 3. Gdzie jest wynik

```
projekt/dist/program.exe
```

Plik samowystarczalny — można go skopiować na maszynę bez Pythona i odpalić.

PyInstaller generuje też przy okazji:
- `build/` — robocze pliki kompilacji (można skasować),
- `program.spec` — plik konfiguracyjny (można skasować lub zachować).

## 4. Sanity check

Sprawdź, że działa, na jednym z testów:

```
dist\program.exe testy\test1_maly.txt
```

Powinno wypisać raport zakończony linią `LICZBA SZKIELETOW: 5`.

Test na maszynie bez Pythona: skopiuj `dist\program.exe` + dowolny `*.txt`
na czysty Windows i odpal — musi działać bez instalacji.

## 5. Czyszczenie przed oddaniem

Do paczki dla prowadzącego nie pakujemy `build/`, `__pycache__/`, `*.spec`
ani `dist/` — chyba że treść zadania wymaga oddania samego `.exe`.
Reguła jednoznaczna: oddajemy kod źródłowy (`main.py`, testy, instrukcję),
a `.exe` dorzucamy tylko jeśli platforma uczelniana go przyjmuje.
