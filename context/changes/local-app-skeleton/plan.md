# Lokalny szkielet aplikacji Implementation Plan

## Overview

Powstaje pusta aplikacja uruchamiana lokalnie jednym poleceniem, rozszerzona ochrona prywatnych plików w `.gitignore` oraz odczyt wartości wzorcowych z arkusza razem z funkcją, która porówna z nimi wyniki aplikacji. To element F-01 roadmapy i warunek startu S-01.

## Current State Analysis

- Repozytorium nie zawiera kodu. Są `uv` 0.14.0, Python 3.14.4 i puste `.venv`. Plik `README.md` jest pusty.
- Stos jest zatwierdzony: FastAPI, Jinja2, `uv`, GitHub Actions tylko do kontroli kodu i testów na zmyślonych danych (`context/foundation/tech-stack.md`).
- `.gitignore:226-227` ignoruje tylko katalogi `old_ver/` i `data/`. Baza, arkusz albo csv zapisane gdzie indziej weszłyby do commita. W historii gita nie ma plików z danymi.
- Wzorzec leży w `old_ver/Portfolio_tracker_form 2.1.xlsx` (wersja z 2026-12-30 14:56). Sprawdzono go przy planowaniu:
  - 50 z 50 pozycji i gotówka 7 z 7 kont zgadzają się z transakcjami;
  - trzy kwoty, które research opisuje jako tekst (`M300`, `M311`, `M313`), są już liczbami;
  - zakładki `Portfolio` i `Dashboard` oraz wycena obligacji nie mają błędnych komórek.
- Wersja ods nie nadaje się na wzorzec: w `Dashboard` ma błędy zamiast gotówki, wpłat netto i wartości kont.

## Desired End State

- `uv run portfolio-tracker` uruchamia stronę pod `http://127.0.0.1:8101`, niedostępną z innych urządzeń.
- Git ignoruje bazy, arkusze, csv i pdf w każdym katalogu.
- `uv run portfolio-tracker check-reference <plik.xlsx>` mówi, czy plik nadaje się na wzorzec. Dla obecnego xlsx podaje 50 pozycji i 7 kont, a dla uszkodzonego pliku kończy się błędem ze wskazaniem komórki.
- Funkcja porównująca przyjmuje dwa stany portfela i zwraca listę różnic. S-01 poda jej wynik własnych obliczeń.
- Kontrola kodu i testy przechodzą lokalnie i w GitHub Actions bez prawdziwych danych.

### Key Discoveries:

- Zwykły zapis pliku w LibreOffice zamienił wcześniej wzorce na `#N/A` i `#VALUE!`. Odczyt musi to wykrywać, a nie traktować jak brak lub zero (Z-07).
- `Portfolio` pokazuje gotówkę tylko 5 z 7 kont, bo pomija konta z zerem. Komplet jest w tabeli kont w `Dashboard` (nagłówek w `E31:N31`, konta od wiersza 32).
- Pod pozycjami w `Portfolio` są wiersze z samymi formułami, które dają pusty tekst. Nie są pozycjami.
- `openpyxl` w trybie `read_only=True, data_only=True` czyta prawdziwy plik w 0,7 s. Liczby zwraca jako `int` lub `float`, a błędy komórek jako tekst.
- Klucz pozycji to konto + ticker + klasa + waluta (Z-02).

## What We're NOT Doing

- **Baza danych**: bez SQLAlchemy, Alembic, tabel i typu kolumny dla kwot. Wchodzą w S-01 razem z pierwszymi tabelami.
- **Obliczenia i import transakcji**: FIFO, gotówka i odczyt zakładki `Transakcje` należą do S-01. Dlatego w F-01 nie ma polecenia porównującego aplikację z arkuszem.
- **Inne wzorce**: wartość rynkowa, XIRR, zyski, obligacje i historia dochodzą w elementach, które je liczą.
- **Hook pre-commit i kontrola prywatnych plików w CI**: użytkownik wybrał sam `.gitignore`. `git add -f` i kwoty wpisane wprost w kod nie są więc blokowane.
- **Kopia lub wyciąg wzorca**: porównanie zawsze czyta wskazany xlsx. Format ods nie jest obsługiwany.
- **HTMX, wykresy, logowanie, automatyczne otwieranie przeglądarki, kopie zapasowe**.

## Implementation Approach

Najpierw ochrona danych, potem kod. Odczyt arkusza jest osobnym modułem za interfejsem, a funkcja porównująca zna tylko wspólny model stanu portfela (reguły z `context/foundation/lessons.md`). Ten sam model zwróci w S-01 silnik obliczeń. Teksty dla użytkownika są po polsku, a nazwy w kodzie po angielsku.

