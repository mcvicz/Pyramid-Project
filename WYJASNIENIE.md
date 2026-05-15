# Piramida ze szkieletami — wyjaśnienie projektu

Dokument dla zespołu: co rozwiązujemy, dlaczego tak, i co dokładnie robi kod.
Pomyślany do czytania od początku do końca, sekcja po sekcji. Sekcje 1–4
opisują problem i algorytm, 5–9 (osobny commit) — przykład, edge cases,
instrukcję obsługi, FAQ i słownik.

---

## 1. Treść zadania własnymi słowami

Mamy podziemną piramidę. W środku są **komory** (pomieszczenia) i **korytarze**
(przejścia łączące komory). Wchodzimy do jednej, z góry wskazanej komory —
nazwijmy ją *komorą wejściową*. Idziemy z **pochodnią**, która ma ograniczony
zasięg: docieramy tylko do tych komór, do których da się dojść przez co najwyżej
**P** korytarzy. W każdym korytarzu, do którego sięga światło pochodni, leży
**jeden szkielet**. Zadanie: policzyć szkielety.

### Tłumaczenie na język grafów

| W fabule         | W grafie                                                    |
|------------------|-------------------------------------------------------------|
| komora           | wierzchołek                                                 |
| korytarz         | krawędź (nieskierowana)                                     |
| piramida         | graf nieskierowany G = (V, E), \|V\| = N, \|E\| = M         |
| komora wejściowa | wyróżniony wierzchołek startowy *s*                         |
| zasięg pochodni  | ograniczenie odległości P (liczone w liczbie krawędzi)      |
| szkielet         | „znacznik” na krawędzi spełniającej warunek zasięgu         |

Graf jest **nieskierowany** (korytarzem da się iść w obie strony) i **nieważony**
(każdy korytarz „kosztuje” tyle samo — jeden krok). Odległość między komorami
to po prostu liczba korytarzy w najkrótszej trasie między nimi.

### Co znaczy „korytarz w zasięgu pochodni”

To kluczowa decyzja interpretacyjna. Wybraliśmy wariant:

> Korytarz (u, v) jest w zasięgu pochodni ⟺ **oba** jego końce są w odległości ≤ P
> od komory wejściowej.

Dlaczego nie „przynajmniej jeden koniec w zasięgu”? Bo pochodnia oświetla
**całą trasę**, którą faktycznie przejdziemy — żeby dojść do drugiego końca
korytarza i tam zobaczyć szkielet, musimy się tam dało dojść z pochodnią
w ręku, czyli ten drugi koniec też musi być w zasięgu. Wariant „jeden koniec
wystarczy” oznaczałby, że widzimy szkielet w korytarzu prowadzącym donikąd
(do komory, do której nie da się dotrzeć) — niezgodne z intuicją wędrówki
z pochodnią.

Dodatkowy argument: wariant „oba końce” jest symetryczny względem krawędzi
(nie zależy od tego, który koniec nazwiemy „u”, a który „v”) i daje sensowny
wynik także dla grafów niespójnych — krawędzie poza składową komory wejściowej
po prostu się nie liczą.

---

## 2. Algorytm krok po kroku

### Dlaczego BFS

W grafie **nieważonym** odległość między dwoma wierzchołkami to liczba krawędzi
na najkrótszej ścieżce. **BFS (przeszukiwanie wszerz)** odwiedza wierzchołki
warstwami: najpierw wszystkie w odległości 0 (tylko sam start), potem wszystkie
w odległości 1, potem w odległości 2 itd. Z tego powodu **BFS naturalnie liczy
najkrótsze odległości w grafie nieważonym** — w momencie, w którym wkładamy
wierzchołek do kolejki, znamy już jego ostateczną odległość od startu.

Porównanie z innymi algorytmami, których **świadomie nie używamy**:

- **DFS (przeszukiwanie w głąb)** — odwiedza wierzchołki schodząc jak najgłębiej
  zanim zacznie cofać. Też przejdzie cały graf, ale nie liczy najkrótszych
  odległości: pierwsza droga, którą znajdzie do wierzchołka, najczęściej nie
  jest najkrótsza. Dla naszego zadania bezużyteczny (chyba że doliczalibyśmy
  odległości jakoś inaczej, co byłoby okrężną drogą).
