import os
import re
import sys
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS_DIR = os.path.join(HERE, "testy")
MAIN_PY = os.path.join(HERE, "main.py")

SKELETON_LINE = re.compile(r"LICZBA SZKIELETOW:\s*(\d+)")


def find_test_pairs():
    pairs = []
    for name in sorted(os.listdir(TESTS_DIR)):
        if name.endswith("_oczekiwane.txt"):
            continue
        if not name.endswith(".txt"):
            continue
        base = name[:-4]
        expected = os.path.join(TESTS_DIR, base + "_oczekiwane.txt")
        if not os.path.isfile(expected):
            print("OSTRZEZENIE: brak pliku oczekiwanego dla testu '{0}'".format(name))
            continue
        pairs.append((os.path.join(TESTS_DIR, name), expected))
    return pairs


def read_expected(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        text = f.read().strip()
    first_token = text.split()[0] if text else ""
    return int(first_token)


def run_main_on(test_file):
    result = subprocess.run(
        [sys.executable, MAIN_PY, test_file],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout, result.stderr, result.returncode


def extract_skeleton_count(stdout):
    m = SKELETON_LINE.search(stdout)
    if not m:
        return None
    return int(m.group(1))


def main():
    if not os.path.isfile(MAIN_PY):
        print("BLAD: nie znaleziono '{0}'.".format(MAIN_PY))
        sys.exit(2)
    if not os.path.isdir(TESTS_DIR):
        print("BLAD: nie znaleziono katalogu '{0}'.".format(TESTS_DIR))
        sys.exit(2)

    pairs = find_test_pairs()
    if not pairs:
        print("BLAD: brak plikow testowych w '{0}'.".format(TESTS_DIR))
        sys.exit(2)

    print("=" * 60)
    print("Uruchamiam {0} test(y/ow)...".format(len(pairs)))
    print("=" * 60)

    passed = 0
    failed = 0
    for test_file, expected_file in pairs:
        name = os.path.basename(test_file)
        expected = read_expected(expected_file)
        stdout, stderr, rc = run_main_on(test_file)
        actual = extract_skeleton_count(stdout)

        if rc != 0:
            print("[FAIL] {0}: program zakonczyl sie kodem {1}".format(name, rc))
            if stderr.strip():
                print("       stderr: {0}".format(stderr.strip()))
            failed += 1
            continue

        if actual is None:
            print("[FAIL] {0}: nie znaleziono linii 'LICZBA SZKIELETOW: ...' w stdout".format(name))
            failed += 1
            continue

        if actual == expected:
            print("[PASS] {0}: szkieletow = {1}".format(name, actual))
            passed += 1
        else:
            print(
                "[FAIL] {0}: oczekiwano {1}, otrzymano {2}".format(
                    name, expected, actual
                )
            )
            failed += 1

    print("=" * 60)
    print("Wynik: {0} PASS, {1} FAIL (lacznie {2})".format(passed, failed, passed + failed))
    print("=" * 60)
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