## Critical Implementation Details

- **Nazwy katalogów**: `.gitignore` ignoruje na każdym poziomie między innymi `data/`, `lib/`, `build/`, `parts/` i `var/`. Pakiet o takiej nazwie w `src/` po cichu nie trafiłby do repozytorium.
- **Dane osobowe**: `uv init` wpisuje do `pyproject.toml` e-mail z konfiguracji gita. Plik trzeba utworzyć ręcznie, bez pola `authors`.
- **Kolejność**: zmiana `.gitignore` jest pierwsza, zanim aplikacja utworzy jakikolwiek plik.

## Phase 1: Ochrona danych i działająca aplikacja

### Overview

Prywatne pliki są ignorowane w całym repozytorium, a aplikacja uruchamia się jednym poleceniem i pokazuje pustą stronę.

### Changes Required:

#### 1. Ochrona prywatnych plików

**File**: `.gitignore`

**Intent**: Rozszerzyć sekcję „data stuff”, żeby prywatny plik był ignorowany niezależnie od miejsca zapisu. Obecne wpisy zostają.

**Contract**: Ignorowane są bazy SQLite z plikami pomocniczymi (`*.db`, `*.db-*`, `*.sqlite*`), arkusze (`xls`, `xlsx`, `xlsm`, `ods`), `csv`, `pdf` (wyciągi maklerskie) i pliki blokady LibreOffice (`.~lock.*#`). Rozszerzenia arkuszy, csv i pdf działają także wielkimi literami.

#### 2. Projekt i narzędzia

**File**: `pyproject.toml`, `uv.lock`, `.python-version`

**Intent**: Zdefiniować instalowalny pakiet z poleceniem startowym oraz konfigurację kontroli kodu i testów.

**Contract**: Pakiet `portfolio-tracker` w układzie `src/`, build przez `uv_build`, `requires-python >=3.14`. Skrypt `portfolio-tracker` wskazuje `portfolio_tracker.cli:main`. Zależności: `fastapi`, `uvicorn`, `jinja2`, a od fazy 2 `openpyxl`. Grupa `dev`: `pytest`, `httpx2`, `ruff`, `mypy`, a od fazy 2 `types-openpyxl`. `httpx2` zastępuje `httpx`, który klient testowy Starlette oznacza jako przestarzały. `mypy` działa w trybie `strict` dla `src` i `tests`. `uv.lock` jest w repozytorium.

#### 3. Ustawienia

**File**: `src/portfolio_tracker/settings.py`

**Intent**: Jedno miejsce, które wie, gdzie leżą prywatne dane, niezależnie od katalogu, z którego uruchomiono polecenie.

**Contract**: Niezmienny `Settings` z polem `data_dir: Path` i funkcja wczytująca go ze zmiennej `PORTFOLIO_DATA_DIR`. Brak lub pusta wartość oznacza `data/` w katalogu projektu. Ścieżka względna jest liczona od katalogu projektu, a `~` jest rozwijane. Wczytanie ustawień niczego nie tworzy na dysku.

#### 4. Strona

**File**: `src/portfolio_tracker/web.py`, `src/portfolio_tracker/templates/index.html`

**Intent**: Pusta strona startowa po polsku, która potwierdza działanie aplikacji i pokazuje używany katalog danych.

**Contract**: `create_app(settings: Settings) -> FastAPI` z trasą `GET /`. Strony `/docs`, `/redoc` i `/openapi.json` są wyłączone, bo dokumentacja FastAPI ładuje pliki z zewnętrznego serwera. Żądania z nagłówkiem `Host` innym niż `127.0.0.1` lub `localhost` dostają 400, co chroni przed odczytem danych przez obcą stronę otwartą w przeglądarce.

#### 5. Polecenie startowe

**File**: `src/portfolio_tracker/cli.py`

**Intent**: Uruchamiać aplikację poleceniem bez argumentów.

**Contract**: `main(argv: Sequence[str] | None = None) -> int`. Bez podpolecenia tworzy `data_dir`, jeśli go nie ma, i uruchamia serwer. Opcja `--port` ma domyślnie 8101. Adres 127.0.0.1 jest stały i nie ma opcji, która go zmienia (Z-09).

#### 6. Testy

**File**: `tests/test_settings.py`, `tests/test_web.py`, `tests/test_cli.py`