- **Dijkstra** — najkrótsze ścieżki w grafie z **wagami nieujemnymi**. To
  uogólnienie BFS-a; dla grafu nieważonego BFS daje to samo szybciej i prościej
  (Dijkstra wymaga kolejki priorytetowej i ma złożoność O((N+M) log N)
  vs O(N+M) dla BFS-a).
- **Bellman-Ford** — najkrótsze ścieżki z **ujemnymi wagami**. Nasze krawędzie
  nie mają wag, a tym bardziej ujemnych. Złożoność O(N·M) — dużo wolniej.
- **Prim / Kruskal** — minimalne drzewa rozpinające. To zupełnie inny problem
  (rozpinanie grafu „najtańszym” drzewem), nie ma nic wspólnego z liczeniem
  odległości od jednego wierzchołka.

Wniosek: BFS to najprostsze i najszybsze narzędzie do tego, co potrzebujemy.

### Algorytm w 5 krokach

```
1. Wczytaj plik: N, M, P, s oraz listę M par (u, v).
2. Zbuduj listę sąsiedztwa adj[1..N] — dla każdego wierzchołka
   trzymaj listę jego sąsiadów.
3. BFS z s z ograniczeniem głębokości P:
     dist[s] = 0
     kolejka = [s]
     dopóki kolejka niepusta:
         u = kolejka.popleft()
         jeżeli dist[u] >= P:
             pomiń (nie wkładaj sąsiadów — i tak będą poza zasięgiem)
         w przeciwnym razie:
             dla każdego v z adj[u]:
                 jeżeli dist[v] jest jeszcze nieznane:
                     dist[v] = dist[u] + 1
                     kolejka.push(v)
4. Przejdź po liście M krawędzi i zlicz te, dla których
   zarówno dist[u], jak i dist[v] są zdefiniowane i ≤ P.
5. Wypisz: liczbę szkieletów, liczbę komór w zasięgu i listę
   korytarzy ze szkieletami.
```

### Dlaczego to działa — intuicja

BFS gwarantuje, że `dist[v]` to **najkrótsza** odległość z `s` do `v`
(w liczbie krawędzi). Komora `v` jest „w zasięgu pochodni” ⟺ `dist[v] ≤ P`.
Korytarz (u, v) ma szkielet ⟺ oba jego końce są w zasięgu, czyli
`dist[u] ≤ P AND dist[v] ≤ P`. Przechodzimy po liście wszystkich krawędzi
(w kolejności wczytania, **z duplikatami** — bo multigraf liczy się dwa razy)
i sprawdzamy warunek. To wszystko.

Optymalizacja w kroku 3 (`if dist[u] >= P: pomiń sąsiadów`) jest bezpieczna,
bo gdyby sąsiad `v` miał `dist[v] < dist[u]+1 = P+1`, to byłby już
odkryty wcześniej przez krótszą ścieżkę. Nowo odkrywany sąsiad miałby
`dist[v] = P+1 > P` — i tak poza zasięgiem. Możemy go więc nie wkładać
do kolejki bez wpływu na wynik. Daje to mniej pracy przy dużym P, ale
złożoność asymptotyczna jest ta sama.

---

## 3. Złożoność obliczeniowa

### Czas: O(N + M)

Skąd to się bierze:

- **Budowa listy sąsiedztwa**: jedno przejście po M krawędziach, każda
  wstawiana do dwóch list (bo graf nieskierowany). Koszt: O(M). Plus
  alokacja N+1 pustych list — O(N).
- **BFS**: każdy wierzchołek wkładany do kolejki **co najwyżej raz**
  (warunek `if dist[v] == -1` blokuje powtórki). Wyciągamy go raz i
  iterujemy po jego sąsiadach. Suma długości wszystkich list sąsiedztwa
  to 2M (każda krawędź wpada do dwóch list). Czyli łącznie O(N + M)
  operacji w BFS-ie.
- **Zliczanie krawędzi**: jedno przejście po liście M par, każde sprawdzenie
  to dwa odczyty z tablicy `dist` i porównanie. O(M).

Razem: **O(N + M)** — czyli liniowo względem rozmiaru wejścia. To
optymalne, bo żeby w ogóle wczytać graf, musimy przeczytać wszystkie
N+M liczb. Szybciej nie da się — dolna granica O(N+M) wynika z samej
konieczności obejrzenia wejścia.

### Pamięć: O(N + M)

- Tablica `dist` rozmiaru N+1 → O(N).
- Lista sąsiedztwa — łączny rozmiar wszystkich list to 2M → O(M).
- Lista wczytanych krawędzi (trzymamy ją do końca, żeby móc je
  ponownie przejrzeć w kroku 4) → O(M).
