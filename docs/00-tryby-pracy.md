# 0. Tryby pracy agentów LLM: podsumowanie

> Stan na 2026-12-14. Szczegóły w plikach 01–07 (lista na końcu).

Trzy rozwiązania **chronią przed czymś innym**:
- `/sandbox` ogranicza tylko komendy powłoki, które uruchamia Claude,
- Docker ogranicza cały proces agenta, ale współdzieli jądro z hostem,
- `sbx` zamyka cały proces agenta w osobnej microVM z własnym jądrem.

## 1. Tryby pracy

| Tryb | Jak uruchomić | Gdzie trafiają zmiany agenta | Kiedy |
|------|---------------|------------------------------|-------|
| **Host + `/sandbox`** | `claude`, potem `/sandbox` | wprost do plików hosta | zaufane repozytorium, praca interaktywna |
| **Kontener Docker** | `docker run …` / Dev Containers | wprost do zamontowanego katalogu | CI, zespołowy devcontainer, brak wirtualizacji |
| **`sbx` bezpośredni** | `sbx run claude .` | wprost do plików hosta | autonomiczny agent na własnym kodzie |
| **`sbx --clone`** | `sbx run --clone claude .` | do klonu w VM; na hosta **tylko przez git** (`sandbox-<nazwa>`) | obcy kod, praca bez nadzoru, przegląd przed przyjęciem |
| `sbx` bez workspace | `sbx run claude` | tylko w VM | eksperymenty bez dostępu do plików |

## 2. Czym się różnią

| | `/sandbox` | Docker | `sbx` |
|---|---|---|---|
| Izolacja | bubblewrap/Seatbelt, tylko Bash/PowerShell/Monitor | kontener, wspólne jądro | microVM, własne jądro i własny Docker |
| Poza izolacją | Read/Edit/Write, WebFetch, hooki, lokalne MCP, komendy powtórzone bez sandboxa | to, co zamontujesz lub przekażesz (socket, `$HOME`, agent SSH przez IDE) | lokalne MCP (stdio), katalog roboczy w trybie bezpośrednim |
| Odczyt plików hosta | prawie wszystko (bez `~/.ssh`, `~/.aws`… dla komend) | tylko montowania | tylko katalog roboczy |
| Sieć domyślnie | lista dozwolonych hostów (pusta) | **pełny dostęp** | `sbx policy` (`balanced` / `deny-all` / `allow-all`) |
| Klucz API | widoczny w zmiennych środowiskowych | widoczny (`-e`) | ukryty, proxy wstawia go do zapytań |
| Token z `/login` | plik hosta / Keychain | plik w kontenerze, **czytelny** | **ukryty**: logowanie po stronie hosta, w VM tylko wartość zastępcza (sprawdzone 2026-12-14) |
| Uprawnienia agenta | pyta o zgodę / auto mode | dowolne | domyślnie YOLO |
| Wymagania | bubblewrap + socat | Docker | KVM, konto Docker |
| Granica bezpieczeństwa | **nie** (wprost w dokumentacji) | częściowa | **tak**, najsilniejsza |

## 3. Zagrożenia: co może pójść nie tak

**`/sandbox`**
- Prompt injection z repozytorium może skłonić Claude'a do powtórzenia komendy **poza sandboxem**. W auto mode może się to stać bez pytania. Zabezpieczenie: `allowUnsandboxedCommands: false`.
- Narzędzie Read czyta poświadczenia mimo listy ukrytych. Potrzebne są reguły `deny`.
- Hooki i lokalne MCP z repozytorium działają z pełnymi uprawnieniami.
- Gdy sandbox nie wystartuje (np. przez AppArmor na Ubuntu), komendy mogą wykonać się bez niego.

**Docker**
- `/var/run/docker.sock` lub `--privileged` w kontenerze dają agentowi **roota na hoście**.
- Grupa `docker`, potrzebna IDE, też jest w praktyce równoważna rootowi.
- Pełny dostęp do sieci, a więc wyciek kodu i tokenów dokądkolwiek, łącznie z siecią LAN.
- `NET_ADMIN` z sudo pozwala agentowi wyłączyć firewall.
- Montowanie `$HOME` lub `~/.claude` z hosta daje dostęp do kluczy i tokena, a także możliwość dopisania hooka, który wykona się na hoście.
- Wspólne jądro: luka w jądrze albo w runc pozwala uciec z kontenera.

**`sbx`**
- W trybie bezpośrednim agent w YOLO zmienia pliki hosta bez etapu przeglądu, także `.git/hooks`, których nie widać w diffie.
- Polityka `balanced` przepuszcza szerokie domeny (np. `*.googleapis.com`), które mogą posłużyć do wycieku.
- Proxy ukrywa klucz, ale agent nadal **może go używać** w każdym dozwolonym zapytaniu.
- Młody produkt: zmiany CLI, zależność od konta Docker, VM bez swapu (procesy zabijane przy braku pamięci).