**Intent**: Sprawdzić zachowanie ustawień, strony i polecenia bez dotykania prawdziwego `data/`.

**Contract**: Testy używają `tmp_path`. Serwer jest w nich podstawiony, a test sprawdza przekazany adres i port.

### Success Criteria:

#### Automated Verification:

- Środowisko instaluje się z pliku blokady: `uv sync --locked`
- Git ignoruje przykładowe prywatne pliki, każdy wypisany w wyniku: `git check-ignore x.db x.db-wal x.sqlite3 x.xls x.xlsx x.XLSX x.ods x.csv x.CSV x.pdf`
- Żaden śledzony plik nie pasuje do reguł ignorowania, wynik jest pusty: `git ls-files -ci --exclude-standard`
- Plik projektu nie zawiera adresu e-mail: `! grep -n "@" pyproject.toml`
- Testy przechodzą, w tym adres 127.0.0.1, odrzucenie obcego nagłówka Host i wybór katalogu danych: `uv run pytest`
- Kontrola stylu i typów przechodzi: `uv run ruff check . && uv run ruff format --check . && uv run mypy`

#### Manual Verification:

- Po `uv run portfolio-tracker` strona pod `http://127.0.0.1:8101` pokazuje polski tekst i właściwy katalog danych, a Ctrl+C zatrzymuje aplikację

**Implementation Note**: Po tej fazie i zielonych kontrolach automatycznych poczekaj na ręczne potwierdzenie użytkownika, zanim zaczniesz następną.

---

## Phase 2: Wzorzec i porównanie

### Overview

Aplikacja odczytuje pozycje i gotówkę ze wskazanego xlsx, rozpoznaje uszkodzony plik i potrafi porównać dwa stany portfela.

### Changes Required:

#### 1. Model stanu portfela

**File**: `src/portfolio_tracker/reference/model.py`

**Intent**: Wspólny opis stanu portfela, który zwraca zarówno odczyt arkusza, jak i przyszły silnik obliczeń.

**Contract**: Niezmienne typy: `PositionKey` (konto, ticker, klasa, waluta), `Position` (liczba, koszt PLN, średnia cena, średni kurs) i `PortfolioSnapshot` (pozycje według klucza, gotówka według konta). Wszystkie liczby to `Decimal`. Do tego protokół `ReferenceSource` z metodą `load() -> PortfolioSnapshot` i wyjątek `ReferenceDataError`.

#### 2. Odczyt arkusza

**File**: `src/portfolio_tracker/reference/xlsx.py`

**Intent**: Jedyne miejsce, które zna układ starego arkusza. Czyta wartości wzorcowe i odmawia pracy na niepełnych danych.

**Contract**: Klasa `XlsxReferenceSource(path)` zgodna z `ReferenceSource`.

- Pozycje pochodzą z `Portfolio`, a gotówka z tabeli kont w `Dashboard`. Kolumny są wyszukiwane po nagłówkach, nie po literach.
- Wiersz `Portfolio` bez tickera nie jest pozycją. Tabela kont kończy się na pierwszym pustym koncie.
- Liczby są zamieniane przez `Decimal(str(value))`, żeby nie przenosić rozwinięcia binarnego.
- `ReferenceDataError` powstaje, gdy: brakuje pliku, zakładki lub nagłówka; plik nie jest xlsx; wymagana komórka jest pusta, zawiera błąd albo tekst zamiast liczby; klucz pozycji lub konto się powtarza; nie ma ani jednej pozycji lub konta.
- Komunikat podaje zakładkę i adres komórki, ale nie jej zawartość.

#### 3. Porównanie

**File**: `src/portfolio_tracker/reference/compare.py`

**Intent**: Stwierdzić, czy wynik aplikacji zgadza się z arkuszem, i pokazać wszystkie różnice naraz.

**Contract**: `compare(expected: PortfolioSnapshot, actual: PortfolioSnapshot) -> ComparisonReport`. Raport zawiera liczbę zgodnych pozycji i kont oraz listę różnic (klucz, pole, wartość oczekiwana, otrzymana). Wartości są zgodne, gdy różnica bezwzględna jest **mniejsza** niż próg:

| Pole | Próg |
|---|---|
| koszt PLN, gotówka | 0,005 |
| liczba sztuk | 0,00000001 |
| średnia cena, średni kurs | 0,000001 |

Pozycja lub konto obecne tylko po jednej stronie to zawsze niezgodność, także przy wartości zero.

#### 4. Polecenie sprawdzające wzorzec

**File**: `src/portfolio_tracker/cli.py`

