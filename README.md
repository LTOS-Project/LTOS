<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LTOS-Project/.github/main/profile/assets/ltos-logo-dark-bg.svg">
  <img align="right" width="104" alt="LTOS" src="https://raw.githubusercontent.com/LTOS-Project/.github/main/profile/assets/ltos-logo-light-bg.svg">
</picture>

# LTOS

**Lietuvos atviro kodo operacinė sistema**

[ltos.lt](https://ltos.lt/) · [English](#english) · [Kvietimai savanoriams](https://github.com/LTOS-Project/LTOS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) · [Kaip prisidėti](CONTRIBUTING.md)

LTOS kuriame „Ubuntu LTS“ pagrindu. Norime, kad lietuviškai kalbantis žmogus galėtų lengvai naudotis savo kompiuteriu, o sistemos prižiūrėtojas galėtų patikrinti, iš kur atkeliavo kiekvienas naujinimas.

## Išbandykite LTOS 0.1-lab

| Jūsų kompiuteris | Ką atsisiųsti | Kaip paleisti |
| --- | --- | --- |
| „Ubuntu Desktop 26.04“ su GNOME | [LTOS darbalaukio paketas (DEB)](https://github.com/LTOS-Project/LTOS/releases/download/v0.1-lab/LTOS-0.1-lab.deb) | Atsisiuntimų aplanke vykdykite žemiau pateiktą komandą ir atverkite „Apie LTOS“. [Nuostatų atkūrimas ir pašalinimas](desktop/) |
| „Windows“, „macOS“ arba „Linux“ su QEMU ir Python 3.10+ | [Atskira virtualioji mašina (ZIP)](https://github.com/LTOS-Project/LTOS/releases/download/v0.1-lab/LTOS-0.1-lab-VM.zip) | [Įdiekite įrankius](vm/), išskleiskite ZIP ir paleiskite savo sistemos failą. Išsisaugokite terminale parodytą slaptažodį. |

```sh
sudo apt install --no-remove ./LTOS-0.1-lab.deb
```

[Patikrinkite SHA-256 ir peržiūrėkite laidą](https://github.com/LTOS-Project/LTOS/releases/tag/v0.1-lab). Tai ankstyva darbalaukio versija bandymams su išgalvotais duomenimis. DEB palieka sistemos kalbą ir naudotojo nuostatas nepakeistas. Foną ir klaviatūras pasirinksite programoje. VM diegimui reikia interneto ir 6 GiB RAM. Įkrovos iš USB ši laida neturi.

**Pirmas bandymas.** Išsaugokite failą „Žąsis.txt“ su tekstu `ąčęėįšųūž 0123456789`, užverkite ir atverkite vėl. [Praneškite, kaip sekėsi](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml), net jei sustojote diegdami arba viskas pavyko. Atsiliepimai vieši. Neskelbkite asmeninių duomenų ar slaptažodžių.

Čia aptariame viešus pasiūlymus, renkamės darbus ir dalijamės bandymų pavyzdžiais. Pradėti galima be LTOS diegimo ir be narystės organizacijoje.

## Pasirinkite pirmą darbą

| Kviečiame | Ką galite pateikti | Kur atsiliepti |
| --- | --- | --- |
| DI programuotojus | Lietuviškų klausimų ir atsakymų rinkinį. Pagal jį vertinsime, ar asistentas pateikia patikrinamus patarimus. | [AI Developer · #1](https://github.com/LTOS-Project/LTOS/issues/1) |
| DI sąsajų dizainerius | Du pagalbos lango eskizus, rodančius, kaip pateikti pasiūlymą ir paprašyti patikslinimo. | [AI Designer · #2](https://github.com/LTOS-Project/LTOS/issues/2) |
| Postkvantinės kriptografijos diegėjus | Bandymų lentelę, pagal kurią galima patikrinti, kaip du ryšio dalyviai susitaria dėl raktų apsikeitimo. | [PQC Implementer · #3](https://github.com/LTOS-Project/LTOS/issues/3) |
| Operacinių sistemų architektus | Darbo vietos atkūrimo planą, apimantį prisijungimą, lietuvišką dokumentą ir naudotojo nuostatas. | [OS Architect · #4](https://github.com/LTOS-Project/LTOS/issues/4) |

Pavyzdžiui, po [dizaino užduotimi](https://github.com/LTOS-Project/LTOS/issues/2) galite parašyti „Galiu nupiešti langą, kuriame asistentas prašo patikslinti naudojamą darbalaukį. Kas galėtų patikrinti valdymą klaviatūra?“

Turite kitą idėją? [Pasiūlykite savo darbą](https://github.com/LTOS-Project/LTOS/issues/new?template=idea.yml).

## Trys projekto kryptys

- **[Lietuvoje prižiūrima sistema](https://ltos.lt/#nacionalinis)**. Siekiame, kad naudotojai, universitetai, verslas ir atvirojo kodo bendruomenė galėtų kartu tikrinti ir tobulinti sistemą.
- **[Saugumas ir PQC](https://ltos.lt/#saugumas)**. Tiriame, kaip derinti klasikinius ir postkvantinius kriptografijos metodus bei patikrinti faktinį jų naudojimą.
- **[„Ubuntu LTS“ pagrindas](https://ltos.lt/#vientisumas)**. Siekiame aiškiai aprašyti, kas pakeista, kaip patikrinti komponentų kilmę ir kaip pakartoti sistemos surinkimą.

## English

LTOS is a Lithuanian open source operating system built on Ubuntu LTS. This repository is a public space for volunteer tasks, design proposals and reproducible test cases. You can start without an LTOS image or organization membership.

**[Try LTOS 0.1-lab](https://github.com/LTOS-Project/LTOS/releases/tag/v0.1-lab)** with sample data. For Ubuntu Desktop 26.04 GNOME, download the [desktop DEB](https://github.com/LTOS-Project/LTOS/releases/download/v0.1-lab/LTOS-0.1-lab.deb), verify its SHA-256 and run the command above. [Apply or restore your preferences](desktop/#english). For Windows, macOS or Linux, [get the VM launcher](https://github.com/LTOS-Project/LTOS/releases/download/v0.1-lab/LTOS-0.1-lab-VM.zip) and follow the [QEMU guide](vm/#quick-start). Initial setup requires internet access. This preview has no bootable USB image.

Save and reopen `Žąsis.txt` containing `ąčęėįšųūž 0123456789`. [Tell us what worked or where you got stuck](https://github.com/LTOS-Project/LTOS/issues/new?template=test.yml). Reports are public. Keep personal information and passwords private.

Choose a task in [AI development](https://github.com/LTOS-Project/LTOS/issues/1), [AI interface design](https://github.com/LTOS-Project/LTOS/issues/2), [post-quantum cryptography](https://github.com/LTOS-Project/LTOS/issues/3) or [OS architecture](https://github.com/LTOS-Project/LTOS/issues/4). Each issue includes an English brief. Comment with a small contribution you would like to make, or [suggest another task](https://github.com/LTOS-Project/LTOS/issues/new?template=idea.yml).

[Project website](https://ltos.lt/en/) · [Contribution guide](CONTRIBUTING.md#english)
