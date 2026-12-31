---
date: 2026-12-29T11:11:32+01:00
researcher: Claude (dla cepheus87)
git_commit: 9e9d6c94ce6f208801e42d86ae9de11adcd5939c
branch: develop
repository: portfolio-tracker
topic: "Czy arkusz Portfolio Tracker 2.1 da się odtworzyć jako lokalna aplikacja Python"
tags: [research, portfolio, fifo, obligacje, notowania, sqlite, python, migracja]
status: complete
last_updated: 2026-12-29
last_updated_by: Claude
last_updated_note: "Dodano wynik pobrania i odczytu pliku XLS z MF; doprecyzowano, że dane obejmują tylko obligacje ROS i ROD"
---

# Research: Portfolio Tracker 2.1 jako lokalna aplikacja Python

**Data**: 2026-12-29T11:11:32+01:00
**Commit**: `9e9d6c94ce6f208801e42d86ae9de11adcd5939c`, gałąź `develop` (katalog `old_ver/` jest nieśledzony, więc odnośniki dotyczą plików lokalnych)

## Pytanie

Co robi stary arkusz (makra i formuły w `old_ver/`), jakie ma funkcjonalności i czy da się zbudować odpowiednik w Pythonie: lokalną aplikację (może być HTML) z lokalną bazą i dodawaniem wpisów. Priorytetem jest **aktualizowanie stanu portfolio**, a wizualizacje są drugorzędne.

## Podsumowanie

**Tak, da się, i dla rdzenia zostało to sprawdzone na danych z arkusza.** Prototyp w Pythonie (sama biblioteka standardowa) wczytał zakładkę `Transakcje` z xlsx i porównał wyniki z wartościami zapisanymi w arkuszu:

| Co porównano | Wynik |
|---|---|
| Pozycje z FIFO: liczba, koszt PLN, średni kurs zakupu | zgodne wszystkie 50 z 50 pozycji (różnice rzędu 1e-12) |
| Wartość rynkowa pozycji, przy cenach i kursach z arkusza | zgodna, maks. różnica 0,000004 PLN |
| XIRR kont | zgodny dla 6 z 7 kont (różnica ≤ 0,00001); dla siódmego arkusz nie pokazuje wyniku |
| Cena obligacji detalicznych (`Obligacje!AL`) | zgodna co do grosza dla wszystkich 9 wierszy; są to tylko typy ROS i ROD |
| Drawdown (TWR) w `Historia` | zgodny dla 634 z 634 dni |
| Gotówka i zysk zrealizowany | **niezgodne, bo w arkuszu jest błąd danych** (niżej) |

Najważniejsze wnioski:

1. **W obecnym arkuszu są błędne dane.** W wierszach 300, 311 i 313 zakładki `Transakcje` kolumna `Total PLN` zawiera tekst (kwota ze spacją i „zł”), a nie liczbę. Formuły `SUMIFS` pomijają te wiersze. Zaniżone są przez to gotówka jednego konta, wartość konta, wpłaty netto i zysk zrealizowany, a XIRR tego konta jest pusty. Po odczytaniu tych trzech kwot jako liczb różnica w gotówce znika co do grosza.
2. **Rdzeń jest mały.** Stan portfela to lista transakcji plus FIFO plus ceny. Makra mają razem 22 634 linie, ale rdzeń (`FIFO_gs`, `from_BE_gs`, `Sell_Summary_gs`) to około 1500. Duża część reszty obsługuje historię, benchmarki i limity Google Apps Script.
3. **Notowania są dostępne ze zwykłego skryptu**: NBP, Yahoo, Bossa i analizy.pl odpowiadały 2026-12-29. Google Finance i Stooq zwracały stronę z weryfikacją JavaScript, a gpwcatalyst.pl zrywał połączenie.
4. **Obligacje detaliczne trzeba liczyć samodzielnie**, bo nie mają notowań. Algorytm jest znany i odtworzony.
5. **Rekomendacja**: SQLite + FastAPI + szablony HTML (Jinja2/HTMX). Transakcje są jedynym źródłem prawdy, a pozycje, gotówka i historia są zawsze z nich wyliczane.

