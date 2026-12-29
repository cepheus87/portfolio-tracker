# 4. Przegląd zmian wprowadzonych przez agenta (tryb `--clone`)

Sprawdzone na stacji referencyjnej (`sbx` v0.56.0, 2026-12-11) na repozytorium `demo-repo`
i sandboxie `demo`, uruchomionym przez:

```bash
cd demo-repo
sbx run --clone --name demo claude .
```

---

## 4.1. Dlaczego „nie widać zmian” w katalogu projektu

W trybie `--clone`:

1. Katalog projektu na hoście jest dla agenta **tylko do odczytu**
   (montowany w sandboxie jako `/run/sandbox/source:ro`).
2. Agent pracuje na **prywatnym klonie wewnątrz VM**, pod tą samą ścieżką co na hoście,
   i tam robi commity.
3. **Pliki na hoście nie zmieniają się.** Edytor na hoście nadal pokazuje stary kod.

Zmiany agenta trafiają do hosta tylko przez git, jako zdalna gałąź (podobnie jak pull request):

```
pliki w katalogu hosta   ← Twoja wersja, nietknięta
.git: main               ← Twoja gałąź
.git: sandbox-demo/main  ← wersja agenta (po git fetch)
```

`sbx` automatycznie dodaje w repozytorium hosta remote **`sandbox-<nazwa-sandboxa>`**:

```bash
git remote -v
# sandbox-demo  /sandbox/demo (fetch)
# sandbox-demo  /sandbox/demo (push)
```

> W **trybie bezpośrednim** (`sbx run claude .`, bez `--clone`) agent edytuje pliki
> hosta od razu. Nie ma wtedy etapu przeglądu przed przyjęciem zmian.

---

## 4.2. Pobranie zmian

```bash
cd demo-repo
git fetch sandbox-demo
```

Przykładowy wynik:

```
From /sandbox/demo
   18a18d5..65afea7  main       -> sandbox-demo/main
   18a18d5..65afea7  main       -> refs/sandboxes/demo/main
```

- `git fetch` **nie zmienia plików**. Pobiera tylko commity do `.git`.
- Agent może pracować na `main` albo na własnej gałęzi. Listę gałęzi sprawdzisz przez:
  ```bash
  git branch -r
  ```

## 4.3. Przegląd

```bash
# commity agenta (z listą zmienionych plików)
git log --stat main..sandbox-demo/main

# różnice w kodzie
git diff main..sandbox-demo/main

# cały plik w wersji agenta, bez zmiany plików na dysku
git show sandbox-demo/main:src/kalkulator/koszyk.py

# obie linie historii naraz
git log --oneline --graph --all
```

Commity agenta mają autora w postaci `agent <agent@<sandbox>.<...>.docker.internal>`,
więc łatwo odróżnić je od własnych.

W VS Code: panel **Source Control**; wygodniej z rozszerzeniem GitLens lub Git Graph
(porównanie `main` z `sandbox-demo/main`).

## 4.4. Uruchomienie testów wersji agenta, bez zmiany katalogu roboczego

```bash
mkdir -p /tmp/review-demo
git archive sandbox-demo/main | tar -x -C /tmp/review-demo
cd /tmp/review-demo && python3 -m unittest discover -s tests -v
```

Alternatywa: testy w samym sandboxie, przez VS Code (patrz
[05-vscode.md](05-vscode.md)) lub `ssh demo.sbx '<polecenie>'`.

## 4.5. Lista kontrolna przeglądu

- [ ] Czy zmiany dotyczą tylko tego, o co prosiliśmy?
- [ ] **Czy agent nie zmienił testów zamiast kodu?** (`git diff --stat main..sandbox-demo/main -- tests/`)
- [ ] Czy nie dodał nowych zależności (`requirements.txt`, `package.json` itp.)?
- [ ] Czy testy przechodzą (4.4)?
- [ ] Czy commity są opisane zgodnie z regułami projektu (`CLAUDE.md`)?

Wynik przeglądu na `demo-repo`: 2 commity (osobny na każdy błąd), zmieniony tylko
`src/kalkulator/koszyk.py`, testy nietknięte, 3/3 testów przechodzi.

## 4.6. Przyjęcie zmian

```bash
# gdy Twój main się nie zmienił od uruchomienia agenta:
git merge --ff-only sandbox-demo/main

# gdy main poszedł dalej:
git merge sandbox-demo/main
# albo wybrane commity:
git cherry-pick <commit>
```

Dopiero ten krok zmienia pliki na dysku hosta.

## 4.7. Zapisanie zmian na nowej gałęzi, bez scalania

Zmiany agenta trafiają do lokalnego repozytorium jako **osobna gałąź**. Gałąź, od
której agent zaczął (np. `main`), pozostaje nietknięta. Przydaje się, gdy:

- zmiany mają przejść przegląd lub pull request w zespole,
- chcesz je zachować także po `sbx rm` (zdalna gałąź `sandbox-demo/*` znika razem z sandboxem),
- kilka agentów pracuje równolegle i każdy ma mieć swoją gałąź.

### Wariant A: pobranie wprost do nowej gałęzi (jedno polecenie)

```bash
git fetch sandbox-demo main:agent/demo
#                      ^^^^ ^^^^^^^^^^
#                      gałąź agenta : nowa gałąź lokalna
```

Wynik:

```
 * [new branch]      main       -> agent/demo
```

### Wariant B: gałąź z już pobranej wersji agenta

```bash
git fetch sandbox-demo
git branch agent/demo sandbox-demo/main          # tylko tworzy gałąź
# albo od razu się na nią przełącza:
git switch -c agent/demo sandbox-demo/main
```

W obu wariantach:

- `main` się nie zmienia, a pliki na dysku zmieniają się tylko po `git switch agent/demo`,
- przegląd: `git log main..agent/demo`, `git diff main..agent/demo`.

### Aktualizacja gałęzi, gdy agent pracuje dalej

```bash
git fetch sandbox-demo main:agent/demo
```

- Działa, gdy na `agent/demo` nie ma Twoich własnych commitów (przewinięcie, fast-forward).
- Nie działa, gdy jesteś akurat na gałęzi `agent/demo`. Przełącz się wtedy na inną gałąź
  albo użyj `git pull --ff-only sandbox-demo main`.

### Dalej: wysłanie do zespołu

```bash
git push -u origin agent/demo      # potem pull request agent/demo → main
```

> **Wskazówka:** można też od razu kazać agentowi pracować na własnej gałęzi, np. w
> `CLAUDE.md`: *„Pracuj na gałęzi `agent/<krótki-opis>`, nie commituj na `main`.”*
> Gałąź pojawi się wtedy jako `sandbox-demo/agent/<krótki-opis>`.

## 4.8. Odrzucenie zmian

Nic nie trzeba cofać, bo host nie został zmieniony. Usunięcie sandboxa usuwa też remote:

```bash
sbx rm demo     # usuwa VM, klon agenta i remote sandbox-demo
```
