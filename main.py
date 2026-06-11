import sys
from collections import deque


def parse_input(text):
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)

    if not lines:
        raise ValueError("Plik wejsciowy jest pusty.")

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
            raise ValueError(
                "Linia korytarza nr {0}: petla wlasna ({1}-{1}) nie jest dozwolona.".format(
                    i, u
                )
            )
        edges.append((u, v))

    return N, M, P, s, edges


def build_adjacency(N, edges):
    adj = [[] for _ in range(N + 1)]
    for (u, v) in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def bfs_with_limit(adj, source, P, N):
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
    return dist


def count_skeletons(dist, edges, P):
    in_range = []
    for (u, v) in edges:
        du = dist[u]
        dv = dist[v]
        if du != -1 and dv != -1 and du <= P and dv <= P:
            in_range.append((u, v))
    return len(in_range), in_range


def count_chambers_in_range(dist, P):
    return sum(1 for d in dist[1:] if d != -1 and d <= P)


def read_file_utf8(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return f.read()


def get_input_path():
    try:
        path = input("Podaj sciezke do pliku z danymi: ").strip()
    except EOFError:
        path = ""
    if not path:
        raise ValueError("Nie podano sciezki do pliku wejsciowego.")
    if len(path) >= 2 and path[0] == '"' and path[-1] == '"':
        path = path[1:-1]
    return path


def print_report(N, M, P, s, dist, count, in_range_edges):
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
    print("LICZBA SZKIELETOW: {0}".format(count))


def run(path):
    text = read_file_utf8(path)
    N, M, P, s, edges = parse_input(text)
    adj = build_adjacency(N, edges)
    dist = bfs_with_limit(adj, s, P, N)
    count, in_range_edges = count_skeletons(dist, edges, P)
    print_report(N, M, P, s, dist, count, in_range_edges)
    return count


def process_file(path):
    try:
        run(path)
        return 0
    except FileNotFoundError:
        print("BLAD: Nie znaleziono pliku '{0}'.".format(path), file=sys.stderr)
    except PermissionError:
        print("BLAD: Brak uprawnien do odczytu pliku '{0}'.".format(path), file=sys.stderr)
    except UnicodeDecodeError:
        print(
            "BLAD: Plik '{0}' nie jest poprawnym tekstem UTF-8.".format(path),
            file=sys.stderr,
        )
    except ValueError as e:
        print("BLAD danych wejsciowych: {0}".format(e), file=sys.stderr)
    return 2


def interactive_menu():
    while True:
        print("\n" + "=" * 60)
        print("PIRAMIDA ZE SZKIELETAMI")
        print("=" * 60)
        print("1. Wczytaj dane")
        print("2. Wyjdz")

        try:
            choice = input("Wybierz opcje [1-2]: ").strip()
        except EOFError:
            choice = "2"

        if choice == "1":
            try:
                path = get_input_path()
            except ValueError as e:
                print("BLAD: {0}".format(e), file=sys.stderr)
                continue
            process_file(path)
        elif choice == "2":
            print("Koniec programu.")
            return
        else:
            print("Nieprawidlowa opcja. Wybierz 1 lub 2.")


def main():
    if len(sys.argv) >= 2:
        sys.exit(process_file(sys.argv[1]))
    interactive_menu()


if __name__ == "__main__":
    main()