## Co jest w plikach

Arkusz to „Portfolio Tracker” w wersji 2.1 (autor: Piotrek, projekt portfoliotracker.pl / inwestomat.eu), wyeksportowany z Google Sheets. Oba formaty (xlsx i ods) to ten sam skoroszyt. Analizowany był xlsx, a w ods sprawdzono tylko, że zawiera te same trzy kwoty tekstowe.

### Zakładki (14: 9 widocznych, 5 ukrytych)

| Zakładka | Rola | Potrzebna w nowej aplikacji? |
|---|---|---|
| Transakcje | dziennik operacji (kolumny A:O), **źródło prawdy** | tak, tabela główna |
| Portfolio | otwarte pozycje: A:I z makra, J:Q z formuł | tak, jako widok wyliczany |
| Dashboard | sumy, klasy aktywów z celem %, konta, XIRR | tak, w prostej wersji |
| Arkusz techniczny | bieżące ceny i kursy walut, ceny ręczne | tak, tabela cen |
| Obligacje | partie obligacji detalicznych i ich wycena | tak |
| Inflacja (ukryta) | CPI z GUS | tak, tabela CPI |
| Sprzedaż Podsumowanie | pary zakup–sprzedaż z zyskiem | tak, drugi etap |
| Multi-asset | podział funduszy mieszanych na klasy | opcjonalnie |
| Historia, Historia - estymacja, - ceny, - podsumowanie (ukryte) | wartości dzienne | wyliczane; `ceny` warto zaimportować |
| Benchmarki, Benchmarki Obliczenia | porównanie z rynkiem | opcjonalnie, na końcu |

## Lista funkcjonalności

Priorytety to moja propozycja: **A** = potrzebne do poprawnego stanu portfela, **B** = przydatne później, **C** = można pominąć.

| # | Funkcja | Źródło | Priorytet |
|---|---|---|---|
| 1 | Formularz transakcji: zakup, sprzedaż, wpłata, wypłata, dywidenda/odsetki, koszty, split, transfer między kontami | `from_FE_gs.txt:27-37`, `from_BE_gs.txt:9-323` | A |
| 2 | Automatyczne wpisy powiązane: zakup/sprzedaż waluty, wpłata równa zakupowi | `from_BE_gs.txt:229-299` | A |
| 3 | Kurs NBP z dnia poprzedzającego transakcję; prowizja w innej walucie | `daneGieldowe_gs.txt:2212-2238`, `from_BE_gs.txt:119-156` | A |
| 4 | Rozpoznawanie tickerów w formacie XTB i FT | `from_BE_gs.txt:434-602` | B |
| 5 | Przeliczanie portfela metodą FIFO, z obsługą splitów | `FIFO_gs.txt:123-420` | A |
| 6 | Sprzedaż wskazanej partii zamiast FIFO | `FIFO_gs.txt:23-121`, `from_BE_gs.txt:325-410` | B |
| 7 | Gotówka PLN na konto | `Portfolio!N2`, `Dashboard!I32` | A |
| 8 | Pobieranie bieżących cen z wielu źródeł i ceny ręczne | `daneGieldowe_gs.txt:33-250`, `Arkusz techniczny!K:M` | A |
| 9 | Obligacje detaliczne EDO, COI, ROS, ROD, TOS: zakup, sprzedaż, wycena | `from_Obigacje_BE_gs.txt`, `ObligacjeWycena_gs.txt` | A |
| 10 | Obligacje indeksowane IZ i notowane na Catalyst | `obligacje_IZ_gs.txt`, `Portfolio!N3` | B |
| 11 | Pobieranie CPI (GUS) i oprocentowania serii (Ministerstwo Finansów) | `from_Obigacje_BE_gs.txt:26-289`, `OprocentowanieObligacji_gs.txt:51-170` | A |
| 12 | Podsumowanie: wartość, wpłaty netto, zysk, dywidendy, koszty, XIRR, podział na konta | `Dashboard!C6:C14`, `Dashboard!E31:N46` | A |
| 13 | Podział na klasy aktywów z celem i odchyleniem od celu | `Dashboard!E18:J29` | B |
| 14 | Zyski zrealizowane para po parze, z przypisaniem dywidend i prowizji | `Sell_Summary_gs.txt:38-378` | B |
| 15 | Kontrola jakości danych (waluty, oprocentowanie, braki) | `makra_gs.txt:750-840`, `makra_gs.txt:1057-1114` | A |
| 16 | Historia dzienna wartości, drawdown (TWR), agregacja kwartalna | `Historia_estymacja_gs.txt`, `makra_gs.txt:286-475` | B |
| 17 | Multi-asset | `multiassets_scripts_gs.txt`, `Multi-asset!A:Y` | B |
| 18 | Benchmarki: ticker, CPI, EDO, portfel mieszany | `Benchmarki_gs.txt:761-1236` | C |
| 19 | Łańcuch wyzwalaczy dziennych, wznawianie po limicie 6 minut, sprawdzanie wersji, migracja między wersjami arkusza | `makra_gs.txt:29-277`, `migracja_gs.txt` | C (specyfika Google) |

