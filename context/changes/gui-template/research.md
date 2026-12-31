---
date: 2026-12-31T09:19:40+01:00
researcher: Claude (dla cepheus87)
git_commit: 0263c7baac9fbcbffba675bff84ec16688ba4a24
branch: F01
repository: portfolio-tracker
topic: "Czy obecny stos pozwala dodać gotowy szablon GUI, wspólny dla całej aplikacji"
tags: [research, gui, jinja2, tabler, tailwind, daisyui, fastapi]
status: complete
last_updated: 2026-12-31
last_updated_by: Claude
last_updated_note: "Zapisano decyzje użytkownika: Tabler, menu boczne, tylko jasny motyw"
---

# Research: stały szablon GUI dla całej aplikacji

**Data**: 2026-12-31T09:19:40+01:00
**Commit**: `0263c7baac9fbcbffba675bff84ec16688ba4a24`, gałąź `F01`

## Pytanie

Czy z obecnym stosem (FastAPI, Jinja2, HTMX) da się dodać szablon GUI w stylu Tailwind CSS v4, żeby cała aplikacja miała jeden stały i niezmienny wygląd? Użytkownik doprecyzował, że nie musi to być Tailwind, ale licencja musi być darmowa.

## Podsumowanie

1. **Tak, bez zmiany stosu.** Szablon GUI to pliki CSS i JS podawane przez FastAPI oraz wspólny układ strony w Jinja2. Mechanizm sprawdzono na kodzie aplikacji (niżej).
2. **Rekomendacja: Tabler.** To darmowy (MIT) szablon panelu oparty na Bootstrapie, z gotowym układem strony, tabelami, formularzami i kartami. Nie wymaga budowania CSS ani Node.
3. **Tailwind CSS v4 też jest możliwy bez Node**, ale dokłada krok budowania i sam nie zawiera gotowych komponentów. Ma sens, jeśli ważniejszy jest własny wygląd niż gotowy szablon.
4. **Sama biblioteka nie gwarantuje stałego wyglądu.** Potrzebne są też: jeden plik motywu, wspólne komponenty Jinja2, przypięta wersja i test, który wykrywa odstępstwa.
5. **Faza 2 F-01 nie musi na to czekać**, bo ani ona, ani faza 3 nie zmienia widoków. Szablon powinien być gotowy przed S-01, w którym powstają pierwsze prawdziwe widoki.

## Stan obecny

- Jest jeden szablon, bez CSS, JS i wspólnego układu: `src/portfolio_tracker/templates/index.html:1-15`.
- Jinja2 jest skonfigurowana w `src/portfolio_tracker/web.py:14`. Aplikacja nie podaje jeszcze plików statycznych.
- HTMX jest w zatwierdzonym stosie (`context/foundation/tech-stack.md`), ale nie ma go w kodzie. Plan F-01 celowo go pomija (`context/changes/local-app-skeleton/plan.md:41`).
- Strony `/docs` i `/redoc` wyłączono, bo ładowałyby pliki z zewnętrznego serwera (`src/portfolio_tracker/web.py:18-19`). Pliki szablonu też muszą więc leżeć w projekcie, a nie na CDN.
- Na komputerze nie ma Node (`node: command not found`).

## Co sprawdzono na kodzie aplikacji

Próba działała w pamięci, na zainstalowanych FastAPI 0.170.6, Starlette 1.11.2 i Jinja2 3.1.6, z szablonami podstawionymi zamiast plików. Nie zmieniła projektu.

| Sprawdzenie | Wynik |
|---|---|
| Wspólny układ (`extends`), komponent (`macro`) i adres pliku statycznego (`url_for`) | działają razem |
| Plik statyczny z obcym nagłówkiem `Host` | odpowiedź 400, czyli obecna ochrona obejmuje też pliki statyczne |
| Tekst z HTML przekazany do komponentu w pliku `.html` | poprawnie zabezpieczony |
| Pliki `.html.jinja` i `.jinja` | **bez automatycznego zabezpieczania** przy obecnej konfiguracji |
| Literówka w nazwie wariantu przycisku | **domyślnie po cichu daje pusty styl**; z `StrictUndefined` kończy się błędem |

## Porównanie opcji

Rozmiary: opublikowany plik CSS i ten sam plik po `gzip -9`, zmierzone 2026-12-31. Wszystkie opcje w tabeli są na darmowej licencji MIT (szczegóły w sekcji „Licencje”).

