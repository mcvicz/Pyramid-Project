# -*- coding: utf-8 -*-
# Projekt: Piramida ze szkieletami (zadanie z algorytmow grafowych).
#
# Tresc skrocona:
#   Piramida = graf nieskierowany. Wierzcholek = komora, krawedz = korytarz.
#   Wchodzimy do komory wejsciowej s. Pochodnia ma zasieg P komor liczony
#   po liczbie krawedzi (BFS-distance). Korytarz jest "w zasiegu pochodni"
#   wtedy i tylko wtedy, gdy oba jego konce maja odleglosc <= P od s.
#   W kazdym takim korytarzu lezy dokladnie jeden szkielet.
#   Zadanie: policzyc szkielety.
#
# Algorytm: BFS z s z ograniczeniem glebokosci P, potem jedno przejscie
# po liscie krawedzi i zliczenie tych, dla ktorych dist[u]<=P i dist[v]<=P.
# Zlozonosc: O(N + M).

import sys
from collections import deque


# -----------------------------------------------------------------------------
# Walidacja i wczytywanie
# -----------------------------------------------------------------------------

def parse_input(text):
    """Parsuje zawartosc pliku wejsciowego.

    Format:
        N M P s
        u1 v1
        ...
        uM vM

    Zwraca krotke (N, M, P, s, edges), gdzie edges to lista par (u, v).
    W razie bledu danych podnosi ValueError z czytelnym opisem po polsku.
    """
    # Rozbijamy na linie i usuwamy puste oraz komentarze (#).
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)

    if not lines:
        raise ValueError("Plik wejsciowy jest pusty.")

    # Pierwsza linia: cztery liczby calkowite N M P s.
    header_parts = lines[0].split()
    if len(header_parts) != 4:
        raise ValueError(
            "Pierwsza linia musi zawierac dokladnie 4 liczby: N M P s "
            "(otrzymano {0}).".format(len(header_parts))
        )

    try:
        N = int(header_parts[0])
        M = int(header_parts[1])
        P = int(header_parts[2])
        s = int(header_parts[3])
    except ValueError:
        raise ValueError("Liczby w pierwszej linii musza byc calkowite (N M P s).")

    # Zakresy podstawowe.
    if N < 1:
        raise ValueError("Liczba komor N musi byc dodatnia (otrzymano {0}).".format(N))
    if M < 0:
        raise ValueError("Liczba korytarzy M nie moze byc ujemna (otrzymano {0}).".format(M))
    if P < 0:
        raise ValueError("Zasieg pochodni P nie moze byc ujemny (otrzymano {0}).".format(P))
    if not (1 <= s <= N):
        raise ValueError(
            "Numer komory wejsciowej s={0} jest poza zakresem 1..N (N={1}).".format(s, N)
        )

    # Sprawdzamy ile linii z krawedziami faktycznie jest.
    edge_lines = lines[1:]
    if len(edge_lines) != M:
        raise ValueError(
            "Liczba linii z korytarzami ({0}) nie zgadza sie z deklarowanym M={1}.".format(
                len(edge_lines), M
            )
        )

    edges = []
    for i, line in enumerate(edge_lines, start=1):
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(
                "Linia korytarza nr {0}: oczekiwano 2 liczb, otrzymano {1} ('{2}').".format(
                    i, len(parts), line
                )
            )
        try:
            u = int(parts[0])
            v = int(parts[1])
        except ValueError:
            raise ValueError(
                "Linia korytarza nr {0}: numery komor musza byc calkowite ('{1}').".format(
                    i, line
                )
            )
        if not (1 <= u <= N) or not (1 <= v <= N):
            raise ValueError(
                "Linia korytarza nr {0}: numery komor {1},{2} poza zakresem 1..{3}.".format(
                    i, u, v, N
                )
            )
        if u == v:
            # Petla wlasna - zgodnie z trescia odrzucamy.
            raise ValueError(
                "Linia korytarza nr {0}: petla wlasna ({1}-{1}) nie jest dozwolona.".format(
                    i, u
                )
            )
        edges.append((u, v))

    return N, M, P, s, edges


# -----------------------------------------------------------------------------
# Algorytm: BFS z ograniczeniem glebokosci P
# -----------------------------------------------------------------------------

