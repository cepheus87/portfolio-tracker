# 7. VS Code i PyCharm a klasyczny kontener Docker

**Nie testowane.** Opis oparty na dokumentacji VS Code, JetBrains i Claude Code,
stan na 2026-12-14. Nazwy ustawień oznaczone *(do weryfikacji)* sprawdź w IDE.

Różnica względem `sbx` ([05-vscode.md](05-vscode.md), [06-pycharm.md](06-pycharm.md)):
IDE **nie łączy się przez SSH**, tylko przez **daemon Dockera na hoście** (`docker exec`).
Nie ma tu też osobnej VM: kontener współdzieli jądro z hostem (patrz [00-tryby-pracy.md](00-tryby-pracy.md)).

---

## 7.1. Przykładowy kontener dla agenta

Kontener uruchamiasz sam, z ograniczonymi uprawnieniami. Repozytorium montujesz pod
**tą samą ścieżką co na hoście**, co upraszcza mapowanie ścieżek w IDE (tak jak w `sbx`).

```bash
REPO=/home/tombed/temp/sandbox/demo-repo

docker run -d --name agent-demo \
  --user 1000:1000 \
  --cap-drop=ALL --security-opt no-new-privileges \
  -v "$REPO:$REPO" -w "$REPO" \
  -v claude-config-demo:/home/agent/.claude \
  <obraz-z-claude-code> sleep infinity
```

- `<obraz-z-claude-code>`: np. obraz zbudowany z referencyjnego devcontainera Anthropic.
  Podana ścieżka katalogu domowego (`/home/agent`) zależy od obrazu.
- `claude-config-demo`: osobny wolumen na logowanie Claude Code. **Nie montuj `~/.claude` z hosta.**
- **Nie montuj** `/var/run/docker.sock` ani katalogu domowego i nie używaj `--privileged`.
- Domyślnie kontener ma **pełny dostęp do sieci**. Ograniczenie ruchu wychodzącego trzeba
  dodać osobno (firewall jak w devcontainerze Anthropic albo proxy z listą dozwolonych hostów).

Agent w terminalu:

```bash
docker exec -it agent-demo bash
claude
```

---

## 7.2. VS Code

Wymagane rozszerzenie **Dev Containers**:

```bash
code --install-extension ms-vscode-remote.remote-containers
```

### Wariant A: Attach to Running Container (zalecany przy obcych repozytoriach)

1. Uruchom kontener sam (punkt 7.1).
2. `Ctrl+Shift+P` → **Dev Containers: Attach to Running Container…** → `agent-demo`.
3. Pierwsze połączenie trwa dłużej, bo VS Code instaluje swój serwer w kontenerze.
4. **File → Open Folder** → `/home/tombed/temp/sandbox/demo-repo`.
5. W lewym dolnym rogu pojawi się oznaczenie kontenera.

Plik `devcontainer.json` z repozytorium nie jest w tym wariancie wykonywany.

### Wariant B: Reopen in Container (`.devcontainer/devcontainer.json`)

1. Otwórz repozytorium lokalnie.
2. `Ctrl+Shift+P` → **Dev Containers: Reopen in Container**.
3. VS Code buduje obraz i uruchamia kontener według `devcontainer.json`.

> **Przed pierwszym użyciem przejrzyj `devcontainer.json`.** `initializeCommand` uruchamia
> się **na hoście**, a `runArgs`/`mounts` mogą dodać `--privileged`, socket Dockera albo
> katalog domowy. Szczegóły w punkcie 7.4.

### Rozszerzenie Claude Code

W oknie kontenera: **Extensions** → **Claude Code for VS Code** → **Install in Container…**.
Zainstalowane lokalnie działałoby na hoście, poza izolacją.

### Ustawienia ograniczające przekazywanie poświadczeń

Dev Containers domyślnie przenoszą do kontenera część uprawnień z hosta. Zalecane:

| Co | Jak wyłączyć |
|----|--------------|
| agent SSH (`SSH_AUTH_SOCK`) | uruchamiaj VS Code bez agenta: `env -u SSH_AUTH_SOCK code` |
| poświadczenia gita z hosta | `dev.containers.gitCredentialHelperConfigLocation`: `none` *(do weryfikacji)* |
| kopiowanie `~/.gitconfig` | `dev.containers.copyGitConfig`: `false` *(do weryfikacji)* |
| repozytorium dotfiles | nie ustawiaj `dotfiles.repository` |
| automatyczne przekierowanie portów | `remote.autoForwardPorts`: `false` |

