---
starter_id: fastapi
package_manager: uv
project_name: portfolio-tracker
hints:
  language_family: python
  team_size: solo
  deployment_target: self-host
  ci_provider: github-actions
  ci_default_flow: manual-promotion
  bootstrapper_confidence: first-class
  path_taken: custom
  quality_override: false
  self_check_answers:
    typed: true
    from_official_starter: false
    conventions: true
    docs_current: true
    can_judge_agent: false
  has_auth: false
  has_payments: false
  has_realtime: false
  has_ai: false
  has_background_jobs: false
---

## Why this stack

Jednoosobowa, lokalna aplikacja webowa w Pythonie, w której najważniejsza jest poprawność liczb. Wybrany zestaw to FastAPI, szablony Jinja2 z HTMX, SQLite oraz SQLAlchemy z migracjami Alembic. FastAPI ma jawne typy na granicach, co pasuje do wymiennych źródeł danych za interfejsem i do obliczeń niezależnych od frameworka. Django odrzucono świadomie: daje gotowe formularze i panel, ale jest cięższe i nie ma jawnych typów. SQLite wystarcza przy setkach transakcji i nie wymaga serwera, a Alembic pozwala zmieniać schemat bez utraty danych. Test na Pythonie 3.14.4 pokazał, że standardowy typ `Numeric` w SQLAlchemy zapisuje w SQLite liczbę zmiennoprzecinkową i gubi dokładność, dlatego kwoty i liczby sztuk wymagają własnego typu kolumny zapisującego tekst. Aplikacja działa tylko pod adresem 127.0.0.1 i nie jest wdrażana, więc GitHub Actions uruchamia wyłącznie kontrolę kodu i testy na zmyślonych danych. Użytkownik nie zna w pełni tych narzędzi, więc projekt potrzebuje dokładnych zasad dla agenta i uważnych przeglądów kodu.

## GUI

Szablonem GUI jest Tabler (`@tabler/core` 1.8.8, licencja MIT), wybrany przez użytkownika 2026-12-31. Układ ma menu boczne, a motyw jest na razie tylko jasny. Używamy gotowych plików `tabler.min.css` i `tabler.min.js`, bez Node i bez budowania CSS. Leżą one w projekcie razem z plikiem LICENSE, w przypiętej wersji, i nie są ładowane z CDN. Kolory, czcionkę i odstępy zmienia się w jednym pliku motywu przez zmienne CSS Tablera, nigdy w plikach biblioteki.

Biblioteki GUI muszą mieć darmową licencję. ApexCharts, używany w przykładach Tablera, jest darmowy tylko warunkowo, więc go nie używamy. Do wykresów zostaje Chart.js (MIT). Porównanie opcji i licencji jest w `context/changes/gui-template/research.md`.
