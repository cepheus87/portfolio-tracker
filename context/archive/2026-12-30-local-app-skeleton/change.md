---
change_id: local-app-skeleton
title: Lokalny szkielet aplikacji z ochroną danych i porównaniem z arkuszem
status: archived
created: 2026-12-30
updated: 2026-12-31
archived_at: 2026-12-31T16:22:12Z
---

## Notes

Element F-01 z `context/foundation/roadmap.md`. Research jest wspólny dla całego kamienia milowego: `context/changes/python-portfolio-tracker/research.md`.

Odstępstwa od planu (decyzje użytkownika z 2026-12-30):

- Domyślny port to 8101, a nie 8000, jak pierwotnie zakładał plan (`plan.md` poprawiony). README w fazie 3 ma podawać 8101.
- Eksport telemetrii FastAPI jest celowo wyłączony w `src/portfolio_tracker/web.py`, bo aplikacja działa tylko lokalnie. Przy rozwijaniu jej jako serwera trzeba go włączyć i skonfigurować.

Uzupełnienie planu (decyzja użytkownika z 2026-12-31):

- Brakująca pozycja jest w raporcie z porównania jednym wpisem, a każda różnica podaje adres komórki w arkuszu, z której pochodzi wartość. Adresy podaje odczyt arkusza w polu `locations` stanu portfela. Silnik obliczeń (S-01) zostawia to pole puste.

Zaostrzenia odczytu arkusza względem planu (decyzja użytkownika z 2026-12-31, zgodnie z Z-07). Błąd z podaniem miejsca powstaje także, gdy:

- wiersz `Portfolio` bez tickera ma jakąś liczbę albo klasę inną niż „Gotówka”;
- w tabeli kont jest gotówka bez nazwy konta albo pod pustym wierszem są dalsze konta;
- konto pozycji nie występuje w tabeli kont;
- wymagane kolumny się powtarzają albo komplet nagłówków jest w więcej niż jednym wierszu;
- komórka zawiera nieskończoność lub kod błędu arkusza zapisany jako tekst.