---

## 7.3. PyCharm

### 7.3.1. projekt lokalnie, agent w kontenerze

Odpowiednik wariantu 6.1 z [06-pycharm.md](06-pycharm.md).

1. Uruchom kontener (punkt 7.1).
2. W PyCharmie: **File → Open** → ten sam katalog na hoście.
3. Terminal PyCharma (`Alt+F12`):
   ```bash
   docker exec -it agent-demo bash
   claude
   ```
4. Zmiany agenta widać w edytorze od razu (wspólny katalog). Przegląd: **Git → Commit**, **Local History**.

- Interpreter w IDE to **venv na hoście**. Testy uruchamiane z PyCharma działają poza izolacją.
- **Wtyczka Claude Code dla JetBrains działa na hoście.** Agenta uruchamiaj tylko przez `docker exec`.



---

## 7.4. Główne zagrożenia

### Dostęp IDE do Dockera

- IDE łączy się przez daemon Dockera, więc użytkownik musi mieć do niego dostęp. **Grupa
  `docker` daje w praktyce uprawnienia roota na hoście.** To dotyczy Ciebie, nie kontenera,
  ale każdy proces działający jako Ty (także wtyczka IDE) może przejąć hosta przez Dockera.
  Alternatywa: rootless Docker.

### Konfiguracja kontenera

| Zagrożenie | Skutek |
|------------|--------|
| `-v /var/run/docker.sock:...` w kontenerze | agent ma **roota na hoście** (`docker run -v /:/host …`) |
| `--privileged`, szerokie `--cap-add` | łatwa ucieczka z kontenera |
| `NET_ADMIN` + root/sudo w kontenerze | agent może **wyłączyć firewall** ruchu wychodzącego (referencyjny devcontainer daje `NET_ADMIN` dla skryptu firewalla) |
| montowanie `$HOME` lub `~/.claude` z hosta | dostęp do kluczy, tokena `/login`, możliwość dopisania hooków do ustawień Claude Code na hoście |
| brak ograniczeń sieci | wyciek kodu i tokenów dokądkolwiek, dostęp do sieci LAN i metadanych chmury |
| wspólne jądro | luka w jądrze lub runc pozwala uciec na hosta |

### `devcontainer.json` (VS Code wariant B, PyCharm Dev Containers)

- `initializeCommand` uruchamia się **na hoście**. Otwarcie obcego repozytorium przez
  „Reopen in Container” oznacza wykonanie jego kodu na Twojej maszynie.
- `runArgs`, `mounts`, `privileged`, `capAdd` mogą po cichu osłabić izolację.
- `postCreateCommand` / `postStartCommand` uruchamiają dowolny kod w kontenerze.
- **Agent może zmienić `devcontainer.json`**. Zmiana zadziała przy następnym otwarciu
  projektu, w tym `initializeCommand` na hoście. Przeglądaj diff tego pliku po każdej sesji.

### Przekazywanie poświadczeń przez IDE

- **Agent SSH:** agent w kontenerze może używać Twoich kluczy SSH (push do repozytoriów,
  logowanie na serwery), choć ich nie widzi.
- **Poświadczenia gita z hosta:** push i dostęp do prywatnych repozytoriów przez HTTPS.
- **Przekierowane porty:** usługa uruchomiona przez agenta staje się dostępna na hoście.

### Wspólny katalog projektu

Tak samo jak przy `sbx` w trybie bezpośrednim: agent może zmienić `.git/hooks`, `Makefile`,
`conftest.py`, `requirements.txt`, konfigurację CI i `.vscode/`, `.idea/`. Skutki pojawiają
się, gdy uruchomisz coś **na hoście**: testy z PyCharma, `git commit`, zadania VS Code.
Przegląd zmian: [04-przeglad-zmian-agenta.md](04-przeglad-zmian-agenta.md).

### Pliki należące do roota

Kontener działający jako root zostawia w repozytorium pliki roota, których na hoście nie
usuniesz bez `sudo`. Uruchamiaj go z `--user $(id -u):$(id -g)`.


