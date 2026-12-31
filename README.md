# Portfolio tracker

Lokalna aplikacja dla jednej osoby do śledzenia portfela inwestycyjnego. Działa tylko na Twoim komputerze, a prywatne dane nie trafiają do repozytorium.

Projekt jest inspirowany portfolio-trackerem z [inwestomat.eu](https://inwestomat.eu/wlasny-arkusz-do-monitorowania-inwestycji/).

Projekt jest na początku budowy. Na razie aplikacja pokazuje pustą stronę startową i sprawdza, czy stary arkusz nadaje się na wzorzec do porównań.

## Wymagania

- [git](https://git-scm.com/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

Pythona 3.14 i biblioteki `uv` pobierze przy pierwszym uruchomieniu.

## Uruchomienie

```sh
git clone https://github.com/cepheus87/portfolio-tracker.git
cd portfolio-tracker
uv run portfolio-tracker
```

Otwórz w przeglądarce <http://127.0.0.1:8101>. Aplikację zatrzymuje Ctrl+C.

Jeśli port 8101 jest zajęty, podaj inny:

```sh
uv run portfolio-tracker --port 8102
```

Strona jest dostępna tylko na tym komputerze i nie da się tego zmienić opcją.

Pozostałe polecenia z tego pliku też uruchamiaj w katalogu projektu.

## Katalog danych

Prywatne dane leżą w katalogu `data/` w projekcie. Aplikacja tworzy go przy starcie, a strona startowa pokazuje jego ścieżkę.

Inny katalog ustawia zmienna `PORTFOLIO_DATA_DIR`:

```sh
PORTFOLIO_DATA_DIR=~/portfolio-data uv run portfolio-tracker
```

Ścieżka względna jest liczona od katalogu projektu.

Git ignoruje katalog `data/`, a w całym projekcie także bazy SQLite, arkusze oraz pliki csv i pdf.

> [!WARNING]
> - `git clean -fdx` usuwa też pliki ignorowane, czyli cały katalog `data/`.
> - `git add -f` omija tę ochronę i może dodać prywatny plik do repozytorium.

## Sprawdzanie wzorca

Wzorcem jest stary arkusz, z którym będą porównywane wyniki aplikacji. Pobierz go z Google Sheets jako xlsx, zapisz w `data/` i sprawdź:

```sh
uv run portfolio-tracker check-reference data/wzorzec.xlsx
```

Dla poprawnego pliku polecenie podaje liczbę pozycji i kont. Dla błędnego opisuje problem, w miarę możliwości z adresem komórki. Nie wypisuje kwot i nie zmienia pliku.

> [!WARNING]
> Nie zapisuj wzorca w LibreOffice. Zapis może zamienić wartości na błędy, takie jak `#N/A`. Jeśli tak się stanie, pobierz plik ponownie z Google Sheets.

## Kontrole kodu

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Te same kontrole uruchamia GitHub Actions przy każdym pull requeście oraz po wysłaniu zmian do gałęzi `main` i `develop`. Testy używają tylko zmyślonych danych.
