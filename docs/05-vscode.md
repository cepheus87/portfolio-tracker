# 5. Połączenie VS Code z sandboxem

Sprawdzone na stacji referencyjnej (Ubuntu 24.04, VS Code ze snap, `sbx` v0.56.0,
2026-12-11). Źródła: <https://docs.docker.com/ai/sandboxes/integrations/>,
<https://docs.docker.com/ai/sandboxes/integrations/vscode/>.

Efekt końcowy: edytor działa na hoście, a **pliki, terminal i rozszerzenia działają w sandboxie**.

---

## 5.1. Jak to działa

- W sandboxie **nie działa serwer SSH**. Połączenia SSH obsługuje daemon `sbx` na hoście.
- Nie ma kluczy SSH. Dostęp działa, **dopóki jesteś zalogowany** (`sbx login`).
- Połączenie z zatrzymanym sandboxem uruchamia go automatycznie.
- SSH **nie przekazuje** zmiennych środowiskowych z hosta. Klucze ustawia się przez
  `sbx secret set`, a nie przez `export`.

## 5.2. Konfiguracja (jednorazowo)

```bash
# 1. konfiguracja SSH dla sandboxów (powtórz po każdej aktualizacji sbx)
sbx setup ssh

# 2. rozszerzenie Remote - SSH w VS Code
code --install-extension ms-vscode-remote.remote-ssh
```

`sbx setup ssh` dopisuje do `~/.ssh/config` zarządzany blok
(`# >>> docker sandboxes (managed) >>>` … `# <<< docker sandboxes (managed) <<<`)
z regułą dla wszystkich nazw `*.sbx`. **Nie edytuj go ręcznie.**

## 5.3. Nazwa hosta: skąd się bierze i jak ją sprawdzić

**Adres SSH = nazwa sandboxa + `.sbx`**

| Część | Skąd |
|-------|------|
| `demo` | nazwa sandboxa nadana przez `--name demo` |
| `.sbx` | stała końcówka obsługiwana przez blok z `sbx setup ssh` |

Lista sandboxów (kolumna `SANDBOX`):

```bash
sbx ls
# SANDBOX   AGENT    STATUS      WORKSPACE
# demo      claude   ● running   /home/tombed/temp/sandbox/demo-repo
```

Widok interaktywny: `sbx tui`.

Dobre praktyki:

- zawsze nadawaj nazwę przez `--name` (np. `--name fix-rabat`); bez tego `sbx` wygeneruje nazwę sam,
- po `sbx rm <nazwa>` adres `<nazwa>.sbx` przestaje działać.

## 5.4. Test połączenia z terminala

```bash
ssh demo.sbx 'pwd; whoami'
# /home/tombed/temp/sandbox/demo-repo
# agent
```

## 5.5. Połączenie z VS Code

1. `Ctrl+Shift+P` → **Remote-SSH: Connect to Host...**
2. **Wpisz ręcznie** `demo.sbx` (samą nazwę, bez `ssh`) i naciśnij Enter.
   Host nie pojawi się na liście, bo konfiguracja używa wzorca `*.sbx`.
3. Jeśli zapyta o system, wybierz **Linux**.
4. Pierwsze połączenie trwa dłużej: VS Code instaluje swój serwer w sandboxie.
5. W lewym dolnym rogu pojawi się **`SSH: demo.sbx`**.

> **Uwaga:** jeśli pojawi się pytanie *„Select SSH configuration file to update”*,
> naciśnij **Esc**. To okno dotyczy dodawania nowego hosta („Add New SSH Host”).
> Ręczny wpis `Host demo.sbx` może nałożyć się na zarządzany blok `sbx` i zepsuć połączenie.

## 5.6. Gdzie są pliki

Po połączeniu VS Code otwiera **puste okno**, bez folderu.

1. **File → Open Folder...** (`Ctrl+K Ctrl+O`)
2. Wyczyść ścieżkę (domyślnie może być `/home/agent/`) i wpisz ścieżkę projektu, np.:
   ```
   /home/tombed/temp/sandbox/demo-repo/
   ```
3. **OK**; na pytanie o zaufanie do autorów: **Yes**.

Gdzie leży workspace w sandboxie:

| Tryb | Ścieżka w sandboxie | Zawartość |
|------|---------------------|-----------|
| bezpośredni (`sbx run claude <katalog>`) | ta sama co na hoście | **pliki hosta** (zmiany widoczne od razu w obie strony) |
| `--clone` | ta sama co na hoście | **prywatny klon agenta**; oryginał tylko do odczytu w `/run/sandbox/source` |
| bez workspace | `/home/agent/workspace` | pliki tylko w sandboxie |