## 4. Praca z IDE

| | VS Code | PyCharm |
|---|---|---|
| `sbx` | Remote-SSH na `<nazwa>.sbx` (05) | lokalnie + `ssh <nazwa>.sbx` w terminalu; w wersji płatnej Remote Development (06) |
| Docker | Dev Containers: Attach / Reopen in Container (07) | lokalnie + `docker exec`; w wersji płatnej interpreter Docker i Dev Containers (07) |

Zagrożenia związane z IDE:
- **`devcontainer.json`:** `initializeCommand` uruchamia się **na hoście**. Agent może ten plik zmienić, a zmiana zadziała przy następnym otwarciu projektu.
- **Dev Containers przekazują poświadczenia z hosta:** agenta SSH i pomocnika poświadczeń gita.
- **Rozszerzenie lub wtyczka Claude Code zainstalowana lokalnie** uruchamia agenta **na hoście**. Instaluj je po stronie zdalnej.
  - **VS Code:** w oknie zdalnym (`SSH: <nazwa>.sbx`, kontener) lokalna kopia jest wyłączona i działa tylko kopia zdalna. Ryzyko to uruchomienie agenta w **oknie lokalnym** z tym samym projektem. Przed startem sprawdź lewy dolny róg albo `whoami` w terminalu (w `sbx`: `agent`).
  - **PyCharm:** w Remote Development wtyczki działają po stronie zdalnej (wersja płatna). Przy projekcie otwartym lokalnie wtyczka **zawsze** uruchamia agenta na hoście. Wtedy agenta uruchamiaj tylko przez `ssh <nazwa>.sbx` / `docker exec` w terminalu, a wtyczkę wyłącz dla projektu.
- **Testy uruchamiane z IDE na hoście** wykonują kod zmieniony przez agenta poza izolacją.

## 5. Zagrożenia wspólne dla wszystkich trybów

1. **Wyciek przez dozwolone kanały.** Żadna izolacja nie zatrzyma danych wysłanych do dozwolonej domeny (PR, gist, issue).
2. **Zatruty katalog roboczy.** `.git/hooks`, `Makefile`, `conftest.py`, konfiguracja CI, `.claude/`, `.vscode/` i `.idea/` przenoszą atak na hosta, gdy sam coś uruchomisz.
3. **`pip install` uruchamia cudzy kod** (`setup.py`, pliki `.pth`). Venv trzymaj w izolacji (w `sbx`: `/opt/venv`, plik 01). Przypinaj wersje z hashami i przeglądaj zmiany zależności.
4. **Token z `/login`.** W Dockerze jest czytelny dla agenta. W `sbx` token nie trafia do VM: logowanie OAuth odbywa się po stronie hosta, a `~/.claude/.credentials.json` w sandboxie zawiera tylko wartość zastępczą (sprawdzone na stacji referencyjnej, 2026-12-14). Wyjątek: kit z `passthrough: true`. Klucz API przez `sbx secret set anthropic` jest ukryty tak samo. W obu przypadkach agent nadal **może używać** poświadczeń w zapytaniach do API.
5. **Tokeny o szerokim zakresie.** Dawaj agentowi tokeny o wąskim zakresie i krótkiej ważności.

## 6. Rekomendacja

- **Zaufane repozytorium, praca interaktywna:** `/sandbox` + reguły `deny` dla Read + `denyWrite` dla `.git` + `allowUnsandboxedCommands: false`.
- **CI lub środowisko zespołowe:** Docker rootless, bez socketu Dockera, z firewallem egress i minimalnymi montowaniami.
- **Obcy kod lub agent bez nadzoru:** `sbx --clone` + zawężona polityka sieci + przegląd przez git (plik 04) przed przyjęciem zmian.
- Warstwy można łączyć: `/sandbox` wewnątrz `sbx` lub kontenera łapie pomyłki, a VM lub kontener zatrzymuje skutki ataku.

---

**Szczegóły:**
[01 wymagania](01-wymagania.md) ·
[02 konto i telemetria](02-konto-logowanie-telemetria.md) ·
[03 pierwsze uruchomienie](03-pierwsze-uruchomienie.md) ·
[04 przegląd zmian](04-przeglad-zmian-agenta.md) ·
[05 VS Code + sbx](05-vscode.md) ·
[06 PyCharm + sbx](06-pycharm.md) ·
[07 IDE + Docker](07-ide-docker.md)

**Źródła:**
[Claude Code – sandboxing](https://code.claude.com/docs/en/sandboxing) ·
[Claude Code – sandbox reference](https://code.claude.com/docs/en/sandbox-reference.md) ·
[Docker Sandboxes – docs](https://docs.docker.com/ai/sandboxes/) ·
[Docker Sandboxes – security](https://docs.docker.com/ai/sandboxes/security/) ·
[Docker Sandboxes – integrations](https://docs.docker.com/ai/sandboxes/integrations/)
