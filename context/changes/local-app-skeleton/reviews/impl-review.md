<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: Lokalny szkielet aplikacji

- **Plan**: context/changes/local-app-skeleton/plan.md
- **Scope**: Full plan
- **Reviewed phases**: 1, 2, 3
- **Date**: 2026-12-31
- **Verdict**: NEEDS ATTENTION
- **Findings**: 0 critical, 3 warnings, 6 observations

## Verdicts

| Dimension | Verdict |
|-----------|---------|
| Plan Adherence | WARNING |
| Scope Discipline | WARNING |
| Safety & Quality | WARNING |
| Architecture | PASS |
| Pattern Consistency | PASS |
| Success Criteria | PASS |

## Evidence

- Wszystkie kryteria automatyczne faz 1–3 przechodzą: 139 testów, `ruff`, `mypy`, reguły `.gitignore`, brak odwołań do `old_ver`.
- Prawdziwy wzorzec daje 50 pozycji i 7 kont, a plik pozostaje bez zmian.
- Workflow dla `98d9885` zakończył się na GitHubie powodzeniem (pull request z `F01`).
- Punkty ręczne 1.7, 2.6 i 3.4 potwierdził użytkownik. W tym przeglądzie ich nie powtarzano.
- Problemy F1, F3, F4 i F5 nie występują w obecnym wzorcu: każde konto z pozycjami ma gotówkę, pod tabelą kont nie ma dalszych kont, odczyt nie wypisuje ostrzeżeń, żaden pominięty wiersz nie ma klasy innej niż „Gotówka”, a komplet nagłówków jest w każdej zakładce tylko raz. Dotyczą przyszłych eksportów.

## Findings

### F1 — Konta mogą zniknąć ze wzorca bez błędu

- **Severity**: ⚠️ WARNING
- **Impact**: 🔎 MEDIUM — real tradeoff; pause to reason through it
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/reference/xlsx.py:202
- **Detail**: Tabela kont kończy się na pierwszym wierszu bez nazwy konta i gotówki, nawet jeśli wiersz ma inne wartości, a niżej są kolejne konta. W zmyślonym arkuszu z 3 kontami skasowanie nazwy i gotówki drugiego dało „Plik nadaje się na wzorzec”, 1 konto i kod 0. Tak samo niezauważona jest spacja w nazwie: „Konto A ” i „Konto A” to dwa różne konta. Regułę końca tabeli podaje plan, więc to luka w planie, sprzeczna z Z-07.
- **Fix**: Po odczycie wymagać, żeby każde konto z pozycjami miało gotówkę, oraz zgłaszać błąd, gdy pod końcem tabeli jest jeszcze wiersz z nazwą konta i liczbą w kolumnie gotówki.
  - Strength: Wykrywa oba przypadki, także spację w nazwie konta z pozycjami. Obecny wzorzec spełnia oba warunki.
  - Tradeoff: Druga tabela z nazwami kont pod spodem i liczbami w tej samej kolumnie dałaby błąd.
  - Confidence: HIGH — warunki sprawdzono na prawdziwym pliku.
  - Blind spot: Zniknięcie ostatniego konta bez pozycji nadal byłoby widoczne tylko w liczbie kont.
- **Decision**: FIXED

### F2 — Błędne ustawienia startowe kończą się śladem błędu Pythona

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/cli.py:52
- **Detail**: `PORTFOLIO_DATA_DIR` wskazujący plik, katalog bez prawa zapisu lub nieistniejącego użytkownika (`~ktos/x`) oraz `--port 99999` dają pełny traceback zamiast komunikatu. README zachęca do użycia obu ustawień, a `check-reference` podobne błędy opisuje po polsku.
- **Fix**: Przyjmować porty tylko z zakresu 1–65535, a błędy katalogu danych zamieniać na polski komunikat na stderr i kod 1. Dodać testy.
- **Decision**: FIXED

### F3 — Polecenie `check-reference` może wypisać kwotę

- **Severity**: ⚠️ WARNING
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/reference/xlsx.py:127
- **Detail**: Gdy komórka z dużą liczbą ma format daty, `openpyxl` wypisuje ostrzeżenie z jej wartością: „Cell J3 is marked as a date but the serial value 3123456.78 is outside the limits…”. Dotyczy to także kolumn, których aplikacja nie używa. Plan i README obiecują, że polecenie nie wypisuje kwot. Tekst trafia tylko na terminal użytkownika.
- **Fix**: Wyciszyć ostrzeżenia `openpyxl` na czas odczytu pliku i dodać test. Wymagana komórka z takim błędem i tak zostanie odrzucona.
- **Decision**: FIXED