**Intent**: Pozwolić sprawdzić nowy eksport arkusza, zanim posłuży za wzorzec.

**Contract**: `portfolio-tracker check-reference <plik.xlsx>`. Poprawny plik: kod 0 i liczba odczytanych pozycji oraz kont. Błędny: kod 1 i komunikat z `ReferenceDataError` na stderr, z radą, by pobrać plik ponownie z Google Sheets. Polecenie nie wypisuje kwot i nie zmienia pliku.

#### 5. Testy

**File**: `tests/conftest.py`, `tests/reference/test_xlsx.py`, `tests/reference/test_compare.py`, `tests/test_cli.py`

**Intent**: Sprawdzić odczyt i porównanie na zmyślonym arkuszu.

**Contract**: Arkusz powstaje w teście przez `openpyxl` w `tmp_path`, ze zmyślonymi kontami i kwotami. Żaden plik xlsx nie trafia do repozytorium. Arkusz testowy zawiera też puste wiersze z formuł, wiersz gotówki w `Portfolio` i konto z zerową gotówką.

### Success Criteria:

#### Automated Verification:

- Testy odczytu przechodzą, w tym każdy przypadek `ReferenceDataError` z kontraktu: `uv run pytest tests/reference/test_xlsx.py`
- Testy porównania przechodzą, w tym granica progu (1000,00 i 1000,004 zgodne; 1000,00 i 1000,005 oraz 1000,00 i 1000,01 niezgodne) i brak pozycji po każdej ze stron: `uv run pytest tests/reference/test_compare.py`
- Wszystkie testy przechodzą: `uv run pytest`
- Kontrola stylu i typów nadal przechodzi: `uv run ruff check . && uv run ruff format --check . && uv run mypy`
- Prawdziwy wzorzec daje 50 pozycji, 7 kont i kod 0: `uv run portfolio-tracker check-reference "old_ver/Portfolio_tracker_form 2.1.xlsx"`

#### Manual Verification:

- Kopia xlsx otwarta i zapisana w LibreOffice albo celowo uszkodzona daje zrozumiały komunikat ze wskazaniem komórki, a oryginał pozostaje bez zmian

**Implementation Note**: Po tej fazie i zielonych kontrolach automatycznych poczekaj na ręczne potwierdzenie użytkownika, zanim zaczniesz następną.

---

## Phase 3: CI i README

### Overview

Kontrole uruchamiają się same po wysłaniu zmian, a README pozwala uruchomić aplikację bez czytania kodu.

### Changes Required:

#### 1. GitHub Actions

**File**: `.github/workflows/ci.yml`

**Intent**: Uruchamiać te same kontrole co lokalnie, wyłącznie na zmyślonych danych.

**Contract**: Uruchomienie przy pull requeście oraz pushu do `main` i `develop`. Jedno zadanie: `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy`, `pytest`. Uprawnienia tylko `contents: read`, bez sekretów i wdrożenia. Akcje: `actions/checkout@v7` i `astral-sh/setup-uv` przypięta do pełnej wersji (w dniu planowania najnowsza to `v10.4.2`).

#### 2. README

**File**: `README.md`

**Intent**: Krótki opis po polsku dla osoby, która uruchamia aplikację u siebie.

**Contract**: Sekcje: czym jest projekt, wymagania, uruchomienie, katalog danych i `PORTFOLIO_DATA_DIR`, sprawdzanie wzorca, kontrole kodu. Trzy ostrzeżenia: `git clean -fdx` usuwa też `data/`; `git add -f` omija ochronę; pliku wzorca nie należy zapisywać w LibreOffice. Bez nazw kont, tickerów i kwot z portfela.

### Success Criteria:

#### Automated Verification:

- Pełny zestaw poleceń z workflow przechodzi lokalnie: `uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest`
- Testy nie zależą od prywatnych plików, brak odwołań w wyniku: `! grep -rn "old_ver" tests .github`

#### Manual Verification:

- Workflow kończy się powodzeniem na GitHubie po wysłaniu gałęzi i otwarciu pull requesta przez użytkownika
- Uruchomienie według samego README działa krok po kroku

**Implementation Note**: Agent nie wysyła zmian do GitHuba, bo `git push` jest zablokowany w ustawieniach. Ten krok wykonuje użytkownik.

---

## Testing Strategy

### Unit Tests:

- Ustawienia: brak zmiennej, pusta wartość, ścieżka względna, ścieżka z `~`.
- Porównanie: tuż poniżej progu, dokładnie na progu, powyżej progu, osobno dla każdej grupy pól; brakująca i nadmiarowa pozycja lub konto; kilka różnic naraz.
- Odczyt: poprawny arkusz, a potem ten sam arkusz z jednym uszkodzeniem na test.

