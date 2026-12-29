# 2. Konto, logowanie i telemetria

Źródła: <https://docs.docker.com/ai/sandboxes/faq/>, <https://docs.docker.com/ai/sandboxes/architecture/>,
<https://docs.docker.com/ai/sandboxes/agents/claude-code/>, stan na 2026-12-11.

Pracując z sandboxem, logujesz się w **dwóch niezależnych miejscach**:

| Logowanie | Do czego | Jak |
|-----------|----------|-----|
| **Konto Docker** | uruchamianie `sbx`, pobieranie kitów, SSH, chmura | `sbx login` |
| **Dostawca modelu** (np. Anthropic) | działanie agenta AI | `sbx secret set anthropic` lub `/login` w agencie |

---

## 2.1. Konto Docker (`sbx login`)

**Logowanie jest obowiązkowe.** Bez konta Docker `sbx` nie działa.

```bash
sbx login        # otwiera przeglądarkę (Docker OAuth)
# CI / środowisko bez przeglądarki: logowanie przez Personal Access Token
```

### Do czego służy konto

Według FAQ logowanie daje każdemu sandboxowi zweryfikowaną tożsamość. Konto jest używane do:

1. **Dostępu do infrastruktury Dockera.** Kity, czyli obrazy agentów, np.
   `docker.io/sbx/claude`, są pobierane z rejestru Dockera, a zapytania są
   uwierzytelniane kontem.
2. **Przypisania sandboxa do osoby.** To podstawa funkcji zespołowych i płatnych
   polityk organizacji: centralne reguły sieci, systemu plików i MCP oraz logi audytowe.
3. **Lokalnych funkcji.** SSH do sandboxa (np. z VS Code) działa **tylko gdy
   jesteś zalogowany**. Nie ma kluczy SSH, uwierzytelnienie idzie przez konto Docker.
4. **Rozliczania sandboxów chmurowych** (płatne za zużycie).

### Typ konta

- Założenie konta na hub.docker.com jest darmowe (plan Personal).
- FAQ **nie podaje**, jaki typ konta jest wymagany. Ponieważ `sbx` i lokalne
  sandboxy są darmowe, także komercyjnie, darmowe konto **prawdopodobnie wystarcza**.
  *Do weryfikacji przy pierwszym uruchomieniu.*
- W firmie warto używać konta w **organizacji firmowej na Docker Hub**, a nie
  prywatnego, żeby sandboxy podlegały firmowym politykom.

---

## 2.2. Dostawca modelu (na przykładzie Claude Code)

Do wyboru:

```bash
# A) klucz API, przechowywany na hoście:
sbx secret set anthropic

# B) bez klucza: w sesji Claude Code wpisz /login (OAuth, subskrypcja Claude)
```

### Jak chroniony jest klucz

- Klucz **zostaje na hoście**.
- Agent w VM widzi tylko **wartość zastępczą (sentinel)**.
- Prawdziwy klucz wstawia **proxy działające na hoście**, gdy zapytanie wychodzi z VM.
- Efekt: nawet agent z pełnymi uprawnieniami w sandboxie nie może odczytać ani wynieść klucza.

### Jak chroniony jest token z `/login` (subskrypcja)

- Logowanie OAuth odbywa się **po stronie hosta**, a token **nie trafia do VM**.
- W sandboxie plik `~/.claude/.credentials.json` zawiera tylko **wartość zastępczą**.
  **Sprawdzone** na stacji referencyjnej (`sbx` v0.56.0, 2026-12-14):
  ```bash
  ssh demo.sbx 'cat ~/.claude/.credentials.json'   # wartość zastępcza zamiast tokena
  ```
- Wyjątek: kit z opcją OAuth `passthrough: true` przekazuje do sandboxa prawdziwy token.
- Ukryty token nadal **działa** w zapytaniach do API. Przejęty agent może zużywać limit
  subskrypcji, ale nie wyniesie samego tokena.
- Na Linuksie bez Secret Service (np. `gnome-keyring`) `sbx` trzyma sekrety w pliku
  `~/.config/com.docker.sandboxes`, który może przeczytać każdy proces działający
  jako Ty **na hoście**. Agenta w VM to nie dotyczy.

### Czy ruch do modelu idzie przez serwery Dockera?

- Dokumentacja **nie mówi tego wprost**.
- Z architektury wynika, że proxy działa **lokalnie na hoście**. Ruch do modelu
  **prawdopodobnie** idzie z Twojej maszyny bezpośrednio do API dostawcy.
  *Wniosek, niepotwierdzony.*
- Koszty modelu są **osobne** i płacisz je dostawcy modelu, nie Dockerowi.

### Uwaga: konfiguracja Claude Code w sandboxie

- Twoje `~/.claude` z hosta (globalne ustawienia, `CLAUDE.md`, skille) **nie jest
  używane** w sandboxie.
- Działa tylko konfiguracja projektowa (`.claude/`, `CLAUDE.md` w repozytorium).
  Reguły, które mają obowiązywać agenta, umieszczaj w projekcie.
- Historia rozmów znika razem z sandboxem, chyba że przy tworzeniu dodasz session mixin.

---

## 2.3. Telemetria: co trafia do Dockera

| Źródło | Co jest wysyłane | Czego NIE ma |
|--------|------------------|--------------|
| CLI `sbx` | uruchomiona komenda, sukces/błąd, czas trwania, wersja systemu, ID konta (po zalogowaniu) | promptów, kodu |
| Lokalny daemon (bramka MCP) | zdarzenia użycia MCP: UUID sandboxa, kategoria agenta, powiązanie z kontem | nazw sandboxów, komend, poświadczeń, argumentów narzędzi, treści promptów |
| E-mail konta | tylko uwierzytelnianie | marketingu |

Cytat z FAQ: *„CLI usage telemetry does not include your prompts or code.”*

### Wyłączenie telemetrii

Ustaw `telemetry.disabled` na `true` i zrestartuj daemon `sbx`.
Dla użytkowników objętych polityką organizacji audyt działa dalej, zgodnie z konfiguracją organizacji.

---

## 2.4. Alternatywy bez konta Docker

Jeśli konto Docker jest nie do przyjęcia, Docker Sandboxes odpadają. Inne opcje izolacji agentów:

| Opcja | Izolacja | Wady |
|-------|----------|------|
| Wbudowany sandboxing Claude Code | ograniczenie poleceń do katalogu i wybranych domen | słabsza niż VM |
| Dev Containers / `docker run` | kontener | współdzielone jądro z hostem; klucz API widoczny w kontenerze; `docker.sock` daje roota na hoście |
| Własna VM (np. KVM) | pełna (hypervisor) | sieć, klucze i workspace trzeba konfigurować ręcznie |