- Kolejka BFS — w najgorszym razie mieści wszystkie wierzchołki → O(N).

Razem: **O(N + M)**. Też optymalne — sam graf zajmuje O(N+M), więc
mniej pamięci niż samo wejście użyć się nie da.

### Czy da się szybciej

Nie. Aby policzyć cokolwiek o grafie, musimy go najpierw wczytać —
a to już O(N+M). Algorytm działa w tym samym czasie, w którym graf
jest wczytywany, więc nie ma żadnego marnotrawstwa.

---

## 4. Spacer po `main.py`

Plik `main.py` jest podzielony na cztery sekcje: walidacja/parsowanie,
algorytm, I/O, główna procedura. Funkcje są krótkie i każda ma jedną
odpowiedzialność.

### `parse_input(text) -> (N, M, P, s, edges)`

**Co robi.** Zamienia zawartość pliku (jako tekst) na strukturę danych
gotową do dalszej obróbki. Po drodze waliduje wszystko, co może być
nie tak.

**Argumenty / zwracana wartość.** Wejście: jeden łańcuch znaków (zawartość
całego pliku). Wyjście: krotka `(N, M, P, s, edges)`, gdzie `edges` to
lista par liczb całkowitych. W razie błędu rzuca `ValueError` z czytelnym
komunikatem po polsku.

**Jak działa w środku.** Najpierw rozbija tekst na linie, wyrzuca puste
i komentarze (`#`). Pierwsza linia → 4 liczby (N, M, P, s); sprawdza
zakresy (N ≥ 1, M ≥ 0, P ≥ 0, 1 ≤ s ≤ N). Potem przechodzi po pozostałych
liniach jako po krawędziach, sprawdzając: dokładnie 2 liczby w linii,
oba numery w 1..N, **brak pętli własnej** (u ≠ v). Liczba linii krawędzi
musi się zgadzać z zadeklarowanym M.

**Dlaczego tak.** Cała walidacja jest tutaj, w jednym miejscu — reszta
kodu może zakładać, że dane są poprawne i nie musi się martwić o błędy.
Komunikaty błędu zawierają numer linii, na której coś nie gra, żeby
użytkownik wiedział, gdzie szukać problemu.

### `build_adjacency(N, edges) -> adj`

**Co robi.** Buduje listę sąsiedztwa: tablicę N+1 list, gdzie `adj[u]`
to lista wierzchołków połączonych z `u`.

**Jak działa.** Dla każdej krawędzi (u, v) dodaje `v` do `adj[u]` **i**
`u` do `adj[v]` — bo graf jest nieskierowany. Duplikaty (multigraf) są
zachowane: jeżeli (u, v) pojawia się dwa razy, to `v` wpadnie do `adj[u]`
dwa razy. Ma to znaczenie tylko gdyby chodzić po sąsiadach — BFS i tak
sprawdza `if dist[v] == -1`, więc duplikat sąsiada nie spowoduje
podwójnego odwiedzenia.

**Dlaczego lista sąsiedztwa, a nie macierz.** Macierz sąsiedztwa zajmuje
O(N²) pamięci niezależnie od liczby krawędzi i wymaga O(N) na znalezienie
sąsiadów jednego wierzchołka. Lista sąsiedztwa zajmuje O(N+M) i pozwala
przejść po sąsiadach w czasie proporcjonalnym do ich liczby. Dla rzadkich
grafów (M ≪ N²) — czyli typowo — lista jest dramatycznie lepsza.

**Dlaczego indeksowanie od 1.** Komory są ponumerowane 1..N w pliku
wejściowym. Robimy tablicę rozmiaru N+1 i ignorujemy `adj[0]` — to drobny
narzut pamięciowy w zamian za czytelność (nie musimy nigdzie odejmować 1).

### `bfs_with_limit(adj, source, P, N) -> dist`

**Co robi.** Standardowy BFS z `source`, z odcięciem rozszerzania
sąsiadów dla wierzchołków w odległości P.

**Argumenty.** `adj` — lista sąsiedztwa, `source` — start (czyli `s`),
`P` — zasięg pochodni, `N` — liczba wierzchołków. Zwraca tablicę `dist`
długości N+1: `dist[v]` to najkrótsza odległość z `source` do `v` lub `-1`
jeżeli niedostępny w ramach poszukiwania.

