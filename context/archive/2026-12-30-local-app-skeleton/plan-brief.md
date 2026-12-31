# Lokalny szkielet aplikacji — Plan Brief

> Full plan: `context/changes/local-app-skeleton/plan.md`
> Research: `context/changes/python-portfolio-tracker/research.md`

## What & Why

Powstaje pusta aplikacja uruchamiana lokalnie jednym poleceniem, z ochroną prywatnych plików i możliwością porównania wyników ze starym arkuszem. Ochrona musi powstać przed pierwszym importem, bo raz wysłane dane trudno usunąć z historii repozytorium. Porównanie jest potrzebne, bo celem projektu są liczby, którym można ufać.

## Starting Point

W repozytorium nie ma kodu, a `.gitignore` chroni tylko katalogi `old_ver/` i `data/`. Stary arkusz xlsx jest kompletny: przy planowaniu 50 z 50 pozycji i gotówka 7 z 7 kont zgodziły się z transakcjami.

## Desired End State

Polecenie `uv run portfolio-tracker` otwiera pustą stronę dostępną tylko na tym komputerze. Bazy, arkusze, csv i pdf są ignorowane przez git w każdym katalogu. Polecenie `check-reference` mówi, czy dany xlsx nadaje się na wzorzec, a gotowa funkcja porównująca czeka na wyniki z S-01.

## Key Decisions Made

| Decision | Choice | Why (1 sentence) | Source |
|---|---|---|---|
| Stos | FastAPI, Jinja2, `uv`, Python 3.14 | Zatwierdzony wcześniej, a przy planowaniu sprawdzony na Pythonie 3.14.4. | Research |
| Plik wzorca | Wskazany xlsx, czytany za każdym razem | Transakcje i wzorzec pochodzą z tego samego pliku, a uszkodzoną komórkę zgłasza błąd. | Plan |
| Zgodność kwot | Różnica mniejsza niż 0,005 zł | Pomija szum obliczeń arkusza, ale wykrywa każdy brakujący grosz. | Plan |
| Zgodność pozostałych liczb | Sztuki poniżej 0,00000001; ceny i kursy poniżej 0,000001 | Wymagają ciaśniejszych progów niż kwoty. | Plan |
| Miejsce danych | `data/` w projekcie, zmieniane przez `PORTFOLIO_DATA_DIR` | Katalog już istnieje i jest ignorowany przez git. | Plan |
| Ochrona przed commitem | Tylko rozszerzony `.gitignore` | Użytkownik wybrał najprostszą opcję, bez hooka. | Plan |
| Baza danych | Dopiero w S-01 | Nie powstaje kod, którego nikt jeszcze nie używa. | Plan |
| Testy i opis | Testy na zmyślonych danych, CI i README | Każdy następny element od razu ma zabezpieczenie. | Plan |

## Scope

**In scope:**

- Rozszerzony `.gitignore`
- Projekt `uv`, polecenie startowe i pusta strona
- Odczyt pozycji i gotówki z xlsx, funkcja porównująca, `check-reference`
- Testy, GitHub Actions, README

**Out of scope:**

- Baza danych, import transakcji i FIFO (S-01)
- Wzorce wycen, XIRR, zysków i obligacji (późniejsze elementy)
- Hook pre-commit, obsługa ods, kopie zapasowe

## Architecture / Approach

Odczyt arkusza to osobny moduł za interfejsem i jedyne miejsce, które zna układ zakładek. Zwraca wspólny model stanu portfela. Funkcja porównująca zna tylko ten model, więc w S-01 wystarczy podać jej wynik silnika obliczeń.

`xlsx → odczyt wzorca → stan portfela → porównanie ← stan portfela ← silnik obliczeń (S-01)`

## Phases at a Glance

| Phase | What it delivers | Key risk |
|---|---|---|
| 1. Ochrona danych i działająca aplikacja | `.gitignore`, projekt, pusta strona pod 127.0.0.1 | Katalog kodu o nazwie ignorowanej przez git, np. `data`, nie trafi do repozytorium |
| 2. Wzorzec i porównanie | Odczyt xlsx, progi zgodności, `check-reference` | Uszkodzony plik uznany za poprawny |
| 3. CI i README | Kontrole na GitHubie i opis uruchomienia | Wymaga wysłania zmian przez użytkownika |

**Prerequisites:** dostęp do internetu przy pierwszym `uv sync`; pakiety trafiają do `.venv` i do pamięci podręcznej `uv` poza projektem.
**Estimated effort:** mała zmiana, 3 fazy z ręcznym potwierdzeniem po każdej.

## Open Risks & Assumptions

- F-01 niczego nie liczy, więc pierwsze prawdziwe porównanie aplikacji z arkuszem nastąpi w S-01.
- `git add -f` omija ochronę, a kwot wpisanych w kod nic nie wykryje.
- `git clean -fdx` usuwa też `data/`. Sposób robienia kopii zapasowych pozostaje otwarty w roadmapie.
- Zapis wzorca w LibreOffice może go zepsuć; plik trzeba wtedy pobrać ponownie z Google Sheets.

## Success Criteria (Summary)

- Aplikacja uruchamia się jednym poleceniem i nie jest dostępna z innych urządzeń.
- Prywatny plik zapisany w dowolnym miejscu repozytorium nie pojawia się w `git status`.
- Obecny xlsx daje 50 pozycji i 7 kont, a uszkodzony kończy się czytelnym błędem.
