# LTOS 0.1-lab · darbalaukio bandymas

[English](#english) · [Atsisiųsti iš „GitHub Releases“](https://github.com/LTOS-Project/LTOS/releases) · [Pranešti bandymo rezultatą](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml)

**Skirta „Ubuntu Desktop 26.04 LTS“ su GNOME.** Viename pakete rasite programą „Apie LTOS“, „Marių“ fonus, klavišų atmintinę ir lietuviškos įvesties bandymą. Programa veikia esamame darbalaukyje. Įdiegus išlieka esama sistemos kalba, paskyros, klaviatūra ir darbalaukio fonas. Jei norite atskiros lietuviškos darbo vietos, rinkitės [virtualiosios mašinos variantą](../vm/).

## Įdiegimas

1. [Laidų puslapyje](https://github.com/LTOS-Project/LTOS/releases) pasirinkite **LTOS 0.1-lab** ir atsisiųskite **LTOS-0.1-lab.deb**. Atsisiuntimui „GitHub“ paskyros nereikia.
2. Failų tvarkyklėje atverkite aplanką su atsisiųstu paketu. Spustelėkite tuščioje vietoje dešiniuoju pelės klavišu ir atverkite terminalą šiame aplanke.
3. Vykdykite toliau pateiktas komandas. Palyginkite pirmosios komandos rezultatą su laidos SHA-256. Jei santraukos nesutampa, sustokite. APT gali prireikti interneto priklausomybėms atsisiųsti. Prieš patvirtindami peržiūrėkite siūlomus pakeitimus.

```sh
sha256sum ./LTOS-0.1-lab.deb
sudo apt install --no-remove ./LTOS-0.1-lab.deb
ltos-info
```

Jei jau naudojate vidinius `ltos-release` arba `ltos-defaults` paketus, bandykite atskiroje švarioje VM. Šis paketas skirtas atskiram diegimui. Parinktis `--no-remove` sustabdo diegimą, jei APT turėtų pašalinti kitus paketus.

## Pirmas bandymas

- Paspauskite „Super“ ir įrašykite `LTOS`. Atverkite „Apie LTOS“ (angliškoje paieškoje „About LTOS“). Skirtuke **Sistema** patikrinkite laidos paketo versiją `0.1~lab3`.
- Skirtuke **Išbandyti** peržiūrėkite „Marių“ foną. Paspaudus **Pritaikyti**, programa nustato šviesios ir tamsios veiksenų fonus ir į jūsų GNOME paskyrą prideda trūkstamus lietuvišką bei JAV klaviatūros išdėstymus. Ankstesnius išdėstymus palieka.
- Skirtuke **Klavišai** išbandykite `ąčęėįšųūž`. Klaviatūrą perjunkite viršutinėje juostoje arba paspauskite „Super“ ir tarpą. JAV išdėstymu įveskite `1234567890`.
- Skirtuke **Išbandyti** spauskite **Atkurti**. Palyginkite foną ir klaviatūrų sąrašą su būkle prieš bandymą. Užrakintų administratoriaus nuostatų programa nekeičia.
- [Parašykite, kas pavyko ir kas strigo](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml). Atsiliepimai vieši. Galite pridėti nuasmenintą `ltos-info --report` ištrauką, jei ji padeda suprasti problemą. Automatiškai suvestinė nesiunčiama.

## Atkūrimas ir pašalinimas

Prieš pašalindami paketą, kiekvienoje paskyroje, kurioje buvo pritaikytos nuostatos, pasirinkite **Išbandyti** ir **Atkurti**. Taip pat galite naudoti komandą `ltos-info --restore-profile` savo GNOME terminale be `sudo`. Paskui užverkite programą ir pašalinkite paketą.

```sh
sudo apt remove ltos-lab
```

Programa saugo ankstesnes ir pritaikytas reikšmes faile `$XDG_STATE_HOME/ltos-lab/gnome.json` (paprastai `~/.local/state/ltos-lab/gnome.json`). Atkūrimas palieka tuos nustatymus, kurių reikšmės po bandymo pasikeitė. Klaviatūrų sąrašas yra viena reikšmė. Sėkmingai atkūrus nuostatas, programa pašalina savo kopiją. Jei paketą pašalinote per anksti, įdiekite jį dar kartą, atkurkite nuostatas ir vėl pašalinkite.

## English

This single DEB is a desktop preview for **Ubuntu Desktop 26.04 LTS with GNOME**. It includes a Lithuanian GTK app, shortcuts, a text input test and light and dark wallpapers. Installation leaves your account, system language and personal preferences unchanged. For a separate Lithuanian desktop, see the [VM option](../vm/).

1. Download **LTOS-0.1-lab.deb** from [GitHub Releases](https://github.com/LTOS-Project/LTOS/releases). Open a terminal in its folder. Compare `sha256sum ./LTOS-0.1-lab.deb` with the published digest. Stop if they differ.
2. Run `sudo apt install --no-remove ./LTOS-0.1-lab.deb`. Check the proposed package changes. APT may need internet access for dependencies. Use a fresh VM if the old internal LTOS packages are already present.
3. Open **About LTOS** from GNOME or run `ltos-info`. In **Išbandyti** (Try), **Pritaikyti** (Apply) opts into the wallpapers and adds missing LT and US keyboard layouts to your GNOME account. Try `ąčęėįšųūž` under **Klavišai** (Keys), then switch layouts with Super and Space to type digits.
4. Choose **Atkurti** (Restore) in each participating GNOME account before uninstalling. Alternatively, run `ltos-info --restore-profile` as that user. The app preserves any settings that have since changed. The entire input source list counts as one setting. Close the app and run `sudo apt remove ltos-lab`.
5. [Send feedback](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml). Issues are public. Please omit personal or private data. The local report is not sent automatically.

## Surinkimas · Build

Vykdykite iš šio katalogo. Python 3.10+ standard library. Run from this directory. The optional native GNOME test uses PyGObject and an in-memory settings backend. It skips automatically when dependencies are absent.

```sh
python3 -B test_desktop.py -v
python3 -B build.py --out out
cp out/ltos-lab_0.1~lab3_all.deb out/LTOS-0.1-lab.deb
```

- `ltos apie` · `ltos about` · `ltos-info --report`
- `ltos-info --apply-profile` · `ltos-info --restore-profile`

[Paketo sudėtis · File list](build.py) · [Priklausomybės · Dependencies](control) · [Programos kodas · Application source](root/usr/bin/ltos-info)
