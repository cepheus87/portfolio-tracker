# Lessons Learned

> Append-only register of recurring rules and patterns. Re-read at start by /10x-frame, /10x-research, /10x-plan, /10x-plan-review, /10x-implement, /10x-impl-review.

## Przestrzegaj założeń wiążących z roadmapy

- **Context**: Każdy plan i każda implementacja w tym projekcie.
- **Problem**: Założenia Z-NN są zapisane w `context/foundation/roadmap.md`, a skille planowania i implementacji czytają z tego pliku tylko statusy. Bez tej reguły założenia zostałyby pominięte.
- **Rule**: Zanim zaczniesz planować lub pisać kod, przeczytaj sekcję „Założenia wiążące” w `context/foundation/roadmap.md` i trzymaj się jej. Odstępstwo wymaga decyzji użytkownika.
- **Applies to**: all

## Oddziel źródła danych od reszty aplikacji interfejsem

- **Context**: Każdy kod, który pobiera lub wczytuje dane z zewnątrz: ceny, kursy walut, oprocentowanie obligacji, inflacja, wyciągi maklerskie, stary arkusz.
- **Problem**: Źródła są niepewne. Większość źródeł cen jest nieoficjalna i może z dnia na dzień zmienić format albo przestać działać. Gdy reszta kodu zna szczegóły źródła, jego wymiana wymaga zmian w wielu miejscach.
- **Rule**: Kod korzystający z danych zna tylko wspólny interfejs dla danego rodzaju danych, nigdy konkretne źródło. Każde źródło jest osobnym bytem (własny moduł i klasa), a adresy, format odpowiedzi, symbole i błędy specyficzne dla źródła nie wychodzą poza ten moduł. Awaria jednego źródła nie może zatrzymać pozostałych.
- **Applies to**: all

## Trzymaj dane w bazie danych

- **Context**: Wszystkie trwałe dane aplikacji: transakcje, konta, instrumenty, ceny, kursy walut, serie i stawki obligacji, inflacja, cele alokacji.
- **Problem**: Dane rozproszone po plikach albo pobierane przy każdym wyświetleniu są niespójne i znikają, gdy źródło przestaje odpowiadać.
- **Rule**: Trwałe dane zapisuj w bazie danych. Dane ze źródeł zewnętrznych najpierw trafiają do bazy razem z nazwą źródła i datą, a widoki i obliczenia czytają je z bazy, nigdy wprost ze źródła. Pliki są tylko wejściem do importu. Pozycji, gotówki i zysków nie zapisuj jako osobnego stanu, bo wylicza się je z transakcji (Z-01).
- **Applies to**: all

## Dodawaj źródła danych modułowo, bez zmian w istniejącym kodzie

- **Context**: Dodawanie, wymiana lub wyłączanie źródła danych, na przykład nowego dostawcy cen albo wyciągu z kolejnego domu maklerskiego.
- **Problem**: Źródeł będzie przybywać. Jeśli każde wymaga dopisania warunku w kodzie pobierania, w widokach lub w obliczeniach, rozbudowa staje się coraz trudniejsza i psuje działające źródła.
- **Rule**: Nowe źródło dodaje się przez napisanie jednego modułu zgodnego z interfejsem i zarejestrowanie go w jednym miejscu. Kolejność i wybór źródeł są konfiguracją, a nie warunkami w kodzie. Jeśli nowe źródło wymaga zmian w innych źródłach, widokach lub obliczeniach, najpierw popraw interfejs.
- **Applies to**: all