**Co jest faktycznie używane w danych** (323 transakcje, 7 kont): zakup, sprzedaż, wpłata, wypłata i dywidenda. Występują waluty PLN, EUR, USD i GBP oraz 8 klas aktywów. W danych nie ma ani jednego splitu, kosztu ani wskazania partii, więc tych ścieżek nie da się sprawdzić na wartościach z arkusza.

## Algorytmy do odtworzenia

### Transakcja → Total PLN (`from_BE_gs.txt:169-198`)

- Zakup: `liczba × cena × kurs + prowizja_PLN`.
- Sprzedaż: `liczba × cena × kurs − prowizja_PLN`.
- Wpłata, wypłata, dywidenda, koszty: `kwota × kurs`.
- Wynik jest zaokrąglany do grosza. Gotówka jest prowadzona **wyłącznie w PLN**, a waluty obce są osobnym aktywem `Waluty_XXX`.

### FIFO (`FIFO_gs.txt:123-255`, sortowanie `:273-305`)

- Klucz pozycji: konto + ticker + klasa + waluta.
- Kolejność w ramach dnia: split, zakup, sprzedaż.
- Koszt jednostkowy pochodzi z `Total PLN`, więc zawiera prowizję.
- Split `X:Y` mnoży liczbę sztuk przez X/Y i dzieli cenę przez X/Y. Koszt całkowity się nie zmienia.
- Sprzedaż ponad stan przerywa obliczenia komunikatem i zostawia poprzedni stan portfela.

### Gotówka i wynik

- Gotówka konta = wpłaty + sprzedaże + dywidendy − zakupy − wypłaty − koszty (`Portfolio!N2`).
- Zysk zrealizowany konta = sprzedaże − zakupy + koszt otwartych pozycji (`Dashboard!K32`).
- XIRR: wpłaty ze znakiem minus, wypłaty z plusem, na końcu bieżąca wartość (`Dashboard!L32`).

### Wycena pozycji (`Portfolio!N3`)

- Zwykłe aktywo: `liczba × cena × kurs`.
- Obligacje na Catalyst: cena jest **procentem nominału**, a odsetki narosłe dolicza się osobno.
- Gdy brakuje ceny, arkusz po cichu podstawia średnią cenę zakupu (`Portfolio!K3`, zmienna `cenaFallback`).

### Obligacje detaliczne (`from_Obigacje_BE_gs.txt:587-652`)

```
baza = 100
dla roku k = 1..okres:
    s, e = zakup + 12(k-1) mies., zakup + 12k mies.
    jeśli data >= e:  baza = 100 dla COI, w pozostałych typach baza × (1 + r_k)
    inaczej:          wartość = baza × (1 + r_k × dni(s, data) / dni(s, e)), do grosza
```

