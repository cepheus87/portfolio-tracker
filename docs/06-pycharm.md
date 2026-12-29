# 6. PyCharm a sandbox

**Nie testowane.** Opis oparty na dokumentacji `sbx` i JetBrains, stan na 2026-12-14.
Dokumentacja `sbx` nie wymienia PyCharma ani innych IDE JetBrains. Mówi tylko, że
`<nazwa>.sbx` działa jak zwykły host SSH. Źródła: na końcu pliku.

Przykłady zakładają sandbox o nazwie `demo` (adres `demo.sbx`, patrz
[05-vscode.md](05-vscode.md), punkt 5.3) i jednorazowo wykonane `sbx setup ssh`.

---

## 6.1. Wariant podstawowy: projekt lokalnie, agent w sandboxie (każda wersja PyCharma)

PyCharm działa na hoście i otwiera **te same pliki**, które w trybie bezpośrednim
widzi sandbox. Agent działa w sandboxie, a PyCharm służy do podglądu i przeglądu zmian.

| Co | Gdzie działa |
|----|--------------|
| okno IDE, indeksowanie, podpowiedzi | host |
| interpreter i venv w IDE | host (osobny venv hosta) |
| agent (Claude Code), jego komendy | sandbox |

### Kroki

1. Uruchom sandbox w trybie bezpośrednim:
   ```bash
   sbx run claude --name demo /home/tombed/temp/sandbox/demo-repo
   ```
2. W PyCharmie: **File → Open** i wybierz ten sam katalog na hoście.
3. Terminal w PyCharmie (`Alt+F12`):
   ```bash
   ssh demo.sbx
   cd /home/tombed/temp/sandbox/demo-repo
   claude          # agent pyta o zgodę; autonomicznie: claude --dangerously-skip-permissions
   ```
4. Zmiany agenta pojawiają się w edytorze od razu. Do przeglądu przydają się
   **Git → Commit** (diff) i **Local History** (`Alt+Shift+C` / menu VCS).

### Interpreter w PyCharmie

- PyCharm używa **venv na hoście**, np. `.venv` zbudowanego z lockfile.
- Agent używa **osobnego venv w VM** (`/opt/venv`, patrz [01-wymagania.md](01-wymagania.md),
  sekcja „Zalecenia: venv w sbx”). Oba środowiska powstają z tego samego lockfile.
- Testy uruchamiane z PyCharma działają **na hoście, poza izolacją**. Przed uruchomieniem
  przejrzyj zmiany agenta, zwłaszcza w `requirements.txt` / `uv.lock`, `conftest.py` i `.git/hooks`.

### Pułapki

> **Wtyczka Claude Code dla JetBrains działa na hoście.** W tym wariancie uruchamia
> agenta lokalnie, **poza sandboxem**. Agenta uruchamiaj tylko w terminalu przez `ssh demo.sbx`.

- **Tryb `--clone`:** PyCharm pokazuje pliki hosta, a agent pracuje na swoim klonie.
  Zmian agenta w edytorze nie zobaczysz. Przegląd: [04-przeglad-zmian-agenta.md](04-przeglad-zmian-agenta.md).
- **Integracja terminala:** według wpisu z grudnia 2026 jedna z ostatnich wersji `sbx`
  zmieniła obsługę terminala (mysz, schowek), przez co zepsuła się integracja z terminalem
  IDE JetBrains. Jeśli w terminalu PyCharma `sbx run` albo sesja `ssh` działa dziwnie,
  uruchom ją w zwykłym terminalu systemowym.

---

## 6.2. Tylko płatna wersja PyCharm (Pro)

Poniższe warianty wymagają funkcji dostępnych tylko w płatnej wersji: Remote Development
i interpretera przez SSH.

### Ustawienie wspólne: klient OpenSSH

Wbudowany klient SSH JetBrains obsługuje tylko część opcji z `~/.ssh/config`.
`ProxyCommand` działa, ale wsparcia dla `KnownHostsCommand`, z którego korzysta `sbx`,
nie znalazłem w dokumentacji. Dlatego:

- w ustawieniach połączenia SSH wybierz backend **OpenSSH** (używa systemowego `ssh`), albo
- **Settings → Advanced Settings → SSH → Configuration files parser: OpenSSH**.

Host zawsze wpisuj ręcznie: `demo.sbx`, użytkownik `agent`. Na liście się nie pojawi,
bo konfiguracja `sbx` używa wzorca `*.sbx`.

> **Nie dopisuj** ręcznie `Host demo.sbx` w `~/.ssh/config`, żeby obejść ograniczenia
> klienta JetBrains. Taki wpis może nałożyć się na zarządzany blok `sbx`
> (patrz [05-vscode.md](05-vscode.md), punkt 5.5).

