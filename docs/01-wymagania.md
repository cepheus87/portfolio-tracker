# 1. Wymagania do uruchamiania lokalnych Docker Sandboxes

Źródło: <https://docs.docker.com/ai/sandboxes/install/>, stan na 2026-12-11.

Lokalny sandbox to **osobna mikro-maszyna wirtualna (microVM)**, a nie zwykły kontener.
Dlatego najważniejszym wymaganiem jest sprzętowa wirtualizacja dostępna dla użytkownika.

---

## Linux: checklista

| # | Wymaganie | Jak sprawdzić | Oczekiwany wynik |
|---|-----------|---------------|------------------|
| 1 | Ubuntu **24.04 lub nowsze** | `grep -E 'PRETTY_NAME' /etc/os-release` | `Ubuntu 24.04...` lub nowsze |
| 2 | Architektura 64-bit: x86_64 (Intel/AMD) lub arm64 | `uname -m` | `x86_64` lub `aarch64` |
| 3 | Wirtualizacja sprzętowa w CPU włączona (BIOS/UEFI) | `grep -Ec '(vmx\|svm)' /proc/cpuinfo` | liczba > 0 (na x86) |
| 4 | Załadowany moduł KVM | `lsmod \| grep kvm` | `kvm_intel`, `kvm_amd`, `kvm_arm64` lub `kvm` |
| 5 | Urządzenie `/dev/kvm` istnieje | `ls -l /dev/kvm` | plik znakowy, grupa `kvm` |
| 6 | Użytkownik w grupie `kvm` | `id` | na liście grup jest `kvm` |
| 7 | Maszyna fizyczna **albo** VM z zagnieżdżoną wirtualizacją | `systemd-detect-virt` | `none`; jeśli to VM, musi mieć włączony nested virtualization |
| 8 | Wolne miejsce na dysku | `df -h ~` | zalecany zapas kilkudziesięciu GB (patrz uwagi) |
| 9 | Pamięć RAM | `free -h` | zapas na VM każdego sandboxa |
| 10 | Konto Docker (logowanie przez `sbx login`) | po instalacji: `sbx login` | zalogowano |

Jeśli w pkt 4 wynik jest pusty, uruchom diagnostykę: `kvm-ok` (pakiet `cpu-checker`).

### Naprawa pkt 6: brak grupy `kvm`

```bash
sudo usermod -aG kvm $USER
# następnie wyloguj się i zaloguj ponownie, albo w bieżącej powłoce:
newgrp kvm
```

> **Pułapka:** na Ubuntu z sesją graficzną `/dev/kvm` często ma ACL dla lokalnie
> zalogowanego użytkownika (`getfacl /dev/kvm` pokazuje `user:<login>:rw-`).
> Wtedy KVM działa, mimo że użytkownik nie jest w grupie `kvm`. Ten dostęp
> **znika przy logowaniu przez SSH lub uruchomieniu w tle**, dlatego i tak dodaj
> użytkownika do grupy.

### Uwagi

- **Dystrybucje pochodne** (Linux Mint, Pop!_OS itp.) nie są testowane ani wspierane.
  Skrypt instalacyjny może na nich ustawić złe repozytorium.
- Inne dystrybucje: instalacja ręczna według repozytorium `docker/sbx-releases`.
  Docker nie gwarantuje wsparcia.
- **Dysk:** każdy sandbox ma własną VM, własny daemon Dockera i własny cache obrazów.
  Sandboxy nie współdzielą warstw, a dysk każdego z nich rośnie z czasem.
  Nieużywane sandboxy usuwaj przez `sbx rm <nazwa>`.
- Docker Engine na hoście **nie jest wymagany** do lokalnych sandboxów, bo sandbox ma
  własny daemon. Potrzebny jest tylko pakiet `sbx`.

### Instalacja (Ubuntu)

```bash
# tylko sbx (gdy Docker Engine jest już zainstalowany albo niepotrzebny):
curl -fsSL https://get.docker.com | sudo REPO_ONLY=1 sh
sudo apt install docker-sbx

# albo sbx razem z Docker Engine:
curl -fsSL https://get.docker.com | sudo SBX=1 sh

# logowanie (otwiera przeglądarkę; dla CI/headless użyj Personal Access Token):
sbx login
```

---

## Windows

| # | Wymaganie |
|---|-----------|
| 1 | **Windows 11**, 64-bit, procesor Intel lub AMD (Windows na ARM nie jest wymieniony) |
| 2 | Włączona funkcja **Windows Hypervisor Platform** |
| 3 | Klient OpenSSH, jeśli będzie używana integracja z edytorem przez SSH |

```powershell
# PowerShell jako administrator:
Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -All

# instalacja dla bieżącego użytkownika:
winget install -h Docker.sbx

# instalacja dla wszystkich użytkowników (MSI ze strony wydań sbx):
msiexec.exe /i DockerSandboxesMachine.msi /quiet
```

### Wniosek: Docker Desktop prawdopodobnie nie jest potrzebny

- Dokumentacja instalacji na Windows wymienia tylko `sbx` (winget/MSI) i
  Windows Hypervisor Platform. **Docker Desktop nie jest wśród wymagań.**
- `sbx` sam uruchamia microVM przez Windows Hypervisor Platform. W każdej VM działa
  **osobny daemon Dockera, zarządzany przez `sbx`**, więc agent może używać
  `docker build`/`docker run` wewnątrz sandboxa bez Dockera na hoście.
- Nadal wymagane: konto Docker (`sbx login`) oraz dostęp do modelu AI
  (klucz API lub subskrypcja).

> **Status:** wniosek wyprowadzony z dokumentacji (brak Docker Desktop w wymaganiach
> plus architektura z własnym daemonem), **niepotwierdzony wprost ani testem**.
> Do weryfikacji na czystym Windows 11 bez Docker Desktop.


---

## Zalecenia: venv w sbx

- Twórz venv **w VM, poza katalogiem projektu** (np. `/opt/venv`), a nie jako `.venv` w repozytorium. Instalacja będzie szybsza, a kod zainstalowany w VM nie trafi na hosta.
  - uv + `pyproject.toml`: `UV_PROJECT_ENVIRONMENT=/opt/venv uv sync`
  - `requirements.txt`: `uv venv /opt/venv && uv pip install --python /opt/venv/bin/python -r requirements.txt`
- Cache trzymaj na tym samym dysku VM: `UV_CACHE_DIR=/opt/uv-cache`.
- Zmienne ustaw w `~/.claude/settings.json` **w VM** (`"env": {...}`), nie w repozytorium.
- Przypinaj wersje z hashami (`--require-hashes`). W polityce sieci (`sbx policy`) dopuść tylko potrzebne indeksy (PyPI).
- Po sesji przejrzyj zmiany w `requirements.txt` / `uv.lock`. Po `sbx rm` venv znika, więc odtwórz go z lockfile.
