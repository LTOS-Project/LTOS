# LTOS 0.1-lab · QEMU

[Lietuviškai](#paleidimas) · [English](#quick-start) · [ZIP](https://github.com/LTOS-Project/LTOS/releases/download/v0.1-lab/LTOS-0.1-lab-VM.zip) · [SHA-256](https://github.com/LTOS-Project/LTOS/releases/tag/v0.1-lab) · [Atsiliepimai / Feedback](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml)

## Paleidimas

Atskira lietuviška GNOME aplinka su programa „Apie LTOS“, failų tvarkykle, teksto redaktoriumi ir „LibreOffice Writer“. Tai ankstyva bandomoji versija. Naudokite išgalvotus duomenis.

1. Įdiekite [Python 3.10+](https://www.python.org/downloads/) ir [QEMU](https://www.qemu.org/download/) su `qemu-system-x86_64` bei `qemu-img`. Skirkite 6 GiB RAM pačiai VM, 4 virtualius procesorius ir vietos didėjančiam disko failui (iki 40 GiB ir papildomai apie 807 MiB bazei).
2. Atsisiųskite **LTOS-0.1-lab-VM.zip**. Palyginkite jo SHA-256 su „GitHub“ laidos reikšme. Jei skiriasi, nepaleiskite. Išskleiskite visą ZIP į vietinį aplanką, kurio kelyje nėra kablelių.
3. Atverkite išskleistą aplanką su `start.py`. Paleiskite savo sistemos failą pagal lentelę. Nenaudokite `sudo` pačiai paleidyklei.

| Sistema | Pasiruošimas | Paleidimas |
| --- | --- | --- |
| „Windows“ | Įdiekite „Python“ ir 64 bitų QEMU (įprasta vieta `C:\Program Files\qemu`) | Dukart spustelėkite `Paleisti.cmd` |
| „macOS“ su „Homebrew“ | `brew install python qemu` | Terminale `bash Paleisti.command` |
| „Ubuntu“ / „Debian“ | `sudo apt install python3 qemu-system-x86 qemu-utils qemu-system-gui` | Terminale `bash paleisti.sh` |

4. **Išsisaugokite terminale vieną kartą parodytą slaptažodį.** Palikite terminalą ir QEMU atvirus. Pirmą kartą reikia interneto. Paleidyklė atsisiunčia oficialų „Ubuntu“ atvaizdą, patikrina SHA-256 ir sukuria atskirą disko failą. Paketai diegiami VM viduje. Gali užtrukti 10–40 min. ar ilgiau. Tekstiniame prisijungimo lange nieko rašyti nereikia.
5. Sulaukite grafinio prisijungimo lango. Pasirinkite **LTOS** (naudotojas `ltos`) ir įveskite išsaugotą slaptažodį. Atverkite „Apie LTOS“. Teksto redaktoriuje išsaugokite „Žąsis.txt“ su tekstu `ąčęėįšųūž 0123456789` ir vėl atverkite. Klaviatūros išdėstymą perjungsite „Super“ ir tarpo klavišais.
6. [Praneškite, kaip sekėsi](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml). Įrašai vieši. Nesidalykite slaptažodžiu, disku, privačiais duomenimis ar žurnalais. Išjunkite VM per GNOME meniu ir palaukite, kol QEMU baigs darbą.

**Pakartotinis paleidimas.** Tas pats failas atveria tą pačią kopiją. Jei diegiant dingo ryšys, jį atkūrę paleiskite VM dar kartą. Sėkmingai įdiegę galite pridėti `--offline`, kad VM neturėtų tinklo plokštės. Pamiršę slaptažodį arba labai anksti nutraukę diegimą paleiskite iš terminalo su `--name LTOS2`, pvz., `bash paleisti.sh --name LTOS2`. Taip sukursite naują kopiją. Senosios failas išliks.

**Pašalinimas.** Išjunkite VM. Išsisaugokite reikalingus dokumentus. Pašalinkite išskleistą ZIP aplanką ir tik tas bandomąsias kopijas, kurių nebereikia. Žemiau išvardytame duomenų aplanke saugomas `LTOS.qcow2` ir bendra bazė. Bazę palikite, kol naudosite bent vieną kopiją.

## Quick start

This is an experimental Lithuanian GNOME desktop for use with sample data. The launcher uses QEMU emulation with 4 virtual CPUs, 6 GiB of RAM and a growing disk file up to 40 GiB plus the Ubuntu base. It can be slow. The ZIP contains a launcher and a configuration CD. It cannot boot from USB.

1. Install [Python 3.10+](https://www.python.org/downloads/) and [QEMU](https://www.qemu.org/download/) with `qemu-system-x86_64` and `qemu-img`. Use the table above for commands. Check the ZIP digest on the [release page](https://github.com/LTOS-Project/LTOS/releases/tag/v0.1-lab). Extract all files into a local folder with no comma in its path.
2. On Windows double-click `Paleisti.cmd`. On macOS open a terminal in the folder containing `start.py` and run `bash Paleisti.command`. On Linux run `bash paleisti.sh`. Run as your regular user.
3. **Save the password displayed once in the terminal.** Leave both windows open and stay online for the initial download (about 807 MiB plus desktop packages) and installation (10–40 minutes or longer). Wait through the text login prompt until the graphical login appears. Choose **LTOS** (username `ltos`) and use your saved password.
4. Open “Apie LTOS”. Save `Žąsis.txt` with `ąčęėįšųūž 0123456789` and reopen it. Switch layouts with Super + Space. [Report success or problems](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml) without sharing private data, logs, disks or passwords.
5. Shut down from the GNOME menu. Run the same launcher again to reuse the VM or retry after a network interruption. After installation add `--offline` for no virtual network card. For a fresh VM use `--name LTOS2` in a terminal. To remove the VM, save any work, shut down and delete its disk and the extracted ZIP folder. Keep the base image while other VMs depend on it.

## Duomenų aplankas · Data folder

- Windows · `%LOCALAPPDATA%\LTOS\0.1-lab`
- macOS · `~/Library/Application Support/LTOS/0.1-lab`
- Linux · `~/.local/share/ltos/0.1-lab` or `$XDG_DATA_HOME/ltos/0.1-lab`

## Kilmė ir surinkimas · Source and build

The launcher downloads the [Ubuntu 26.04 amd64 image](https://cloud-images.ubuntu.com/releases/26.04/release-20261129/) directly from Canonical. Its expected SHA-256 is `28e6cfe70a195c262710462f8047639f7948b48adcb4a3f1417fe1a53850ab6d`. The base is pinned. Packages fetched from the Ubuntu repositories during installation may change. The VM uses user-mode networking with no forwarded ports, no shared host directories and no shared password.

Build from the repository root with Python 3.10+ and either `hdiutil` (macOS) or `xorriso` (Linux). Use a new output directory. The configuration CD may differ between builds due to timestamps.

```sh
python3 -B desktop/build.py --out out
cp out/ltos-lab_0.1~lab3_all.deb out/LTOS-0.1-lab.deb
python3 -B vm/build.py out/LTOS-0.1-lab.deb out
python3 -B vm/pack.py out out/LTOS-0.1-lab-VM.zip
python3 -B desktop/test_desktop.py -v
python3 -I -B vm/test_start.py -v
```