### 6.2.1. Remote Development (odpowiednik VS Code Remote-SSH)

Na hoście działa tylko okno (klient), a backend PyCharma (indeksowanie, terminal,
interpreter, wtyczki) działa **w sandboxie**.

1. **File → Remote Development → SSH** (albo JetBrains Gateway) → **New Connection**.
2. Host: `demo.sbx`, użytkownik: `agent`, backend SSH: OpenSSH.
3. Wybierz wersję IDE i katalog projektu, np. `/home/tombed/temp/sandbox/demo-repo`.
4. Pierwsze połączenie trwa długo, bo PyCharm pobiera backend do sandboxa.
5. Interpreter: `/opt/venv/bin/python`.

Pułapki:

- **Polityka sieci:** backend IDE (około 1 GB) i wtyczki pobierają się z serwerów JetBrains,
  więc ich domeny muszą być dozwolone w `sbx policy`.
- **Pamięć:** backend potrzebuje kilku GB RAM w VM, która nie ma swapu. Backend, agent i
  kompilacja razem mogą wyczerpać pamięć i proces zostanie zabity.
- Backend i wtyczki znikają po `sbx rm`, więc przy każdym nowym sandboxie pobierają się od nowa.
- Wtyczka Claude Code zainstalowana w backendzie działa **w sandboxie**, czyli tak, jak powinna.

### 6.2.2. Lokalny PyCharm z interpreterem SSH w sandboxie

IDE działa na hoście, a uruchamianie, testy i debugowanie idą przez SSH do interpretera w sandboxie.

1. **Settings → Project → Python Interpreter → Add Interpreter → On SSH**.
2. Host: `demo.sbx`, użytkownik: `agent`, backend OpenSSH.
3. Interpreter: `/opt/venv/bin/python`.
4. Mapowanie ścieżek: w trybie bezpośrednim **ta sama ścieżka** po obu stronach.
   Wyłącz automatyczne przesyłanie plików, bo pliki są już wspólne.

Pułapki:

- **SFTP — niewiadoma:** PyCharm przesyła pomocnicze skrypty do zdalnego interpretera przez SFTP.
  Dokumentacja `sbx` nie wspomina o SFTP, więc ten wariant może nie działać.
- **Tryb `--clone`:** nie używaj. Lokalne pliki to wersja hosta, a interpreter widzi klon agenta.
- Kod uruchamiany tym interpreterem działa w sandboxie, a nie na hoście, co jest zaletą
  w porównaniu z wariantem 6.1.

---

## 6.3. Rozwiązywanie problemów (spodziewane, nie testowane)

| Objaw | Rozwiązanie |
|-------|-------------|
| `Host key verification failed` w PyCharmie, a `ssh demo.sbx` w terminalu działa | przełącz backend SSH / parser konfiguracji na **OpenSSH** |
| Host `demo.sbx` nie pojawia się na liście | wpisz go ręcznie |
| Pobieranie backendu IDE zawiesza się lub kończy błędem | dodaj domeny JetBrains do `sbx policy` |
| Backend lub agent zabity w trakcie pracy | za mało RAM w VM; zamknij inne procesy albo zwiększ pamięć sandboxa |
| Dziwne zachowanie terminala JetBrains z `sbx` | uruchom `sbx run` / `ssh` w terminalu systemowym |
| Interpreter SSH nie daje się dodać (błąd przesyłania plików) | prawdopodobnie brak SFTP; użyj wariantu 6.1 lub 6.2.1 |

---

## Źródła

- [Docker Sandboxes – Editor and app integrations](https://docs.docker.com/ai/sandboxes/integrations/)
- [sbx-zero-to-hero – SSH access (wzmianka o JetBrains Gateway)](https://github.com/baby-whales-pod/sbx-zero-to-hero-codex-edition/blob/main/08-01.ssh-access.md)
- [Medium – Autonomous coding agents with Docker Sandboxes, part 2 (terminal JetBrains)](https://medium.com/@aschetinin/on-the-way-to-autonomous-coding-agents-with-docker-sandboxes-part-2-0693256d7b58)
- [JetBrains – Create SSH configurations (backend OpenSSH, obsługiwane opcje)](https://www.jetbrains.com/help/idea/create-ssh-configurations.html)
- [YouTrack IJPL-63089 – ograniczona obsługa opcji OpenSSH](https://youtrack.jetbrains.com/projects/IJPL/issues/IJPL-63089/ProxyJump-not-supported)