**Jak działa.**

```python
dist = [-1] * (N + 1)
dist[source] = 0
queue = deque([source])
while queue:
    u = queue.popleft()
    if dist[u] >= P:
        continue
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            queue.append(v)
```

Standardowy szkielet BFS z dwiema modyfikacjami: (1) używamy
`dist[v] == -1` zamiast osobnego zbioru „odwiedzone” (jedna tablica robi
dwie rzeczy: zapamiętuje odległość i działa jako znacznik odwiedzin);
(2) gdy `dist[u] >= P`, nie wkładamy sąsiadów do kolejki, bo i tak
byłyby poza zasięgiem.

**Dlaczego `deque`, a nie zwykła lista.** Lista Pythona obsługuje
`append()` w O(1), ale `pop(0)` (usuwanie z początku) w O(N), bo
przesuwa wszystkie elementy. `collections.deque` ma obie operacje
w O(1) — odpowiednia struktura na kolejkę FIFO. Bez tego BFS robi się
nagle O(N²).

**Dlaczego tablica `dist` zamiast słownika.** Wierzchołki to liczby
całkowite 1..N — tablica daje dostęp O(1) z minimalnym narzutem.
Słownik byłby zbędną komplikacją i pochłaniał więcej pamięci na
hashowanie kluczy.

### `count_skeletons(dist, edges, P) -> (count, in_range_edges)`

**Co robi.** Przechodzi po liście krawędzi i wybiera te, w których oba
końce są w zasięgu pochodni (`dist[u] ≠ -1 AND dist[u] ≤ P AND` to samo
dla `v`). Zwraca liczbę takich krawędzi i ich listę.

**Dlaczego sprawdzamy `dist != -1`.** Bo `-1` oznacza wierzchołek
nieosiągalny z `s` (np. inna składowa grafu w niespójnym grafie albo
wierzchołek odcięty przez optymalizację `dist[u] >= P`). Sprawdzenie
`-1 ≤ P` byłoby prawdziwe dla każdego nieujemnego P i błędnie zaliczyło
takie krawędzie.

**Multigraf.** Lista `edges` zawiera duplikaty (gdy plik wejściowy ma
dwie identyczne linie). Iterujemy po niej w pętli — duplikaty są zliczane
osobno, zgodnie z treścią zadania („dwa korytarze między tymi samymi
komorami = dwa szkielety”).

### `count_chambers_in_range(dist, P) -> int`

**Co robi.** Zlicza wierzchołki z `dist ≠ -1 AND dist ≤ P` — czyli
komory faktycznie oświetlone pochodnią. Używane tylko do raportu na
stdout (dodatkowa informacja dla użytkownika).

### `read_file_utf8(path), get_input_path(), print_report(...)`

**Pomocnicze do I/O.** `read_file_utf8` otwiera plik z kodowaniem
`utf-8-sig` (toleruje BOM-a, którego Windows lubi wstawiać).
`get_input_path` bierze argument z `sys.argv[1]` albo pyta o ścieżkę
przez `input()` — drugi wariant jest dla osoby, która kliknie `.exe`
dwukrotnie i nie ma terminala. Obsługuje też ścieżki w cudzysłowach
(bo skopiowanie ścieżki z Eksploratora Windows daje `"C:\..."`).
`print_report` formatuje wynik po polsku i zawsze kończy linią
`LICZBA SZKIELETOW: N` — tę linię parsuje skrypt testowy.

### `run(path)` i `main()`

**`run`** to „funkcja biznesowa” — łączy wszystkie etapy: wczytaj → parsuj
→ zbuduj graf → BFS → policz → wypisz. Wywoływana jest z `main()`,
ale dzięki temu, że jest osobno, dałoby się ją łatwo zaimportować
i wywołać z innego skryptu (gdybyśmy chcieli np. testy jednostkowe).

**`main`** to wejście CLI: pobiera ścieżkę, łapie wszystkie spodziewane
wyjątki (`FileNotFoundError`, `PermissionError`, `UnicodeDecodeError`,
`ValueError`) i zamienia je na komunikaty na `stderr` plus kod wyjścia 2.
Krytyczna zasada: **żadnego crasha z tracebackiem** — wszystkie
przewidywalne błędy mają czytelny komunikat po polsku.

---

*Sekcje 5–9 (przykład krok po kroku na test1_maly, edge cases, instrukcja
obsługi, FAQ, słownik pojęć) — w następnej części.*