> **Pułapka w trybie `--clone`:** ta sama ścieżka na hoście i w sandboxie pokazuje
> **różną zawartość**. Okno `SSH: demo.sbx` pokazuje wersję agenta, a lokalne okno
> pokazuje wersję hosta. Patrz na lewy dolny róg VS Code.

Szczegóły sandboxa (workspace, montowania, polityki):

```bash
sbx inspect demo
```

Ponowne otwarcie: **File → Open Recent** → `demo-repo [SSH: demo.sbx]`.

## 5.7. Claude Code w terminalu VS Code

Terminal w oknie `SSH: demo.sbx` (`` Ctrl+` ``) działa **w sandboxie**:

| Polecenie | Działanie |
|-----------|-----------|
| `claude` | nowa sesja |
| `claude -c` | kontynuacja poprzedniej rozmowy |
| `claude --dangerously-skip-permissions` | tryb autonomiczny, jak przy `sbx run` |

- `sbx run` sam dodaje `--dangerously-skip-permissions`. Przez SSH uruchamiasz zwykłe
  `claude`, więc **agent pyta o zgodę** przy edycji plików i poleceniach.
- Logowanie (`/login`) obowiązuje w całym sandboxie, więc działa także przez SSH. Sam token
  zostaje na hoście, a w sandboxie jest tylko wartość zastępcza
  (patrz [02-konto-logowanie-telemetria.md](02-konto-logowanie-telemetria.md), punkt 2.2).
- W trybie `--clone` commity z tej sesji również trafiają tylko do klonu agenta.
  Przegląd: [04-przeglad-zmian-agenta.md](04-przeglad-zmian-agenta.md).

## 5.8. Rozszerzenie Claude Code for VS Code w sandboxie

Komunikat:

> *This extension is disabled in this workspace because it is defined to run in the
> Remote Extension Host. Please install the extension in 'SSH: demo.sbx' to enable.*

oznacza, że rozszerzenie zainstalowano **lokalnie (na hoście)**, a ono musi działać
**po stronie zdalnej**, tam gdzie są pliki i terminal.

| Strona | Gdzie | Co działa |
|--------|-------|-----------|
| Local (UI) | host | okno, motywy, skróty |
| Remote (Extension Host) | sandbox | pliki, terminal, większość rozszerzeń (w tym Claude Code) |

Instalacja:

1. W oknie `SSH: demo.sbx`: **Extensions** (`Ctrl+Shift+X`).
2. Wyszukaj **Claude Code for VS Code**.
3. Kliknij **„Install in SSH: demo.sbx”**.
4. Rozszerzenie pojawi się w sekcji **SSH: DEMO.SBX - INSTALLED**.

- Rozszerzenie jest instalowane w sandboxie (`~/.vscode-server/extensions`) i znika po `sbx rm`.
- Dzięki temu agent z rozszerzenia działa w izolacji, a nie na hoście.

**Gdy instalacja się nie udaje:** polityka sieci (`balanced`/`deny-all`) może blokować
Marketplace w sandboxie. 
**Nie testowane!** : Wtedy w ustawieniach VS Code włącz
`remote.downloadExtensionsLocally`: host pobierze rozszerzenie i prześle je do sandboxa.

---

## 5.9. Rozwiązywanie problemów

| Objaw | Rozwiązanie |
|-------|-------------|
| *Select SSH configuration file to update* | Esc; użyj **Connect to Host** i wpisz samą nazwę `demo.sbx` |
| Puste okno po połączeniu | **File → Open Folder** i podaj ścieżkę projektu |
| Folder otwiera się w `/home/agent` | wpisz ścieżkę projektu ręcznie |
| Rozszerzenie „disabled in this workspace” | **Install in SSH: <nazwa>.sbx** |
| `Host key verification failed` / błąd `KnownHostsCommand` | usuń z `~/.ssh/config` blok między znacznikami `docker sandboxes (managed)` (razem ze znacznikami), uruchom `sbx setup ssh`, połącz ponownie |
| Pętla ponownego łączenia (macOS) | w ustawieniach VS Code: `remote.SSH.useLocalServer` = `false` |
| Połączenie odrzucone | sprawdź `sbx diagnose` (zalogowanie, daemon) |