| Typ | Okres | Oprocentowanie | Odsetki |
|---|---|---|---|
| TOS | 3 lata | stałe | kapitalizowane |
| COI | 4 lata | rok 1 stały, potem CPI + marża | wypłacane co rok |
| ROS / EDO / ROD | 6 / 10 / 12 lat | rok 1 stały, potem CPI + marża | kapitalizowane |

- CPI jest liczone rok do roku, z miesiąca o 2 wcześniejszego niż początek roku odsetkowego. Wartość ujemna jest traktowana jako 0 (`:630-649`).
- Serie marcowe opierają się na wstępnym CPI za styczeń i wymagają korekty (`:329-336`). Pierwszeństwo powinny mieć stawki z pliku MF.
- Wycena jest **brutto**: nie uwzględnia opłaty za wcześniejszy wykup ani podatku Belki.
- Typy OTS, ROR i DOR nie są obsługiwane.

### Historia

- Dzień po dniu: stan z transakcji do tego dnia × ostatnia znana cena (do 7 dni wstecz) × kurs NBP (`Historia_estymacja_gs.txt:881-922`, `:5178-5194`, `:3321-3341`).
- Drawdown TWR: `I_t = I_{t-1} × M_t / (M_{t-1} + ΔwpłatyNetto)`, spadek liczony od szczytu indeksu (`makra_gs.txt:453-475`).
- Stary kod odtwarza całe FIFO od nowa dla każdego dnia. W Pythonie wystarczy jedno przejście po transakcjach.

## Błędy i pułapki, których nie przenosić

| Problem | Dowód | W nowej wersji |
|---|---|---|
| Kwota jako tekst liczy się jako 0 | `Transakcje!M300`, `M311`, `M313`; `Number(x)\|\|0` w `Historia_estymacja_gs.txt:898` | walidacja typu przy zapisie; import odrzuca to, czego nie rozumie |
| Błąd NBP daje kurs 0 i transakcję o zaniżonej wartości, bez ostrzeżenia | `daneGieldowe_gs.txt:2226-2237` zwraca `""`, a `from_BE_gs.txt:128` robi z tego `Number("")` = 0 | brak kursu blokuje zapis i prosi o wpisanie ręczne |
| Jedna operacja to do 3 osobnych zapisów bez transakcyjności | `from_BE_gs.txt:226-299`, transfer `:412-429` | jeden zapis w transakcji bazy, wpisy połączone wspólnym id |
| Zysk zrealizowany liczony na dwa sposoby: z `Total PLN` albo z `cena × kurs ± prowizja` | `FIFO_gs.txt:140-146` i `Sell_Summary_gs.txt:296-301`; w danych rozjeżdżają się 2 transakcje (wiersze 270 i 311) | jedna funkcja FIFO dla wszystkich widoków |
| Podsumowanie sprzedaży bez wskazania partii nie zgłasza sprzedaży ponad stan i nie sprawdza, czy zakup był przed sprzedażą | `Sell_Summary_gs.txt:174-201` | jw. |
| Brak ceny jest niewidoczny (podstawiony koszt zakupu) | `Portfolio!K3` | jawny status: świeża, nieaktualna, brak |
| Zapisana data ceny to czas pobrania, a nie notowania | `daneGieldowe_gs.txt:451` | przechowywać obie daty |
| Nieznana giełda daje goły symbol, więc można wycenić inną spółkę | `daneGieldowe_gs.txt:1169-1173` | jawny symbol dla każdego dostawcy i kontrola waluty |
| Sprzedaż obligacji nadpisuje liczbę sztuk w partii, a zakładka nie zna konta | `from_Obigacje_BE_gs.txt:731-753` | partie niezmienne, sprzedaż jako osobny wpis |
| Kupony COI i wykup w terminie nie trafiają do transakcji | `from_Obigacje_BE_gs.txt:479-494`; brak generowania wpisu w przeczytanych plikach | aplikacja proponuje wpis do zatwierdzenia |
| Zapisy dzienne historii są zamrożone, więc rozjeżdżają się po późniejszych zmianach transakcji | na 247 z 589 dni z zapisem dziennym wpłaty netto różnią się od dziennika | historia zawsze wyliczana z transakcji |
| Podatek od dywidendy zapisany tylko jako tekst i nadpisuje komentarz użytkownika | `from_FE_gs.txt:1140-1144` | osobne pole kwotowe |
| `eval` zdalnej biblioteki JavaScript | `OprocentowanieObligacji_gs.txt:64` | biblioteka do XLS zainstalowana lokalnie |

