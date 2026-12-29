# 3. Pierwsze uruchomienie: od instalacji do agenta w sandboxie

Instrukcja krok po kroku, sprawdzona na stacji referencyjnej
(Ubuntu 24.04.3, `sbx` v0.56.0, 2026-12-11).

Wymagania wstępne: [01-wymagania.md](01-wymagania.md). Konto i logowanie:
[02-konto-logowanie-telemetria.md](02-konto-logowanie-telemetria.md).

---

## Krok 1. Instalacja `sbx` (Ubuntu)

```bash
curl -fsSL https://get.docker.com | sudo REPO_ONLY=1 sh
sudo apt install docker-sbx
```

Sprawdzenie:

```bash
sbx version          # np. sbx version v0.56.0 ...
```

## Krok 2. Grupa `kvm`

```bash
sudo usermod -aG kvm $USER
```

**Wyloguj się i zaloguj ponownie** (albo otwórz nową sesję). Uruchomione wcześniej
terminale nie widzą nowej grupy.

```bash
id | grep kvm        # w NOWEJ sesji: kvm musi być na liście
```

## Krok 3. Diagnostyka

```bash
sbx diagnose
```

Przed logowaniem normalny jest jeden błąd: `✗ Daemon — not reachable`.
Pozostałe kluczowe punkty powinny być zielone:

```
✓ Virtualization — supported  (/dev/kvm is accessible)
✓ mkfs.erofs / mkfs.ext4 — found
✓ Root user — not running as root
✓ Disk space — ...
```

## Krok 4. Logowanie do konta Docker

```bash
sbx login
```

- Otwiera przeglądarkę. Konto Docker można założyć w tym samym kroku (darmowe).
- Poczekaj, aż terminal potwierdzi zalogowanie.

## Krok 5. Start daemona

Na stacji referencyjnej daemon **nie wystartował sam** po zalogowaniu:

```bash
sbx daemon start
```

> Uruchamiaj w sesji, która ma już grupę `kvm` (patrz krok 2).

## Krok 6. Globalna polityka sieci (jednorazowo)

Bez tego kroku `sbx diagnose` pokazuje `✗ Global network policy — not initialized`.

```bash
sbx policy init balanced
```

| Polityka | Co pozwala agentowi |
|----------|---------------------|
| `allow-all` | cały internet |
| **`balanced`** (zalecana) | typowy ruch deweloperski: API modeli AI, rejestry pakietów |
| `deny-all` | nic; domeny dodaje się ręcznie: `sbx policy allow network <host>:443` |

Zmiany później: `sbx policy allow` / `sbx policy deny` / `sbx policy rm`.
Od zera: `sbx policy reset`.

> Filtr działa po **nazwie hosta** (TLS SNI / HTTP Host), a nie po adresie IP. W rzadkich
> przypadkach zablokowany host, który ma ten sam adres IP co dozwolony, może być
> osiągalny (szczegóły: `sbx policy --help`).

## Krok 7. Kontrola końcowa

```bash
sbx diagnose
```

Oczekiwane:

```
✓ Daemon — healthy
✓ Authentication — authenticated
✓ Global network policy — initialized (balanced)
```

## Krok 8. Dostęp do modelu AI

Jedna z dwóch opcji:

| Opcja | Kiedy | Jak |
|-------|-------|-----|
| A. Klucz API | masz klucz Anthropic API | `sbx secret set anthropic` (przed startem) |
| B. Subskrypcja Claude | masz Claude Pro/Max, brak klucza | `/login` w Claude Code **wewnątrz sandboxa** (krok 10) |

Lista zapisanych sekretów: `sbx secret ls`.

---

## Krok 9. Jaki obraz zostanie użyty

`sbx run claude` zamienia nazwę agenta na kit **`docker.io/sbx/claude:latest`**
(chyba że ustawiono `kit.shortcuts.claude` w `sbx settings`).

Podgląd bez uruchamiania:

```bash
sbx kit inspect docker.io/sbx/claude:latest
```

Wynik na 2026-12-11 (skrót):

| Pole | Wartość |
|------|---------|
| Opis | *Anthropic's Claude Code agent on Docker Hardened Images* |
| Schemat | kit v3 |
| Platformy | `linux/amd64`, `linux/arm64` |
| Domyślne flagi | `--dangerously-skip-permissions` |
| Kontekst agenta | `/home/agent/.claude/CLAUDE.md` (własny w sandboxie, nie ten z hosta) |
| Parametry | `model`, `reasoningEffort` |