### F4 — Uszkodzony wiersz pozycji może zostać pominięty

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/reference/xlsx.py:170
- **Detail**: Wiersz z kontem, klasą „Akcje” i walutą, ale bez tickera i wszystkich czterech liczb, jest traktowany jak wiersz gotówki. Wymaga to utraty pięciu komórek naraz, więc jest mało prawdopodobne.
- **Fix**: Pomijać taki wiersz tylko wtedy, gdy klasa jest pusta albo równa „Gotówka”. Obecny wzorzec spełnia ten warunek we wszystkich 32 pominiętych wierszach.
- **Decision**: FIXED

### F5 — Powtórzone nagłówki są rozstrzygane po cichu

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/reference/xlsx.py:100
- **Detail**: Druga tabela z nagłówkami „Konto” i „Gotówka” nad właściwą zastępuje ją bez ostrzeżenia. Druga kolumna o tej samej nazwie jest ignorowana. Plan nie określa tego przypadku.
- **Fix**: Zgłaszać błąd, gdy wymagany nagłówek powtarza się w wierszu albo komplet nagłówków jest w więcej niż jednym wierszu.
- **Decision**: FIXED

### F6 — Nieskończoność i tekst „#N/A” przechodzą jako poprawne wartości

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: src/portfolio_tracker/reference/xlsx.py:70
- **Detail**: Zapisane w pliku `1E999` staje się `Decimal('Infinity')`, a `compare` kończy się potem wyjątkiem. Błąd zapisany jako zwykły tekst „#N/A” jest przyjmowany jako ticker. Prawdziwe komórki z błędem są odrzucane poprawnie.
- **Fix**: Odrzucać liczby nieskończone i teksty równe kodom błędów arkusza, z adresem komórki.
- **Decision**: FIXED

### F7 — Ochrona prywatnych plików ma luki przed powstaniem bazy

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Safety & Quality
- **Location**: .gitignore (sekcja „data stuff”), src/portfolio_tracker/cli.py:54
- **Detail**: Git nie ignoruje między innymi `x.DB`, `x.db.bak`, `x.xlsx.bak`, `x.csv.gz`, `x.tsv`, `x.xlsb` i `x.fods`, jeśli leżą poza `data/`. Katalog danych powstaje z domyślnymi prawami (tutaj 775), więc mogą go czytać inne konta na komputerze. Plan tego nie obiecywał, więc to nie jest odstępstwo.
- **Fix**: Dopisać do `.gitignore` brakujące wzorce i tworzyć katalog danych z prawami 700, najlepiej przed S-01.
- **Decision**: FIXED (istniejący `data/` zachowuje dotychczasowe prawa)

### F8 — Dwa celowe odstępstwa od planu nie są zapisane

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Plan Adherence
- **Location**: context/changes/local-app-skeleton/change.md
- **Detail**: Plan mówi, że wiersz bez tickera nie jest pozycją, a tabela kont kończy się na pierwszym pustym koncie. Kod jest ostrzejszy: gdy taki wiersz ma liczby, zgłasza błąd. To zgodne z Z-07, opisane w komentarzach i pokryte testami, ale nieopisane w planie ani w `change.md`.
- **Fix**: Dopisać oba odstępstwa do notatek w `change.md`. Kodu nie zmieniać.
- **Decision**: FIXED (razem z zaostrzeniami z F1 i F4–F6)

### F9 — CHANGELOG podaje inną wersję niż pakiet

- **Severity**: 👁 OBSERVATION
- **Impact**: 🏃 LOW — quick decision; fix is obvious and narrowly scoped
- **Dimension**: Scope Discipline
- **Location**: CHANGELOG.md:12
- **Detail**: Plik doszedł poza planem, co jest nieszkodliwe. Podaje wersję 0.0.1, a `pyproject.toml` 0.1.0. Są też literówki: „sceleton of aplication”.
- **Fix**: Ujednolicić wersję i poprawić wpis na „Technical skeleton of the application”.
- **Decision**: FIXED (wersję poprawił użytkownik)

## Notes

- Nie zgłoszono jako problemu: pojedyncza wartość w ostatnim możliwym wierszu arkusza (1 048 576) wydłuża odczyt do około 33 s i zajmuje około 5,6 GB pamięci. W eksporcie z Google Sheets to mało prawdopodobne, a 3000 zwykłych wierszy czyta się poniżej sekundy.
- Do S-01: kontrola nagłówka `Host` nie chroni przed formularzem wysłanym z obcej strony na 127.0.0.1. Dziś jest tylko `GET /`, ale pierwszy zapis danych będzie wymagał sprawdzania `Origin` albo tokenu CSRF.