### Integration Tests:

- `check-reference` na zmyślonym pliku poprawnym i uszkodzonym: kod wyjścia, komunikat i brak kwot w wyniku.
- Strona startowa przez klienta testowego FastAPI, z poprawnym i obcym nagłówkiem `Host`.

### Manual Testing Steps:

1. Uruchom `uv run portfolio-tracker`, otwórz stronę i zatrzymaj aplikację.
2. Uruchom `check-reference` na prawdziwym xlsx i porównaj liczby 50 i 7.
3. Skopiuj xlsx do `data/`, zapisz kopię w LibreOffice i sprawdź komunikat.

## References

- Roadmapa, element F-01 i założenia Z-01 do Z-10: `context/foundation/roadmap.md`
- Research: `context/changes/python-portfolio-tracker/research.md`
- Stos: `context/foundation/tech-stack.md`
- Reguły projektu: `context/foundation/lessons.md`

## Progress

> Convention: `- [ ]` pending, `- [x]` done. Append ` — <commit sha>` when a step lands. Do not rename step titles. See `references/progress-format.md`.

### Phase 1: Ochrona danych i działająca aplikacja

#### Automated

- [x] 1.1 Środowisko instaluje się z pliku blokady: `uv sync --locked` — 92d1558
- [x] 1.2 Git ignoruje przykładowe prywatne pliki, każdy wypisany w wyniku: `git check-ignore x.db x.db-wal x.sqlite3 x.xls x.xlsx x.XLSX x.ods x.csv x.CSV x.pdf` — 92d1558
- [x] 1.3 Żaden śledzony plik nie pasuje do reguł ignorowania, wynik jest pusty: `git ls-files -ci --exclude-standard` — 92d1558
- [x] 1.4 Plik projektu nie zawiera adresu e-mail: `! grep -n "@" pyproject.toml` — 92d1558
- [x] 1.5 Testy przechodzą, w tym adres 127.0.0.1, odrzucenie obcego nagłówka Host i wybór katalogu danych: `uv run pytest` — 92d1558
- [x] 1.6 Kontrola stylu i typów przechodzi: `uv run ruff check . && uv run ruff format --check . && uv run mypy` — 92d1558

#### Manual

- [x] 1.7 Po `uv run portfolio-tracker` strona pod `http://127.0.0.1:8101` pokazuje polski tekst i właściwy katalog danych, a Ctrl+C zatrzymuje aplikację — 92d1558

### Phase 2: Wzorzec i porównanie

#### Automated

- [x] 2.1 Testy odczytu przechodzą, w tym każdy przypadek `ReferenceDataError` z kontraktu: `uv run pytest tests/reference/test_xlsx.py` — 51d9763
- [x] 2.2 Testy porównania przechodzą, w tym granica progu (1000,00 i 1000,004 zgodne; 1000,00 i 1000,005 oraz 1000,00 i 1000,01 niezgodne) i brak pozycji po każdej ze stron: `uv run pytest tests/reference/test_compare.py` — 51d9763
- [x] 2.3 Wszystkie testy przechodzą: `uv run pytest` — 51d9763
- [x] 2.4 Kontrola stylu i typów nadal przechodzi: `uv run ruff check . && uv run ruff format --check . && uv run mypy` — 51d9763
- [x] 2.5 Prawdziwy wzorzec daje 50 pozycji, 7 kont i kod 0: `uv run portfolio-tracker check-reference "old_ver/Portfolio_tracker_form 2.1.xlsx"` — 51d9763

#### Manual

- [x] 2.6 Kopia xlsx otwarta i zapisana w LibreOffice albo celowo uszkodzona daje zrozumiały komunikat ze wskazaniem komórki, a oryginał pozostaje bez zmian — 51d9763

### Phase 3: CI i README

#### Automated

- [x] 3.1 Pełny zestaw poleceń z workflow przechodzi lokalnie: `uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest` — 98d9885
- [x] 3.2 Testy nie zależą od prywatnych plików, brak odwołań w wyniku: `! grep -rn "old_ver" tests .github` — 98d9885

#### Manual

- [x] 3.3 Workflow kończy się powodzeniem na GitHubie po wysłaniu gałęzi i otwarciu pull requesta przez użytkownika — 98d9885
- [x] 3.4 Uruchomienie według samego README działa krok po kroku — 98d9885