## Źródła notowań

Sprawdzone 2026-12-29 pojedynczymi zapytaniami z jednego komputera, na ogólnych tickerach. Tickery z portfela nie były nigdzie wysyłane.

| Klasa | Proponowana kolejność | Stan w dniu testu |
|---|---|---|
| Waluty | NBP → Yahoo → ręcznie | NBP działa (JSON), [limit 93 dni na zapytanie](https://api.nbp.pl/en.html) |
| Akcje i ETF-y z GPW | Bossa (zbiorczo) → Yahoo `.WA` → ręcznie | oba działają |
| Akcje i ETF-y zagraniczne | Yahoo → FT → ręcznie | oba działają |
| Kryptowaluty | Yahoo × kurs USD → [CoinGecko](https://docs.coingecko.com/docs/keyless-public-api) → ręcznie | oba działają |
| Fundusze, PPK | analizy.pl → Bankier → ręcznie | oba działają |
| Catalyst | Bossa → BiznesRadar → ręcznie | działają; brak potwierdzonego źródła odsetek narosłych |
| Obligacje detaliczne | własne obliczenie: stawki MF + CPI z GUS | działa: plik XLS z MF pobrany i odczytany (patrz „Uzupełnienie”), API GUS odpowiada |

- **Nie używać**: Stooq i Google Finance (strona z weryfikacją JavaScript), gpwcatalyst.pl (zerwane połączenie), pary BTCPLN na Binance (handel wstrzymany). `pandas-datareader` [usunął czytniki Yahoo i Stooq](https://pandas-datareader.readthedocs.io/en/latest/whatsnew.html).
- **Ryzyko**: poza NBP i CoinGecko źródła rynkowe z tabeli to nieoficjalne lub nieudokumentowane interfejsy i strony HTML. [`yfinance`](https://pypi.org/project/yfinance/) zaznacza, że API Yahoo jest przeznaczone do użytku osobistego. Regulaminów serwisów nie sprawdzano. Dlatego cena ręczna musi działać dla każdego aktywa.

## Proponowana architektura

**Stos**: Python, SQLite, FastAPI, Jinja2 z HTMX, a do prostych wykresów Chart.js. Aplikacja działa tylko pod `127.0.0.1`.

| Opcja | Ocena |
|---|---|
| **FastAPI + SQLite + HTML** (rekomendacja) | dobra do formularzy zależnych od typu transakcji, edycji i usuwania wpisów; logika oddzielona od interfejsu i łatwa do testowania |
| Streamlit | najszybszy start i wykresy, słabszy przy złożonych formularzach i edycji |
| Django | gotowy panel administracyjny, ale cięższy niż potrzeba dla jednej osoby |

**Zasady**

1. Transakcje są jedynym źródłem prawdy. Pozycje, gotówkę, zyski i historię wyliczają czyste funkcje. Przy obecnej skali (setki wpisów) można je przeliczać za każdym razem.
2. Kwoty jako `Decimal`, w bazie jako tekst lub liczba całkowita, nigdy jako `REAL`.
3. Zapis jest odrzucany, jeśli po nim FIFO zgłasza błąd (np. sprzedaż ponad stan).
4. Wpisy można edytować i usuwać. Stary formularz pozwalał tylko dodawać.

**Szkic tabel**

| Tabela | Najważniejsze pola |
|---|---|
| `account` | nazwa, czy aktywne |
| `instrument` | ticker, nazwa, klasa, waluta, sposób notowania (kwota / % nominału), nominał |
| `instrument_symbol` | instrument, dostawca, symbol |
| `transaction` | konto, instrument, data, typ, liczba, cena, prowizja i jej waluta, kurs PLN, podatek, total PLN, komentarz, `group_id`, wskazana partia |
| `price` | instrument, data notowania, cena, waluta, źródło, czas pobrania, czy ręczna |
| `fx_rate` | waluta, data, kurs, źródło |
| `bond_series`, `bond_series_rate` | seria, typ, marża; stawka w roku k i jej źródło (ręczna > MF > CPI) |
| `cpi` | rok, miesiąc, miara, wartość, źródło |
| `target_allocation` | klasa, cel % |

### Proponowane etapy

1. **Baza, import z xlsx, silnik FIFO, widok portfela.** Kryterium: zgodność 50 z 50 pozycji z arkuszem oraz gotówka zgodna po naprawie trzech wierszy.
2. **Formularz**: dodawanie, edycja, usuwanie, walidacja, kurs NBP.
3. **Ceny**: NBP, Yahoo, Bossa, analizy.pl, ceny ręczne, status świeżości.
4. **Obligacje detaliczne**: silnik wyceny, stawki MF, CPI.
5. **Podsumowanie**: XIRR, zyski zrealizowane, podział na klasy z celem.
6. **Historia i proste wykresy**, potem ewentualnie benchmarki.

Do etapu 4 obligacje mogą mieć ceny ręczne, więc portfel będzie kompletny już po etapie 3.

### Import starych danych

- Wystarczy import `Transakcje!A:O`. `Portfolio` i `Historia` zostają tylko jako wzorzec do testów.
- Warto zaimportować też `Historia - ceny` (14 344 wiersze bez duplikatów kluczy), cele z `Dashboard!H19:H29` oraz ceny ręczne z `Arkusz techniczny!K:M`.
- Do zakupów obligacji potrzebne są dodatkowo `Obligacje!A:G` i ticker z `AK`. Data w tickerze to dzień i miesiąc zakupu oraz **rok wykupu** (`from_Obigacje_BE_gs.txt:304-316`).

## Środowisko i ochrona danych

- Komputer ma Pythona 3.14.4 i SQLite 3.46.1, ale nie ma `pip` ani działającego `venv`. Przed startem trzeba zainstalować `python3.14-venv` albo `uv`.
- **`old_ver/` zawiera prawdziwe dane finansowe**, a repozytorium ma zdalny adres na GitHubie. Katalog jest już wpisany do `.gitignore` (zmiana z 2026-12-29). Trzeba tam jeszcze dodać plik przyszłej bazy, bo obecny wpis `db.sqlite3` obejmuje tylko tę jedną nazwę.
- Makra nie mają podanej licencji. Autor [pozwala modyfikować skrypty we własnej kopii](https://portfoliotracker.pl/najczesciej-zadawane-pytania/), ale nic nie mówi o publikowaniu kodu. Bezpieczniej odtworzyć zachowanie własnym kodem niż kopiować makra do publicznego repozytorium.

## Kontekst historyczny i powiązane badania

Nie dotyczy: `context/changes/` i `context/archive/` nie zawierały wcześniejszych zmian, a `context/foundation/lessons.md` nie istnieje.

## Pytania otwarte

Do decyzji użytkownika przed planowaniem:

1. **Ujemna gotówka.** Dwa konta mają ujemne saldo, także po naprawie trzech wierszy. Czy brakuje wpłat, czy to stan zamierzony? Od tego zależy, czy aplikacja ma ostrzegać, czy blokować.
2. **Waluty obce.** Zostawić model arkusza (gotówka w PLN, waluta jako aktywo), czy prowadzić prawdziwe salda w wielu walutach? Pierwsza opcja upraszcza import i jest moją rekomendacją na start.
3. **Obligacje brutto czy netto**, czyli z uwzględnieniem opłaty za wcześniejszy wykup i podatku Belki?
4. **Podatki.** Czy aplikacja ma wspierać PIT-38? Stary arkusz tego nie robi.

Nierozstrzygnięte technicznie:

- Wycena EDO, COI i TOS nie ma w danych przykładu do porównania. EDO działa według tej samej reguły co ROS i ROD, ale COI i TOS wymagają testów na podstawie listów emisyjnych.
- Opłat za wcześniejszy wykup i oficjalnych zasad zaokrąglania nie ma w plikach.
- Trwałość nieoficjalnych źródeł cen jest nieznana, bo test objął jeden dzień.

## Uzupełnienie: plik XLS z Ministerstwa Finansów (2026-12-29)

- Plik: `data/mf/Dane_dotyczace_obligacji_detalicznych.xls` (1 060 864 B), pobrany ze [strony MF](https://www.gov.pl/web/finanse/obligacje-detaliczne1). Link do załącznika trzeba odczytać ze strony, bo zawiera losowy identyfikator.
- Format to stary binarny XLS (BIFF8), więc `openpyxl` go nie otworzy. Potrzebna jest biblioteka `xlrd` albo konwersja. Plik zawiera makra VBA; odczyt w Pythonie ich nie uruchamia.
- 18 zakładek, w tym wszystkie pięć typów z arkusza (TOS, COI, EDO, ROS, ROD) oraz OTS, ROR i DOR, których arkusz nie obsługuje.
- Jeden wiersz na serię: kod serii, ISIN, daty sprzedaży, cena, cena zamiany, oprocentowanie w kolejnych latach, marża. Oprocentowanie jest zapisane jako ułamek (0,0535 = 5,35%).
- Nagłówki kolumn są wynikami formuł, więc trzeba czytać zapisane wartości, a nie same teksty.
- **Typ + miesiąc zakupu wyznacza jedną serię.** Sprawdzone dla 8 obecnych typów (OTS, ROR, DOR, TOS, COI, EDO, ROS, ROD) w pobranym pliku: jedna seria na miesiąc, bez brakujących miesięcy od pierwszej serii każdego typu w pliku do stycznia 2027.
- Serię trzeba dobierać po kodzie albo dacie początku sprzedaży, a nie po dacie końca. Daty końca zawierają pomyłki: 4 serie (COI0614, EDO0620, EDO0922, EDO1022) mają koniec przed początkiem, a w lutym 2020 i 2024 brakuje 29. dnia.
- W pliku nie ma opłat za wcześniejszy wykup ani zasad podatkowych. Do wyceny potrzebne są też dane spoza pliku: dokładny dzień zakupu, liczba sztuk, konto i informacja o zamianie.
- Porównanie z zakładką `Obligacje`: stawka w 1. roku i marża są zgodne dla wszystkich 9 wierszy. Stawka w 2. roku jest zgodna dla 7 wierszy; dla pozostałych 2 MF jeszcze jej nie podało.

## Zakres analizy

- **Makra przeczytane w całości**: FIFO, backend transakcji, `makra_gs`, podsumowanie sprzedaży, wszystkie pliki obligacji, notowania, benchmarki, migracja, skrypty testowe.
- **Przeczytane częściowo**: `Historia_estymacja_gs.txt` (większość silnika, kolektory cen w dużej części), pliki `Historia_*_UI_BE`, formularz transakcji.
- **Przejrzane pobieżnie**: pliki HTML okien historii i benchmarków.
- **Arkusz**: formuły Dashboard, Portfolio, Obligacje i Arkusz techniczny. Duże tabele historyczne sprawdzono skryptami.
- Prototypy porównawcze powstały poza repozytorium, w katalogu tymczasowym, i nie są częścią projektu.