def build_adjacency(N, edges):
    """Buduje liste sasiedztwa (1-indeksowana). Multigraf - duplikaty zostaja."""
    adj = [[] for _ in range(N + 1)]
    for (u, v) in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def bfs_with_limit(adj, source, P, N):
    """BFS z wierzcholka source. Zwraca tablice dist dlugosci N+1.
    dist[i] = liczba krawedzi z source do i, lub -1 jezeli nieosiagalny
    w ramach BFS-a (tutaj BFS chodzi po calym dostepnym grafie, a limit P
    stosujemy pozniej; alternatywnie mozna przerwac, ale roznica jest
    czysto kosmetyczna - na potrzeby zliczania krawedzi nie ma znaczenia).
    """
    dist = [-1] * (N + 1)
    dist[source] = 0
    queue = deque([source])
    while queue:
        u = queue.popleft()
        # Optymalizacja: jezeli dist[u] osiagnal P, sasiedzi i tak nie zmiesza
        # sie w zasiegu pochodni - mozemy nie wkladac ich do kolejki.
        if dist[u] >= P:
            continue
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def count_skeletons(dist, edges, P):
    """Liczy korytarze, w ktorych oba konce maja BFS-distance <= P.
    Zwraca krotke (liczba_szkieletow, lista_korytarzy_w_zasiegu).
    Korytarze sa zwracane w kolejnosci wejscia (z zachowaniem duplikatow).
    """
    in_range = []
    for (u, v) in edges:
        du = dist[u]
        dv = dist[v]
        if du != -1 and dv != -1 and du <= P and dv <= P:
            in_range.append((u, v))
    return len(in_range), in_range


def count_chambers_in_range(dist, P):
    """Liczy komory osiagalne z s w odleglosci <= P."""
    return sum(1 for d in dist[1:] if d != -1 and d <= P)


# -----------------------------------------------------------------------------
# Wejscie / wyjscie
# -----------------------------------------------------------------------------

def read_file_utf8(path):
    """Wczytuje plik tekstowy w kodowaniu UTF-8 (z obsluga BOM)."""
    with open(path, "r", encoding="utf-8-sig") as f:
        return f.read()


def get_input_path():
    """Pobiera sciezke z argumentu CLI lub - jezeli brak - pyta interaktywnie."""
    if len(sys.argv) >= 2:
        return sys.argv[1]
    # Jezeli ktos kliknal exe dwukrotnie - dajemy szanse podac sciezke.
    try:
        path = input("Podaj sciezke do pliku z danymi: ").strip()
    except EOFError:
        path = ""
    if not path:
        raise ValueError("Nie podano sciezki do pliku wejsciowego.")
    # Usuwamy ewentualne otaczajace cudzyslowy (Windows kopiuje sciezki w "...").
    if len(path) >= 2 and path[0] == '"' and path[-1] == '"':
        path = path[1:-1]
    return path


def print_report(N, M, P, s, dist, count, in_range_edges):
    """Wypisuje wynik w przyjaznej, polskiej formie."""
    chambers_in_range = count_chambers_in_range(dist, P)
    print("=" * 60)
    print("PIRAMIDA - raport ze szkieletow w korytarzach")
    print("=" * 60)
    print("Komor (N):              {0}".format(N))
    print("Korytarzy (M):          {0}".format(M))
    print("Zasieg pochodni (P):    {0}".format(P))
    print("Komora wejsciowa (s):   {0}".format(s))
    print("-" * 60)
    print("Komor w zasiegu pochodni: {0}".format(chambers_in_range))
    print("Korytarze ze szkieletami (oba konce w zasiegu): {0}".format(count))
    if in_range_edges:
        print("Lista korytarzy ze szkieletami:")
        for (u, v) in in_range_edges:
            print("  {0} -- {1}".format(u, v))
    print("=" * 60)
    # Glowna odpowiedz - wypisana takze osobno, dla latwego parsowania w testach.
    print("LICZBA SZKIELETOW: {0}".format(count))


# -----------------------------------------------------------------------------
# Glowna procedura
# -----------------------------------------------------------------------------

def run(path):
    """Wczytuje plik, waliduje, liczy i wypisuje wynik."""
    text = read_file_utf8(path)
    N, M, P, s, edges = parse_input(text)
    adj = build_adjacency(N, edges)
    dist = bfs_with_limit(adj, s, P, N)
    count, in_range_edges = count_skeletons(dist, edges, P)
    print_report(N, M, P, s, dist, count, in_range_edges)
    return count


def main():
    try:
        path = get_input_path()
    except ValueError as e:
        print("BLAD: {0}".format(e), file=sys.stderr)
        sys.exit(2)

    try:
        run(path)
    except FileNotFoundError:
        print("BLAD: Nie znaleziono pliku '{0}'.".format(path), file=sys.stderr)
        sys.exit(2)
    except PermissionError:
        print("BLAD: Brak uprawnien do odczytu pliku '{0}'.".format(path), file=sys.stderr)
        sys.exit(2)
    except UnicodeDecodeError:
        print(
            "BLAD: Plik '{0}' nie jest poprawnym tekstem UTF-8.".format(path),
            file=sys.stderr,
        )
        sys.exit(2)
    except ValueError as e:
        print("BLAD danych wejsciowych: {0}".format(e), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