| Opcja | Budowanie CSS | Co daje | CSS | Ocena |
|---|---|---|---|---|
| **[Tabler](https://docs.tabler.io/ui/getting-started/installation) 1.8.8** | nie | układy strony, menu, tabele, formularze, karty, okna, puste stany, tryb ciemny | 780 kB / 96 kB | **rekomendacja**: najbliżej gotowego szablonu panelu |
| [Tailwind 4.3.5](https://tailwindcss.com/docs/installation/tailwind-cli) + [daisyUI 5.8.3](https://daisyui.com/docs/install/standalone/) | tak | klasy komponentów i motyw; układ strony składa się samemu | zależy od użytych klas | dobra alternatywa przy własnym wyglądzie |
| Tailwind 4.3+ + [Basecoat](https://basecoatui.com/installation/) 1.5.2 | tak, w wariancie z Tailwindem | styl shadcn/ui i gotowe makra Jinja | nie mierzono | młodszy projekt (od 2025); makra mają rozszerzenie `.html.jinja`, więc trzeba poprawić zabezpieczanie |
| [Bootstrap](https://getbootstrap.com/) 5 | nie | podstawowe komponenty | 232 kB / 31 kB | Tabler jest na nim zbudowany i daje więcej |
| [Pico](https://picocss.com/docs) 2.1.1 | nie | ładny wygląd zwykłego HTML | 83 kB / 12 kB | najprostszy, ale układ panelu i część komponentów trzeba zrobić samemu |

daisyUI ma też gotowy plik CSS (1,18 MB / 67 kB), lecz jego [dokumentacja](https://daisyui.com/docs/cdn/) pokazuje go razem ze skryptem Tailwinda i podaje ograniczenia. Nie jest to więc pełny odpowiednik Tablera.

### Dlaczego Tabler

- **Brak kroku budowania**: [dokumentacja](https://docs.tabler.io/ui/getting-started/installation) mówi o tym wprost. Aplikacja nadal startuje jednym poleceniem.
- **Prywatność**: w `tabler.min.css` nie ma `@import` ani adresów zasobów zewnętrznych, a domyślna czcionka jest systemowa. W pliku JS znalezione adresy to odnośniki w komentarzach i nazwy przestrzeni SVG; nie śledzono ruchu sieciowego.
- **Jeden motyw**: kolory, czcionkę i promień rogów ustawiają zmienne CSS, np. `--tblr-primary` ([dokumentacja](https://docs.tabler.io/ui/getting-started/customize), `--tblr-border-radius` widoczne w samym pliku).
- **Pasuje do roadmapy**: ma [układ z menu bocznym lub górnym](https://docs.tabler.io/ui/layout/page-layouts), tabele, błędy pól formularza, ostrzeżenia i puste stany. To potrzeby S-01, S-02, S-04, S-08 i S-10.

### Wady i ograniczenia Tablera

- Do repozytorium trafia około 1 MB plików (CSS 780 kB, JS 222 kB). Przy aplikacji lokalnej rozmiar nie ma znaczenia dla szybkości.
- Wygląd jest rozpoznawalny jako „panel administracyjny”. Kolory zmienia się łatwo, charakter trudniej.
- **Wykresy**: przykłady Tablera używają ApexCharts, którego nie bierzemy ze względu na licencję (niżej). Zostaje wcześniej wybrany Chart.js (`context/changes/python-portfolio-tracker/research.md:185`); kolory wykresu trzeba wtedy odczytać ze zmiennych motywu.
- **HTMX**: elementy wymagające uruchomienia w JS, np. podpowiedzi, mogą wymagać ponownej inicjalizacji po podmianie fragmentu strony. To wniosek, nie sprawdzono tego.

### Gdyby wybrać Tailwind

- Oficjalny [samodzielny program](https://tailwindcss.com/docs/installation/tailwind-cli) działa bez Node. Wersja 4.3.5 dla Linuksa x64 ma 109 MB, więc nie powinna trafić do repozytorium. [`pytailwindcss`](https://pypi.org/project/pytailwindcss/) 0.4.2 pobiera go przez `uv` i sprawdza sumę kontrolną; wersję trzeba przypiąć, bo domyślnie bierze najnowszą.
- Gotowy CSS trzeba trzymać w repozytorium i w CI sprawdzać, czy jest aktualny. Inaczej zwykłe uruchomienie wymagałoby budowania.
- `--*: initial` w [`@theme`](https://tailwindcss.com/docs/theme) wyłącza domyślną paletę, co pomaga w spójności. Nadal da się jednak wpisać [dowolną wartość](https://tailwindcss.com/docs/adding-custom-styles), np. `top-[117px]`, więc test też jest potrzebny.
- Klasy trzeba pisać w całości, bo nazwy sklejane w szablonie [nie są wykrywane](https://tailwindcss.com/docs/detecting-classes-in-source-files).
- Tailwind Plus, czyli płatne szablony twórców Tailwinda, odpada przez wymaganie darmowej licencji.

## Licencje

Wymaganie: tylko darmowe licencje. Sprawdzono 2026-12-31 pole `license` w opublikowanych paczkach, a dla Tablera także plik [LICENSE](https://github.com/tabler/tabler/blob/master/LICENSE).

| Biblioteka | Licencja | Spełnia wymaganie |
|---|---|---|
| Tabler 1.8.8, ikony Tabler 3.64.0, Bootstrap 5.3.9, Popper 2.11.8 | MIT | tak |
| Tailwind 4.3.5, daisyUI 5.8.3, Basecoat 1.5.2, Pico 2.1.1 | MIT | tak |
| Chart.js 4.6.4 | MIT | tak |
| HTMX 4.0.2 | 0BSD | tak |
| ApexCharts 8.10.2 | [własna, darmowa warunkowo](https://docs.tabler.io/ui/components/charts): próg przychodu i osobne zasady rozpowszechniania | **nie używać** |
| Tailwind Plus | produkt płatny | **nie używać** |

Licencja MIT pozwala używać, zmieniać i publikować kod za darmo, także w publicznym repozytorium. Jedyny obowiązek to zachowanie informacji o autorach, dlatego plik LICENSE Tablera trafia do projektu razem z jego plikami.

Z paczki Tablera kopiujemy tylko `tabler.min.css`, `tabler.min.js` i LICENSE. Całej paczki nie, bo zawiera też plik ApexCharts.

## Jak utrzymać stały wygląd

Proponowany układ, niezależny od wybranej biblioteki:

```text
src/portfolio_tracker/
  static/
    vendor/tabler-1.8.8/   # niezmieniane pliki biblioteki i jej licencja
    theme.css              # jedyne miejsce z kolorami, czcionką i odstępami
  templates/
    base.html              # układ strony i menu
    components/            # makra: przycisk, tabela, pole, kwota, ostrzeżenie, pusty stan
    index.html             # widok: tylko treść i wywołania makr
```

1. **Widoki nie ustalają wyglądu.** Dziedziczą po `base.html` i używają makr. Zmiana przycisku lub biblioteki dotyczy wtedy głównie `components/`, `base.html` i `theme.css`.
2. **Przypięta wersja.** Pliki leżą w repozytorium, więc wygląd nie zmieni się sam. Aktualizacja jest świadomą zmianą.
3. **`StrictUndefined` w Jinja2.** Literówka kończy się błędem, a nie pustym stylem. Pasuje to do Z-07, „nic nie jest zgadywane po cichu” (`context/foundation/roadmap.md`, założenia wiążące).
4. **Test w `pytest`.** Odrzuca w widokach `style=`, `<style>`, kolory wpisane wprost i zewnętrzne adresy plików.
5. **Reguła dla agenta** w `context/foundation/lessons.md`: przed utworzeniem komponentu sprawdź `components/`, a wartości wyglądu wpisuj tylko w `theme.css`.
6. **Strona z przykładami komponentów**, żeby zobaczyć wszystkie obok siebie i ocenić zmianę motywu.

**Pułapka z nazwami**: `.gitignore` pomija katalogi `lib/`, `dist/`, `build/` i `parts/` (`.gitignore:11-19`). Skopiowanie katalogu `dist/` z paczki Tablera po cichu nie trafiłoby do repozytorium. Sprawdzone nazwy `static/`, `static/vendor/` i `templates/components/` są bezpieczne.

## Miejsce w kolejności prac

- Fazy 2 i 3 F-01 dotyczą odczytu arkusza, CI i README (`context/changes/local-app-skeleton/plan.md:128-244`), więc można je dokończyć bez szablonu.
- F-01 ma pozostać „bez tabel i ekranów na zapas” (`context/foundation/roadmap.md`, element F-01). Dlatego szablon powinien być osobną, małą zmianą po F-01 i przed S-01, a nie dopiskiem do F-01.
- Zakres startowy: układ strony, motyw i tylko komponenty potrzebne w S-01. Kolejne dochodzą razem z widokami.
- Skill `10x-ui` ulepsza widok, który już istnieje (`.claude/skills/10x-ui/SKILL.md`). Przyda się po S-01, nie do tej zmiany.

## Czego nie sprawdzono

- Wyglądu Tablera w przeglądarce razem z tą aplikacją.
- Budowania Tailwinda na tym komputerze; opis opiera się na dokumentacji.
- Współpracy Tablera z HTMX. Najnowsze wydanie HTMX to 4.0.2 z 2026-11-18, więc wersję trzeba wybrać świadomie przy pierwszym użyciu (prawdopodobnie S-02).

## Decyzje użytkownika (2026-12-31)

1. Szablon: Tabler.
2. Menu boczne.
3. Na razie tylko jasny motyw.
4. Zmiana jest w roadmapie jako F-02, przed S-01, a Tabler jest dopisany do `context/foundation/tech-stack.md`.
