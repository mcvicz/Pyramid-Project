# Piramida ze szkieletami

Program rozwiązuje zadanie polegające na policzeniu szkieletów znajdujących się
w korytarzach piramidy.

Piramida składa się z ponumerowanych komór połączonych korytarzami. Użytkownik
podaje komorę wejściową oraz zasięg pochodni. Program sprawdza, do których komór
dociera światło, a następnie liczy korytarze znajdujące się w tym zasięgu.
W każdym takim korytarzu znajduje się jeden szkielet.

Korytarz jest uznawany za oświetlony, jeżeli obie połączone nim komory znajdują
się w zasięgu pochodni. Zasięg jest liczony jako liczba korytarzy, które trzeba
przejść od komory wejściowej.

## Jak uruchomić program

Do uruchomienia potrzebny jest Python 3. Program nie wymaga instalowania
dodatkowych bibliotek.

1. Otwórz terminal w katalogu projektu.
2. Uruchom polecenie:

```text
python main.py dane.txt
```

Jeżeli polecenie `python` nie działa, w systemie Windows można użyć:

```text
py main.py dane.txt
```

Plik `dane.txt` zawiera przykładową piramidę. Można również podać nazwę
własnego pliku z danymi.

Program można uruchomić bez nazwy pliku:

```text
python main.py
```

W takim przypadku poprosi o podanie ścieżki do pliku.


## Przygotowanie danych

Plik z danymi powinien być zapisany jako zwykły plik tekstowy w kodowaniu
UTF-8. Pierwszy wiersz powinien zawierać cztery liczby:

```text
N M P s
```

Znaczenie liczb:

- `N` - liczba komór, numerowanych od 1 do `N`,
- `M` - liczba korytarzy,
- `P` - zasięg pochodni, równy 0 lub większy,
- `s` - numer komory wejściowej, od 1 do `N`.

W kolejnych `M` wierszach należy podać po dwa numery komór połączonych
korytarzem:

```text
u v
```

Korytarze działają w obie strony. Można podać kilka osobnych korytarzy
łączących te same komory, a każdy z nich zostanie policzony oddzielnie.
Nie można natomiast utworzyć korytarza prowadzącego z komory do niej samej.

Puste wiersze oraz wiersze rozpoczynające się znakiem `#` są pomijane.

Przykład:

```text
5 6 2 1
1 2
2 3
3 4
4 5
1 3
2 4
```

Powyższe dane oznaczają:

- 5 komór,
- 6 korytarzy,
- zasięg pochodni równy 2,
- wejście przez komorę numer 1.

Dla tego przykładu program znajdzie 5 szkieletów.

## Wynik programu

Po zakończeniu program wyświetla:

- liczbę komór w zasięgu pochodni,
- liczbę korytarzy ze szkieletami,
- listę tych korytarzy,
- końcową liczbę szkieletów.

Najważniejsza część wyniku znajduje się w ostatnim wierszu:

```text
LICZBA SZKIELETOW: 5
```

## Błędne dane

Program sprawdza poprawność pliku przed wykonaniem obliczeń. W przypadku
problemu wyświetla komunikat wskazujący jego przyczynę.

Program wykrywa między innymi:

- brak pliku lub brak dostępu do niego,
- pusty plik,
- nieprawidłową pierwszą linię,
- ujemną liczbę korytarzy lub zasięg pochodni,
- numer komory spoza dozwolonego zakresu,
- inną liczbę korytarzy niż zadeklarowana,
- korytarz prowadzący z komory do niej samej,
- plik zapisany w nieobsługiwanym kodowaniu.

## Zawartość projektu

- `main.py` - główny program,
- `dane.txt` - przykładowe dane,
- `run_tests.py` - uruchamianie testów,
- `testy/` - przygotowane przypadki testowe.

## Sprawdzenie programu

Do projektu dołączono pięć testów. Można je uruchomić poleceniem:

```text
python run_tests.py
```

Poprawne podsumowanie testów:

```text
Wynik: 5 PASS, 0 FAIL (lacznie 5)
```

## Informacje dodatkowe

Program obsługuje również piramidy, w których nie wszystkie komory są ze sobą
połączone. Komory, do których nie można dotrzeć od wejścia, nie są uwzględniane
w wyniku.

Obliczenia są wykonywane metodą BFS. Czas działania rośnie proporcjonalnie do
liczby komór i korytarzy, dlatego program może sprawnie obsługiwać również
większe zestawy danych.