- Obraz jest budowany w pipeline **Docker Hardened Images** (adnotacja
  `com.docker.dhi.build.id` w manifeście).
- Weryfikacja pochodzenia:
  ```bash
  sbx kit provenance docker.io/sbx/claude:latest
  sbx kit verify docker.io/sbx/claude:latest
  ```
- Ustawienia bezpieczeństwa kitów (`sbx settings ls`):
  - `kit.allowedSources = ["docker.io/","dhi.io/"]`: kity tylko z tych źródeł,
  - `kit.requireSignature = false`: w firmie warto ustawić `true`.
- `:latest` się zmienia. Do powtarzalnych środowisk przypinaj wersję, np.
  `sbx run docker.io/sbx/claude:2.1.267 ...`.

---

## Krok 10. Pierwszy agent (tryb `--clone`)

Repozytorium testowe: `demo-repo/` (kalkulator koszyka z dwoma celowymi błędami;
testy: `python3 -m unittest discover -s tests -v`).

```bash
cd demo-repo
sbx run --clone --name demo claude .
```

- Pierwszy start trwa dłużej: pobieranie kitu i tworzenie VM.
- **`--clone`**: repozytorium hosta jest dla agenta **tylko do odczytu**
  (`/run/sandbox/source`), a agent pracuje na prywatnym klonie. Twój working tree
  i gałąź `main` nie są modyfikowane.
- W repozytorium hosta automatycznie pojawia się remote **`sandbox-demo`**.

W Claude Code (wewnątrz sandboxa):

1. `/login`, jeśli wybrano opcję B z kroku 8.
2. Zadanie, np.:
   > Testy nie przechodzą. Znajdź i napraw błędy w kalkulatorze, zgodnie z CLAUDE.md.

Stan sandboxa z hosta:

```bash
sbx ls
# SANDBOX   AGENT    STATUS      WORKSPACE
# demo      claude   ● running   /home/tombed/temp/sandbox/demo-repo
```

## Krok 11. Przegląd zmian agenta (na hoście)

> Pełny opis, z wyjaśnieniem, dlaczego pliki na hoście się nie zmieniają, i z listą
> kontrolną: [04-przeglad-zmian-agenta.md](04-przeglad-zmian-agenta.md).
> Praca z VS Code: [05-vscode.md](05-vscode.md).

```bash
git fetch sandbox-demo
git branch -r                                   # gałęzie agenta
git diff main..sandbox-demo/<gałąź>             # przegląd zmian
git log main..sandbox-demo/<gałąź> --oneline    # commity agenta
```

Przyjęcie zmian, gdy są dobre:

```bash
git merge sandbox-demo/<gałąź>      # albo: git cherry-pick <commit>
```

## Krok 12. Zarządzanie sandboxem

| Polecenie | Działanie |
|-----------|-----------|
| `sbx ls` | lista sandboxów |
| `sbx run --name demo` | ponowne podłączenie do istniejącego sandboxa |
| `sbx run --name demo -- -c` | wznowienie ostatniej rozmowy Claude Code |
| `sbx exec demo <polecenie>` | polecenie w sandboxie bez wchodzenia do agenta |
| `sbx stop demo` | zatrzymanie (stan zostaje) |
| `sbx rm demo` | usunięcie VM i całej zawartości (+ remote `sandbox-demo`) |
| `sbx df` | zajętość dysku przez sandboxy |
| `sbx prune` | usunięcie wszystkich zatrzymanych sandboxów |

---

## Napotkane problemy (stacja referencyjna)

| Objaw | Przyczyna | Rozwiązanie |
|-------|-----------|-------------|
| `✗ Daemon — not reachable` po instalacji | daemon nie startuje automatycznie | `sbx login`, potem `sbx daemon start` |
| `/dev/kvm is accessible`, choć brak grupy `kvm` | ACL sesji graficznej | i tak dodaj do grupy `kvm` (krok 2) |
| `✗ Global network policy — not initialized` | brak jednorazowej konfiguracji | `sbx policy init balanced` |
| Brak klucza API | | `/login` w agencie (wymaga subskrypcji Claude Pro/Max) |
