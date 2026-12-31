---
project: Portfolio Tracker
version: 1
status: draft
created: 2026-12-30
updated: 2026-12-31
prd_version: —
main_goal: quality
top_blocker: external
milestone_id: spreadsheet-replacement
milestone_seq: 1
milestone_status: open
---

# Roadmap: Portfolio Tracker

> Źródła: `context/changes/python-portfolio-tracker/research.md`, `context/changes/gui-template/research.md`, decyzje użytkownika z 2026-12-30 i 2026-12-31 oraz przegląd repozytorium.
> Plik edytujemy w miejscu; następny kamień milowy jest jego kontynuacją. Do archiwum trafia tylko wtedy, gdy zastąpi go niezależna roadmapa.
> Elementy są ułożone w kolejności zależności. Spisem treści jest tabela „At a glance”.

## Milestone

**M-1: Lokalna aplikacja zastępuje arkusz** — Status: open

- **Intent:** Użytkownik prowadzi portfel wyłącznie w lokalnej aplikacji: importuje dotychczasowe dane, dodaje i poprawia wpisy, widzi poprawną wycenę, wyniki i historię. Stary arkusz przestaje być potrzebny.
- **Source materials:** `context/changes/python-portfolio-tracker/research.md`, `context/changes/gui-template/research.md` oraz decyzje użytkownika (założenia Z-01 do Z-13 niżej).
- **Done when:** każdy element F-NN i S-NN ma status `done`.
- **Scope anchors:** („R#” to numer funkcji z tabeli „Lista funkcjonalności” w researchu)
  - MS-01: Import danych ze starego arkusza, sprawdzony przez porównanie z jego wartościami.
  - MS-02: Pozycje i gotówka każdego konta wyliczane z transakcji metodą FIFO (R5, R7).
  - MS-03: Dodawanie, edycja i usuwanie transakcji, z kursem NBP i walidacją (R1, R3).
  - MS-04: Operacje złożone: split, przelew między kontami, wpisy powiązane, sprzedaż wskazanej partii (R1, R2, R6).
  - MS-05: Ceny ręczne i pobierane, z widoczną świeżością (R8).
  - MS-06: Obligacje detaliczne: wycena brutto i informacyjna kwota netto (R9, R11).
  - MS-07: Podsumowanie portfela i kont, w tym XIRR (R12).
  - MS-08: Podział na klasy aktywów z celem i odchyleniem (R13).
  - MS-09: Zyski zrealizowane para po parze (R14).
  - MS-10: Historia dzienna, spadek od szczytu i proste wykresy (R16).
  - MS-11: Kontrola jakości danych i ostrzeżenia, także o ujemnej gotówce (R15).
  - MS-12: Import wyciągów z kont maklerskich (wymaganie użytkownika; rozpoznawanie tickerów: R4).
  - MS-13: Salda w walutach obcych (decyzja użytkownika: po wersji z gotówką tylko w PLN).
  - MS-14: Obligacje indeksowane i notowane na Catalyst (R10).
  - MS-15: Benchmarki (R18).
  - MS-16: Jeden stały szablon GUI dla całej aplikacji (wymaganie użytkownika).

### Założenia wiążące

Obowiązują w każdym planie w tym kamieniu milowym. Zmiana założenia wymaga decyzji użytkownika i edycji tej listy.

| ID | Założenie | Źródło |
|---|---|---|
| Z-01 | Transakcje są jedynym źródłem prawdy. Pozycje, gotówka, zyski i historia są zawsze z nich wyliczane, nigdy zapisywane jako osobny stan. | Research |
| Z-02 | Jest jeden sposób liczenia FIFO dla wszystkich widoków. Klucz pozycji: konto + ticker + klasa + waluta. W ramach dnia kolejność to split, zakup, sprzedaż. | Research |
| Z-03 | Kwoty i liczby sztuk są liczone i zapisywane dokładnie, bez arytmetyki zmiennoprzecinkowej. | Research |
| Z-04 | Ujemna gotówka daje widoczne ostrzeżenie z datą pierwszego zejścia poniżej zera, ale nie blokuje zapisu. Sprzedaż ponad stan blokuje zapis. | Użytkownik; Research |
| Z-05 | Gotówka jest prowadzona w PLN po kursie z transakcji. Salda walutowe dochodzą dopiero w S-14. | Użytkownik |
| Z-06 | Do wartości portfela obligacje detaliczne wchodzą brutto. Kwota netto przy wcześniejszym wykupie jest tylko informacją. | Użytkownik |
| Z-07 | Nic nie jest zgadywane po cichu. Brak kursu blokuje zapis do czasu wpisania go ręcznie, brak ceny jest widoczny jako brak, a import odrzuca wartości, których nie rozumie. | Research |
| Z-08 | Cenę każdego aktywa można wpisać ręcznie. Aplikacja działa także wtedy, gdy żadne zewnętrzne źródło nie odpowiada. | Research; użytkownik |
| Z-09 | Aplikacja działa tylko lokalnie, dla jednej osoby. Prawdziwe dane finansowe nie trafiają do repozytorium: ani baza, ani arkusz, ani wyciągi, ani dane w testach. | Research |
| Z-10 | Zachowanie makr odtwarzamy własnym kodem i nie kopiujemy ich treści, bo nie mają podanej licencji. | Research |
| Z-11 | Przy starcie aplikacja sama tworzy bazę, jeśli jej nie ma, a istniejącą aktualizuje migracjami bez utraty danych. Użytkownik nie uruchamia do tego osobnych poleceń. | Użytkownik |
| Z-12 | Cała aplikacja ma jeden stały wygląd: szablon Tabler, menu boczne i na razie tylko jasny motyw. Widoki korzystają ze wspólnego układu, wspólnych komponentów i jednego pliku motywu, a same nie ustalają kolorów ani stylów. | Użytkownik |
| Z-13 | Biblioteki użyte w GUI mają darmową licencję, a ich pliki leżą w projekcie w przypiętej wersji. Strony nie ładują niczego z zewnętrznych serwerów. | Użytkownik; Research |

Warunki techniczne (wymienne źródła danych za interfejsem, dane w bazie, modułowe dodawanie źródeł) są w `context/foundation/lessons.md` i obowiązują tak samo jak ta lista.

Stos technologiczny jest zatwierdzony w `context/foundation/tech-stack.md`. Przeczytaj go przed planowaniem, także ze względu na Z-03: domyślny typ dziesiętny gubi dokładność w wybranej bazie.

## Vision recap

Portfel jest dziś prowadzony w arkuszu z rozbudowanymi makrami, który po cichu gubi część danych: trzy kwoty zapisane jako tekst liczą się jako zero, a brakująca cena jest podmieniana kosztem zakupu. Celem jest lokalna aplikacja z lokalną bazą, w której aktualizowanie stanu portfela jest proste, a liczbom można ufać. Wizualizacje są dodatkiem.

## North star

**S-01: użytkownik może zaimportować stary arkusz i zobaczyć pozycje oraz gotówkę każdego konta, zgodne z arkuszem** — to najwcześniejszy mierzalny dowód, że nowa aplikacja liczy poprawnie, a poprawność liczb jest celem tej roadmapy.

> „North star” oznacza tu najmniejszą kompletną funkcję, której działanie potwierdza sens całego projektu. Stoi tak wcześnie, jak pozwalają zależności, bo reszta ma znaczenie tylko wtedy, gdy ona działa.

## At a glance

| ID | Change ID | Outcome (user can …) | Prerequisites | PRD refs | Status |
|---|---|---|---|---|---|
| F-01 | local-app-skeleton | (foundation) aplikacja uruchamia się lokalnie, prywatne dane są chronione, a wyniki da się porównać z arkuszem | — | MS-01, MS-02 | done |
| F-02 | gui-template | (foundation) każda strona ma ten sam układ z menu bocznym i wspólne komponenty | F-01 | MS-16 | proposed |
| S-01 | verified-portfolio-import | zaimportować stary arkusz i zobaczyć zgodne pozycje i gotówkę | F-01, F-02 | MS-01, MS-02, MS-11 | proposed |
| S-02 | transaction-editing | dodać, poprawić i usunąć transakcję i od razu zobaczyć nowy stan | S-01 | MS-03, MS-11 | proposed |
| S-03 | compound-operations | zapisać operację złożoną jako jedną całość | S-02 | MS-04 | proposed |
| S-04 | manual-price-valuation | wpisać cenę aktywa i zobaczyć wartość portfela ze świeżością cen | S-01 | MS-05 | proposed |
| S-05 | automatic-price-updates | jednym poleceniem odświeżyć ceny i kursy walut | S-04 | MS-05, MS-11 | proposed |
| S-06 | retail-bond-valuation | zobaczyć wartość brutto obligacji detalicznych bez wpisywania cen | S-04 | MS-06 | proposed |
| S-07 | retail-bond-redemption | zobaczyć kwotę netto przy wykupie i zatwierdzić wpis o wypłacie | S-02, S-06 | MS-06 | blocked |
| S-08 | portfolio-summary | zobaczyć wartość, wpłaty netto, zysk i XIRR portfela i kont | S-04 | MS-07 | proposed |
| S-09 | allocation-targets | ustawić cele dla klas aktywów i zobaczyć odchylenia | S-04 | MS-08 | proposed |
| S-10 | realized-gains | zobaczyć zysk z każdej sprzedaży w rozbiciu na zakupy | S-01 | MS-09 | proposed |
| S-11 | portfolio-history | zobaczyć na wykresie dzienną wartość portfela i spadki od szczytu | S-05, S-06 | MS-10 | proposed |
| S-12 | broker-statement-import | wczytać wyciąg maklerski i zatwierdzić rozpoznane transakcje | S-02 | MS-12 | blocked |
| S-13 | catalyst-bonds | prowadzić i wyceniać obligacje z Catalyst | S-05 | MS-14 | proposed |
| S-14 | currency-balances | zobaczyć osobne saldo konta w każdej walucie | S-03 | MS-13 | blocked |
| S-15 | benchmark-comparison | porównać wynik portfela z wybranym punktem odniesienia | S-11 | MS-15 | proposed |

## Streams

Pomoc w czytaniu: grupuje elementy ze wspólnym łańcuchem zależności. O kolejności decydują zależności opisane niżej.

| Stream | Theme | Chain | Note |
|---|---|---|---|
| A | Dziennik transakcji | `F-01` → `F-02` → `S-01` → `S-02` → `S-03` → `S-14` | Główna ścieżka: poprawny stan portfela i jego aktualizowanie. F-02 daje wspólny wygląd widokom ze wszystkich strumieni. |
| B | Ceny i historia | `S-04` → `S-05` → `S-11` → `S-15` | Dołącza do A przy S-01; S-11 potrzebuje też S-06 ze strumienia C. |
| C | Obligacje | `S-06` → `S-07` → `S-13` | Dołącza do B przy S-04; S-07 potrzebuje też S-02, a S-13 zależy od S-05, nie od S-07. |
| D | Wyniki | `S-10` → `S-08` → `S-09` | Elementy niezależne od siebie: S-10 rusza po S-01, a S-08 i S-09 po S-04. |
| E | Wyciągi maklerskie | `S-12` | Dołącza do A przy S-02; czeka na przykładowe pliki. |

## Baseline

Stan repozytorium na `2026-12-30`, sprawdzony automatycznie. Podsumowanie pokazano użytkownikowi, który nie zgłosił poprawek.

- **Frontend:** absent — brak kodu.
- **Backend / API:** absent — brak kodu.
- **Data:** absent — brak bazy. Lokalnie, poza repozytorium, leżą stary arkusz i plik Ministerstwa Finansów o obligacjach.
- **Auth:** absent — niepotrzebne, aplikacja jest lokalna i jednoosobowa (Z-09).
- **Deploy / infra:** absent — niepotrzebne z tego samego powodu. Lokalne środowisko Pythona jest gotowe.
- **Observability:** absent — brak kodu.

## Foundations

### F-01: Lokalny szkielet z ochroną danych i porównaniem z arkuszem

- **Outcome:** (foundation) pusta aplikacja uruchamia się lokalnie jednym poleceniem, prywatne pliki są wykluczone z repozytorium, a wyniki obliczeń można porównać z wartościami z arkusza na komputerze użytkownika.
- **Change ID:** local-app-skeleton
- **PRD refs:** MS-01, MS-02
- **Unlocks:** F-02, S-01; ścieżka weryfikacji „wynik aplikacji kontra arkusz”, używana też w S-04, S-06, S-08, S-10 i S-11.
- **Prerequisites:** —
- **Parallel with:** —
- **Blockers:** —
- **Unknowns:**
  - Czy oprócz porównania z arkuszem mają powstawać testy automatyczne na zmyślonych danych? — Owner: user. Block: no.
- **Risk:** Ochrona danych musi powstać przed pierwszym importem, bo raz wysłane dane trudno usunąć z historii repozytorium. Zakres ma zostać minimalny: bez tabel i ekranów na zapas.
- **Status:** done

### F-02: Stały szablon GUI

- **Outcome:** (foundation) każda strona aplikacji ma ten sam układ z menu bocznym, jasny motyw i wspólne komponenty, a test wykrywa widok, który ustala wygląd po swojemu.
- **Change ID:** gui-template
- **PRD refs:** MS-16
- **Unlocks:** S-01 i wszystkie następne widoki, które dziedziczą wygląd zamiast tworzyć własny.
- **Prerequisites:** F-01
- **Parallel with:** —
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Zakres ma zostać mały: układ strony, motyw i tylko komponenty potrzebne w S-01. Kolejne komponenty dochodzą razem z widokami. Menu pokazuje tylko strony, które już istnieją. Tabler nie był jeszcze sprawdzony w przeglądarce razem z tą aplikacją.
- **Implementation notes:**
  - Wspólny układ ma zawierać ikonkę strony (favicon) z pliku w projekcie. Dziś aplikacja jej nie ma, więc przeglądarka dostaje 404 na `/favicon.ico`. Niczego to nie psuje, ale zaśmieca log.
- **Status:** proposed

## Slices

### S-01: Portfel zgodny z arkuszem

- **Outcome:** użytkownik może zaimportować stary arkusz i zobaczyć pozycje oraz gotówkę każdego konta, zgodne z arkuszem.
- **Change ID:** verified-portfolio-import
- **PRD refs:** MS-01, MS-02, MS-11
- **Prerequisites:** F-01, F-02
- **Parallel with:** —
- **Blockers:** —
- **Unknowns:**
  - Czy trzy kwoty zapisane w arkuszu jako tekst użytkownik poprawia w pliku, czy zatwierdza odczytaną wartość podczas importu? — Owner: user. Block: no.
- **Risk:** Miara sukcesu to 50 z 50 zgodnych pozycji i gotówka zgodna po odczytaniu trzech kwot tekstowych. Splitów nie ma w danych, więc ich poprawność trzeba sprawdzić osobno w S-03. W tym elemencie powstaje baza, więc pierwszy start bez pliku bazy musi ją utworzyć automatycznie (Z-11).
- **Implementation notes:**
  - Import plików xlsx w formacie Portfolio Tracker 2.1 do bazy może wykorzystać kod z F-01, `src/portfolio_tracker/reference/xlsx.py`: otwieranie pliku, wyszukiwanie kolumn po nagłówkach, dokładną zamianę liczb na `Decimal` oraz błędy z adresem komórki. Te części są dziś prywatne dla modułu, więc trzeba je wydzielić do wspólnego modułu, z którego skorzystają import i odczyt wzorca.
  - Do napisania zostaje odczyt zakładki `Transakcje`, której F-01 nie czyta, i zapis do bazy. Do bazy trafiają tylko transakcje. Pozycje i gotówka odczytane z `Portfolio` i `Dashboard` pozostają wzorcem do porównania (Z-01).
- **Status:** proposed

### S-02: Dodawanie i poprawianie transakcji

- **Outcome:** użytkownik może dodać, poprawić i usunąć zakup, sprzedaż, wpłatę, wypłatę, dywidendę lub koszt i od razu zobaczyć nowy stan portfela.
- **Change ID:** transaction-editing
- **PRD refs:** MS-03, MS-11
- **Prerequisites:** S-01
- **Parallel with:** S-04, S-05, S-06, S-08, S-09, S-10, S-11, S-13, S-15
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Zmiana starego wpisu może unieważnić późniejszą sprzedaż, więc sprawdzać trzeba cały dziennik, a nie tylko zmieniany wiersz.
- **Status:** proposed

### S-03: Operacje złożone

- **Outcome:** użytkownik może zapisać split, przelew między kontami, zakup z równą mu wpłatą albo sprzedaż wskazanej partii jako jedną całość, którą da się też w całości cofnąć.
- **Change ID:** compound-operations
- **PRD refs:** MS-04
- **Prerequisites:** S-02
- **Parallel with:** S-04, S-05, S-06, S-07, S-08, S-09, S-10, S-11, S-12, S-13, S-15
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Arkusz zapisywał takie operacje w kilku niezależnych krokach i mógł zostawić połowę wpisu. W danych nie ma splitów ani wskazanych partii, więc nie ma z czym porównać wyniku.
- **Status:** proposed

### S-04: Wycena z cenami ręcznymi

- **Outcome:** użytkownik może wpisać cenę dowolnego aktywa i zobaczyć wartość portfela, z oznaczeniem, czy cena jest świeża, nieaktualna czy brakuje jej w ogóle.
- **Change ID:** manual-price-valuation
- **PRD refs:** MS-05
- **Prerequisites:** S-01
- **Parallel with:** S-02, S-03, S-10, S-12, S-14
- **Blockers:** —
- **Unknowns:**
  - Po ilu dniach bez notowania cena jest „nieaktualna” dla każdej klasy aktywów? — Owner: user. Block: no.
- **Risk:** Stoi przed cenami automatycznymi, bo to zabezpieczenie na wypadek awarii zewnętrznych źródeł. Przy cenach i kursach z arkusza wycena musi się z nim zgadzać.
- **Status:** proposed

### S-05: Automatyczne ceny i kursy walut

- **Outcome:** użytkownik może jednym poleceniem odświeżyć ceny i kursy walut oraz zobaczyć, czego nie udało się pobrać.
- **Change ID:** automatic-price-updates
- **PRD refs:** MS-05, MS-11
- **Prerequisites:** S-04
- **Parallel with:** S-02, S-03, S-06, S-07, S-08, S-09, S-10, S-12, S-14
- **Blockers:** Dostępność nieoficjalnych źródeł notowań (sprawdzona tylko jednego dnia).
- **Unknowns:**
  - Czy regulaminy wybranych serwisów pozwalają na takie pobieranie do użytku osobistego? — Owner: team. Block: no.
- **Risk:** Błędny symbol może wycenić inną spółkę, dlatego symbol u każdego dostawcy musi być jawny, a waluta ceny sprawdzona. Zapytania ujawniają dostawcom tickery z portfela.
- **Status:** proposed

### S-06: Wycena obligacji detalicznych

- **Outcome:** użytkownik może zobaczyć aktualną wartość brutto swoich obligacji detalicznych bez wpisywania cen.
- **Change ID:** retail-bond-valuation
- **PRD refs:** MS-06
- **Prerequisites:** S-04
- **Parallel with:** S-02, S-03, S-05, S-08, S-09, S-10, S-12, S-13, S-14
- **Blockers:** —
- **Unknowns:**
  - Jak potwierdzić wycenę COI, TOS i EDO, skoro w danych są tylko ROS i ROD? — Owner: team. Block: no.
- **Risk:** Stawki z Ministerstwa Finansów mają pierwszeństwo przed wyliczonymi z inflacji. Dane ministerstwa zawierają pomyłki w datach końca sprzedaży, więc serię trzeba dobierać po kodzie albo dacie początku.
- **Status:** proposed

### S-07: Wykup i wypłaty z obligacji

- **Outcome:** użytkownik może zobaczyć, ile dostałby netto przy wcześniejszym wykupie, a przy odsetkach lub wykupie w terminie zatwierdzić zaproponowany wpis.
- **Change ID:** retail-bond-redemption
- **PRD refs:** MS-06
- **Prerequisites:** S-02, S-06
- **Parallel with:** S-03, S-05, S-08, S-09, S-10, S-11, S-12, S-13, S-14, S-15
- **Blockers:** —
- **Unknowns:**
  - Jakie są opłaty za wcześniejszy wykup i zasady zaokrąglania dla każdego typu obligacji i serii? — Owner: team (badanie listów emisyjnych). Block: yes.
  - Jak podatek zależy od rodzaju konta, na którym są obligacje? — Owner: team. Block: yes.
- **Risk:** Zgadywana opłata dałaby kwotę, która tylko wygląda na dokładną. Netto jest informacją, więc blokada nie zatrzymuje reszty roadmapy.
- **Status:** blocked

### S-08: Podsumowanie portfela i kont

- **Outcome:** użytkownik może zobaczyć wartość, wpłaty netto, zysk, dywidendy, koszty i XIRR całego portfela oraz każdego konta.
- **Change ID:** portfolio-summary
- **PRD refs:** MS-07
- **Prerequisites:** S-04
- **Parallel with:** S-02, S-03, S-05, S-06, S-07, S-09, S-10, S-11, S-12, S-13, S-14, S-15
- **Blockers:** —
- **Unknowns:** —
- **Risk:** XIRR da się porównać z arkuszem dla 6 z 7 kont, bo dla siódmego arkusz nie pokazuje wyniku. Brakujące wpłaty na kontach z ujemną gotówką zniekształcają wynik, więc ostrzeżenie musi być widoczne także tutaj.
- **Status:** proposed

### S-09: Klasy aktywów i cele

- **Outcome:** użytkownik może ustawić docelowy udział każdej klasy aktywów i zobaczyć odchylenie w procentach i w złotych.
- **Change ID:** allocation-targets
- **PRD refs:** MS-08
- **Prerequisites:** S-04
- **Parallel with:** S-02, S-03, S-05, S-06, S-07, S-08, S-10, S-11, S-12, S-13, S-14, S-15
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Ujemna gotówka daje ujemny udział klasy, więc widok musi to jasno pokazać, a nie ukryć.
- **Status:** proposed

### S-10: Zyski zrealizowane

- **Outcome:** użytkownik może zobaczyć zysk z każdej sprzedaży w rozbiciu na zakupy, z prowizjami i dywidendami.
- **Change ID:** realized-gains
- **PRD refs:** MS-09
- **Prerequisites:** S-01
- **Parallel with:** S-02, S-03, S-04, S-05, S-06, S-07, S-08, S-09, S-11, S-12, S-13, S-14, S-15
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Arkusz liczy ten zysk na dwa sposoby, które różnią się przy dwóch transakcjach. Zgodnie z Z-02 aplikacja ma jeden sposób, więc te różnice trzeba opisać, a nie odtworzyć.
- **Status:** proposed

### S-11: Historia i wykresy

- **Outcome:** użytkownik może zobaczyć na wykresie dzienną wartość portfela, wpłaty netto i spadki od szczytu.
- **Change ID:** portfolio-history
- **PRD refs:** MS-10
- **Prerequisites:** S-05, S-06
- **Parallel with:** S-02, S-03, S-07, S-08, S-09, S-10, S-12, S-13, S-14
- **Blockers:** —
- **Unknowns:** —
- **Risk:** Dzienne zapisy w arkuszu są zamrożone i dla części dni różnią się od dziennika transakcji. Nie mogą więc być wzorcem dla całej historii, choć stare ceny warto zaimportować.
- **Status:** proposed

### S-12: Import wyciągów maklerskich

- **Outcome:** użytkownik może wczytać wyciąg z konta maklerskiego, przejrzeć rozpoznane transakcje i zatwierdzić tylko nowe.
- **Change ID:** broker-statement-import
- **PRD refs:** MS-12
- **Prerequisites:** S-02
- **Parallel with:** S-03, S-04, S-05, S-06, S-07, S-08, S-09, S-10, S-11, S-13, S-14, S-15
- **Blockers:** Przykładowe wyciągi od użytkownika (przechowywane tylko lokalnie).
- **Unknowns:**
  - Który makler jest pierwszy i w jakim formacie udostępnia wyciąg? — Owner: user. Block: yes.
  - Po czym rozpoznać transakcję, która jest już w dzienniku? — Owner: team (po obejrzeniu pliku). Block: no.
- **Risk:** Każdy makler ma własny format, więc ten element obejmuje jednego maklera, a kolejni to osobne zmiany. Największe zagrożenie to zdublowane transakcje.
- **Status:** blocked

### S-13: Obligacje z Catalyst

- **Outcome:** użytkownik może prowadzić obligacje notowane w procentach nominału, także indeksowane, i zobaczyć ich wartość z odsetkami narosłymi.
- **Change ID:** catalyst-bonds
- **PRD refs:** MS-14
- **Prerequisites:** S-05
- **Parallel with:** S-02, S-03, S-06, S-07, S-08, S-09, S-10, S-11, S-12, S-14, S-15
- **Blockers:** —
- **Unknowns:**
  - Skąd brać odsetki narosłe? Do czasu znalezienia źródła wpisuje się je ręcznie. — Owner: team. Block: no.
- **Risk:** Takich obligacji nie ma w obecnych danych, więc nie ma wzorca do porównania. Dlatego element stoi późno.
- **Status:** proposed

### S-14: Salda walutowe

- **Outcome:** użytkownik może zobaczyć osobne saldo konta w każdej walucie i zapisać przewalutowanie.
- **Change ID:** currency-balances
- **PRD refs:** MS-13
- **Prerequisites:** S-03
- **Parallel with:** S-04, S-05, S-06, S-07, S-08, S-09, S-10, S-11, S-12, S-13, S-15
- **Blockers:** —
- **Unknowns:**
  - Czy salda walutowe obowiązują od wybranej daty startowej, czy trzeba odtworzyć dawne przewalutowania? — Owner: user. Block: yes.
- **Risk:** Zmienia zasadę liczenia gotówki (Z-05), więc nie może naruszyć wyników potwierdzonych w S-01. W starych danych nie ma żadnego wpisu o wymianie waluty.
- **Status:** blocked

### S-15: Benchmarki

- **Outcome:** użytkownik może porównać wynik portfela z wybranym indeksem, inflacją, obligacjami EDO lub portfelem mieszanym.
- **Change ID:** benchmark-comparison
- **PRD refs:** MS-15
- **Prerequisites:** S-11
- **Parallel with:** S-02, S-03, S-07, S-08, S-09, S-10, S-12, S-13, S-14
- **Blockers:** —
- **Unknowns:**
  - Które punkty odniesienia są potrzebne w pierwszej wersji? — Owner: user. Block: no.
- **Risk:** Porównanie jest uczciwe tylko wtedy, gdy benchmark dostaje te same wpłaty w tych samych dniach co portfel. Wymaga gotowej i sprawdzonej historii.
- **Status:** proposed

## Backlog Handoff

| Roadmap ID | Change ID | Suggested issue title | Ready for `/10x-plan` | Notes |
|---|---|---|---|---|
| F-01 | local-app-skeleton | Lokalny szkielet aplikacji z ochroną danych | yes | Run `/10x-plan local-app-skeleton @context/changes/python-portfolio-tracker/research.md` |
| F-02 | gui-template | Stały szablon GUI z menu bocznym | yes | Run `/10x-plan gui-template`; research jest w folderze zmiany. Implementacja po F-01 |
| S-01 | verified-portfolio-import | Import arkusza i zgodny portfel | no | Po F-01 i F-02 |
| S-02 | transaction-editing | Dodawanie, edycja i usuwanie transakcji | no | Po S-01 |
| S-03 | compound-operations | Splity, przelewy i wpisy powiązane | no | Po S-02 |
| S-04 | manual-price-valuation | Wycena portfela z cenami ręcznymi | no | Po S-01 |
| S-05 | automatic-price-updates | Automatyczne pobieranie cen i kursów | no | Po S-04 |
| S-06 | retail-bond-valuation | Wycena brutto obligacji detalicznych | no | Po S-04 |
| S-07 | retail-bond-redemption | Kwota netto i wypłaty z obligacji | no | Po S-02 i S-06; najpierw zasady opłat i podatku |
| S-08 | portfolio-summary | Podsumowanie portfela i kont z XIRR | no | Po S-04 |
| S-09 | allocation-targets | Cele i odchylenia klas aktywów | no | Po S-04 |
| S-10 | realized-gains | Zyski zrealizowane para po parze | no | Po S-01 |
| S-11 | portfolio-history | Historia dzienna i wykresy | no | Po S-05 i S-06 |
| S-12 | broker-statement-import | Import wyciągu pierwszego maklera | no | Po S-02; najpierw wybór maklera i przykładowy plik |
| S-13 | catalyst-bonds | Obligacje notowane na Catalyst | no | Po S-05 |
| S-14 | currency-balances | Salda kont w walutach obcych | no | Po S-03; najpierw decyzja o dacie startowej |
| S-15 | benchmark-comparison | Porównanie z benchmarkami | no | Po S-11 |

Research `python-portfolio-tracker` jest wspólny dla wszystkich elementów poza F-02, dlatego podawaj go przy każdym `/10x-plan`. Zmianę `python-portfolio-tracker` warto zarchiwizować dopiero na końcu kamienia milowego, bo archiwizacja przeniesie plik i zerwie odnośniki.

## Open Roadmap Questions

1. **Skąd bierze się ujemna gotówka na dwóch kontach: z brakujących wpłat, czy z różnic kursowych?** — Owner: user. Block: żaden element; do wyjaśnienia wpłaty netto i XIRR tych kont są niepewne (S-08).
2. **Jak robić kopie zapasowe lokalnej bazy, gdy zastąpi arkusz przechowywany w chmurze?** — Owner: user. Block: żaden element; do rozstrzygnięcia, zanim arkusz przestanie być używany.
3. **Czy w okresie przejściowym wpisy trafiają równolegle do arkusza i aplikacji?** — Owner: user. Block: żaden element; od odpowiedzi zależy, czy import w S-01 musi dać się bezpiecznie powtórzyć.

## Parked

- **PIT-38** — Why parked: użytkownik nie wybrał go do zakresu; stary arkusz też tego nie robi.
- **Fundusze mieszane (podział na klasy)** — Why parked: użytkownik nie wybrał ich do zakresu.
- **Obligacje OTS, ROR i DOR** — Why parked: arkusz ich nie obsługuje i nie ma ich w danych. Oprocentowanie jest w pliku ministerstwa, więc można do nich wrócić.
- **Harmonogram zadań, wznawianie po limicie czasu i migracje między wersjami arkusza** — Why parked: rozwiązują ograniczenia Google, których lokalna aplikacja nie ma.
- **Dostęp z sieci, wielu użytkowników i logowanie** — Why parked: sprzeczne z Z-09. Gdyby aplikacja miała działać jako serwer, trzeba włączyć i skonfigurować telemetrię FastAPI. Dziś jest celowo wyłączona w `src/portfolio_tracker/web.py`, bo aplikacja działa tylko lokalnie.

## Milestone History

## Done

- **F-01: (foundation) pusta aplikacja uruchamia się lokalnie jednym poleceniem, prywatne pliki są wykluczone z repozytorium, a wyniki obliczeń można porównać z wartościami z arkusza na komputerze użytkownika.** — Archived 2026-12-31 → `context/archive/2026-12-30-local-app-skeleton/`. Lesson: —.
