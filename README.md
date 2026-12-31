<p align="center"><img src="custom_components/eismoinfo/brand/logo@2x.png" alt="Eismo Info" height="128"></p>

# Eismo Info

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/tadasburovas/HAEismoInfo/actions/workflows/validate.yml/badge.svg)](https://github.com/tadasburovas/HAEismoInfo/actions/workflows/validate.yml)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=tadasburovas&repository=HAEismoInfo&category=integration)

Home Assistant custom integration for **Lithuanian road weather stations** (KOS): air and road surface temperature, wind, precipitation, visibility, road condition, grip and road warnings for the stations you choose.

> 🇱🇹 **Lithuania only.** Data comes from the public [eismoinfo.lt](https://eismoinfo.lt) service of Via Lietuva (formerly the Lithuanian Road Administration) and covers Lithuanian roads only. Unofficial; not affiliated with or endorsed by Via Lietuva. Lietuviškai – [žemiau](#lietuviškai).

## Features

- No account or API key needed.
- Add any number of stations; each one becomes its own device with your own name.
- The station list is sorted **by distance from your Home Assistant home location**, nearest first (~165 stations in total).
- Sensors per station: air and road surface temperature, dew point, wind speed and direction, precipitation type and amount, visibility, road condition, grip, warnings and last update time. Precipitation and road condition icons follow the value.
- **Road hazard** binary sensor for automations – on whenever the station reports any warning other than good conditions.
- Measurements a station does not provide show as **Unavailable**, not an ambiguous "Unknown".
- Survives eismoinfo.lt outages: last known values are kept until they are 1 hour old; a station that disappears from the data or stops measuring is reported in **Repairs**.
- Options (name, update interval), Reconfigure (switch to another station) and diagnostics download.

## Data source

The public, unauthenticated eismoinfo.lt weather-conditions API. One request returns all stations, so the integration makes a single shared request no matter how many stations you add.

## Requirements

- Home Assistant 2024.11 or newer. The integration icon and logo need Home Assistant 2026.3 or newer (older versions work, without an icon).
- For distance sorting: your home location set in **Settings → System → General** (optional).

## Installation

### HACS (recommended)

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=tadasburovas&repository=HAEismoInfo&category=integration)

1. Click the button above, or open **HACS** and search for **Eismo Info**.
2. Click **Download**.
3. Restart Home Assistant.

### Manual

1. Copy `custom_components/eismoinfo` into your `config/custom_components/` folder.
2. Restart Home Assistant.

## Configuration

[![Open your Home Assistant instance and start setting up Eismo Info.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=eismoinfo)

1. Click the button above, or go to **Settings → Devices & services → Add integration** and search for **Eismo Info**.
2. Fill in the fields:

   | Field | Description |
   |---|---|
   | Station | Road weather station, nearest first |
   | Name | Optional; the station's own name is used if left empty |

3. Repeat for every station you want.

### Options

**Settings → Devices & services → Eismo Info → Configure** on a station: its name and the update interval (60–3600 s, default 300 s).

### Reconfigure

Switch an entry to another station with **Reconfigure** (⋮ menu) – the name and settings are kept; the old station's device and entities are removed.

## Entities

| Entity | Type | Description | Default |
|---|---|---|---|
| Air temperature | sensor | °C | ✅ |
| Road surface temperature | sensor | °C | ✅ |
| Dew point | sensor | °C | ✅ |
| Average / Maximum wind speed | sensor | m/s | ✅ |
| Wind direction | sensor | Text from eismoinfo.lt | ✅ |
| Precipitation type | sensor | Text from eismoinfo.lt | ✅ |
| Precipitation amount | sensor | mm | ✅ |
| Visibility | sensor | m | ✅ |
| Road condition | sensor | Text from eismoinfo.lt, e.g. `Sausa`, `Šlapia` | ✅ |
| Friction coefficient | sensor | 0–1 | ✅ |
| Warnings | sensor | Current road warnings | ✅ |
| Last update | sensor | When the station last measured | ✅ |
| Road hazard | binary_sensor | On when any warning other than good conditions is reported | ✅ |
| Freezing point | sensor | °C, reported by few stations | ❌ |
| Construction temperature 7–200 cm | sensor | °C at 7, 20, 50, 80, 110, 140, 170 and 200 cm; reported by few stations | ❌ |

## Data updates

- All stations are fetched together every 300 seconds by default (60–3600 s in Options; with several stations the fastest interval wins).
- Measurements older than **1 hour** are not shown. If eismoinfo.lt is down or returns an empty or partial list, a station keeps its last known values until then; after that its entities become unavailable.
- The same applies to a station that is still listed but has stopped measuring. Its Last update sensor stays available and shows when it last measured.
- A station that is missing from the data or has stopped measuring raises a **Repairs** issue, which clears automatically when it recovers.

## Examples

Dashboard card (replace `my_station` with your entity id prefix):

```yaml
type: entities
title: Road weather
entities:
  - entity: sensor.my_station_air_temperature
  - entity: sensor.my_station_road_surface_temperature
  - entity: sensor.my_station_road_condition
  - entity: binary_sensor.my_station_road_hazard
  - entity: sensor.my_station_last_update
```

Notify when the road becomes hazardous:

```yaml
automation:
  - alias: "Road hazard warning"
    triggers:
      - trigger: state
        entity_id: binary_sensor.my_station_road_hazard
        to: "on"
    actions:
      - action: notify.notify
        data:
          message: "Road hazard: {{ states('sensor.my_station_warnings') }}"
```

## Known limitations

- Lithuanian roads only.
- Many stations do not measure everything (dew point, freezing point, construction temperatures); those entities stay unavailable.
- Text values (wind direction, precipitation type, road condition) are passed through in Lithuanian as eismoinfo.lt provides them.
- eismoinfo.lt updates station data roughly every 5–10 minutes, so a shorter update interval does not give fresher data.

## Troubleshooting

### A station is unavailable or listed in Repairs

The station stopped appearing in the eismoinfo.lt data (maintenance or removed from the network), or it is still listed but its last measurement is more than 1 hour old. Its entities recover automatically when it reports again; otherwise use **Reconfigure** to pick another station.

### Debug logging

```yaml
logger:
  logs:
    custom_components.eismoinfo: debug
```

### Diagnostics

**Settings → Devices & services → Eismo Info → ⋮ → Download diagnostics** on the station, and attach the file to an [issue](https://github.com/tadasburovas/HAEismoInfo/issues).

## Removing the integration

1. **Settings → Devices & services → Eismo Info → ⋮ → Delete** for each station.
2. Remove it in **HACS** (or delete `custom_components/eismoinfo`) and restart Home Assistant.

## Technical details

<details>
<summary>How it works</summary>

- Endpoint: `GET https://eismoinfo.lt/weather-conditions-service` – a JSON list of all stations; query parameters are ignored by the service.
- One coordinator is shared by all config entries; it is not owned by any single entry, so removing one station does not stop updates for the others.
- Values arrive as strings or empty strings and are converted to numbers, with missing values becoming unavailable.
- The road hazard sensor treats warning codes `GS` and `NMS` (good / easy conditions) as no hazard.

</details>

## Changelog

See [GitHub Releases](https://github.com/tadasburovas/HAEismoInfo/releases).

## License

[MIT](LICENSE)

---

# Lietuviškai

Home Assistant integracija **Lietuvos kelių orų stotelėms** (KOS): oro ir kelio dangos temperatūra, vėjas, krituliai, matomumas, kelio danga, sukibimas ir įspėjimai pasirinktoms stotelėms.

> Duomenys imami iš viešos „Via Lietuva“ (buv. Lietuvos automobilių kelių direkcija) paslaugos [eismoinfo.lt](https://eismoinfo.lt), tik Lietuvos keliai. Neoficiali integracija, nesusijusi su „Via Lietuva“.

## Galimybės

- Nereikia nei paskyros, nei API rakto.
- Galima pridėti bet kiek stotelių; kiekviena tampa atskiru įrenginiu su jūsų pavadinimu.
- Stotelių sąrašas rūšiuojamas **pagal atstumą nuo jūsų Home Assistant namų vietos** – artimiausios viršuje (iš viso ~165 stotelės).
- Kiekvienai stotelei: oro ir kelio dangos temperatūra, rasos taškas, vėjo greitis ir kryptis, kritulių tipas ir kiekis, matomumas, kelio danga, sukibimas, įspėjimai ir paskutinio matavimo laikas. Kritulių ir kelio dangos ikonos keičiasi pagal reikšmę.
- **„Kelio pavojus“** (binary_sensor) automatizacijoms – įjungtas, kai stotelė praneša bet kokį įspėjimą, išskyrus geras sąlygas.
- Jei stotelė kažko nematuoja, sensorius rodomas kaip **„Unavailable“**, o ne dviprasmiškas „Unknown“.
- Atspari eismoinfo.lt sutrikimams: paskutinės reikšmės laikomos, kol joms sueina 1 valanda; dingusi arba nustojusi matuoti stotelė parodoma **Repairs** skydelyje.
- Parinktys (pavadinimas, atnaujinimo intervalas), perkonfigūravimas (kita stotelė) ir diagnostikos atsisiuntimas.

## Duomenų šaltinis

Viešas, be autentifikacijos eismoinfo.lt „weather-conditions“ API. Viena užklausa grąžina visas stoteles, todėl integracija daro vieną bendrą užklausą, nepriklausomai nuo pridėtų stotelių skaičiaus.

## Reikalavimai

- Home Assistant 2024.11 arba naujesnė. Integracijos ikonai ir logotipui reikia Home Assistant 2026.3 arba naujesnės (senesnėse veikia, tik be ikonos).
- Rūšiavimui pagal atstumą – nustatyta namų vieta (**Nustatymai → Sistema → Bendrieji**), nebūtina.

## Diegimas

### HACS (rekomenduojama)

[![Atidaryti šią saugyklą HACS'e.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=tadasburovas&repository=HAEismoInfo&category=integration)

1. Spauskite mygtuką aukščiau arba atidarykite **HACS** ir susiraskite **Eismo Info**.
2. Spauskite **Download**.
3. Perkraukite Home Assistant.

### Rankiniu būdu

1. Nukopijuokite `custom_components/eismoinfo` į savo `config/custom_components/` aplanką.
2. Perkraukite Home Assistant.

## Konfigūravimas

[![Pradėti Eismo Info nustatymą.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=eismoinfo)

1. Spauskite mygtuką aukščiau arba eikite į **Nustatymai → Įrenginiai ir paslaugos → Pridėti integraciją** ir ieškokite **Eismo Info**.
2. Užpildykite laukus:

   | Laukas | Aprašymas |
   |---|---|
   | Stotelė | Kelių orų stotelė, artimiausios viršuje |
   | Pavadinimas | Nebūtina; jei tuščia – naudojamas stotelės pavadinimas |

3. Pakartokite kiekvienai norimai stotelei.

### Parinktys

**Nustatymai → Įrenginiai ir paslaugos → Eismo Info → Konfigūruoti** prie stotelės: pavadinimas ir atnaujinimo intervalas (60–3600 s, numatytasis 300 s).

### Perkonfigūravimas

Įrašą galima perjungti į kitą stotelę per **Reconfigure** (meniu ⋮) – pavadinimas ir nustatymai išlieka, senos stotelės įrenginys ir entity pašalinami.

## Entity

| Entity | Tipas | Aprašymas | Pagal nutylėjimą |
|---|---|---|---|
| Oro temperatūra | sensor | °C | ✅ |
| Kelio dangos temperatūra | sensor | °C | ✅ |
| Rasos taškas | sensor | °C | ✅ |
| Vidutinis / maksimalus vėjo greitis | sensor | m/s | ✅ |
| Vėjo kryptis | sensor | Tekstas iš eismoinfo.lt | ✅ |
| Kritulių tipas | sensor | Tekstas iš eismoinfo.lt | ✅ |
| Kritulių kiekis | sensor | mm | ✅ |
| Matomumas | sensor | m | ✅ |
| Kelio danga | sensor | Tekstas iš eismoinfo.lt (sausa, šlapia, …) | ✅ |
| Sukibimo koeficientas | sensor | 0–1 | ✅ |
| Įspėjimai | sensor | Dabartiniai kelio įspėjimai | ✅ |
| Paskutinis atnaujinimas | sensor | Kada stotelė paskutinį kartą matavo | ✅ |
| Kelio pavojus | binary_sensor | Įjungtas, kai pranešamas bet koks įspėjimas, išskyrus geras sąlygas | ✅ |
| Užšalimo taškas | sensor | °C, matuoja nedaug stotelių | ❌ |
| Konstrukcijos temperatūra 7–200 cm | sensor | °C 7, 20, 50, 80, 110, 140, 170 ir 200 cm gylyje; matuoja nedaug stotelių | ❌ |

## Duomenų atnaujinimas

- Visos stotelės atnaujinamos kartu kas 300 sekundžių pagal nutylėjimą (60–3600 s parinktyse; kai stotelių kelios, galioja trumpiausias intervalas).
- Senesni nei **1 valandos** matavimai nerodomi. Jei eismoinfo.lt nepasiekiamas arba grąžina tuščią ar nepilną sąrašą, stotelė iki tol išlaiko paskutines reikšmes; po to jos entity tampa nepasiekiami.
- Tas pats galioja stotelei, kuri vis dar yra sąraše, bet nustojo matuoti. Jos sensorius „Paskutinis atnaujinimas“ lieka pasiekiamas ir rodo, kada ji matavo paskutinį kartą.
- Iš duomenų dingusi arba nustojusi matuoti stotelė parodoma **Repairs** skydelyje; pranešimas išnyksta savaime, kai ji vėl teikia duomenis.

## Pavyzdžiai

Kortelė (pakeiskite `mano_stotele` į savo entity_id prefiksą):

```yaml
type: entities
title: Kelio orai
entities:
  - entity: sensor.mano_stotele_air_temperature
  - entity: sensor.mano_stotele_road_surface_temperature
  - entity: sensor.mano_stotele_road_condition
  - entity: binary_sensor.mano_stotele_road_hazard
  - entity: sensor.mano_stotele_last_update
```

Pranešimas, kai kelias tampa pavojingas:

```yaml
automation:
  - alias: "Kelio pavojaus įspėjimas"
    triggers:
      - trigger: state
        entity_id: binary_sensor.mano_stotele_road_hazard
        to: "on"
    actions:
      - action: notify.notify
        data:
          message: "Kelio pavojus: {{ states('sensor.mano_stotele_warnings') }}"
```

## Žinomi apribojimai

- Tik Lietuvos keliai.
- Daug stotelių matuoja ne viską (rasos taškas, užšalimo taškas, konstrukcijos temperatūros) – tokie entity lieka nepasiekiami.
- Tekstinės reikšmės (vėjo kryptis, kritulių tipas, kelio danga) pateikiamos lietuviškai, kaip jas grąžina eismoinfo.lt.
- eismoinfo.lt stotelių duomenis atnaujina maždaug kas 5–10 minučių, todėl trumpesnis intervalas šviežesnių duomenų neduoda.

## Trikčių šalinimas

### Stotelė nepasiekiama arba rodoma Repairs skydelyje

Stotelė dingo iš eismoinfo.lt duomenų (priežiūra arba pašalinta iš tinklo) arba vis dar yra sąraše, bet paskutinis jos matavimas senesnis nei 1 valanda. Kai ji vėl teiks duomenis, entity atsistatys savaime; kitu atveju per **Reconfigure** pasirinkite kitą stotelę.

### Derinimo žurnalas

```yaml
logger:
  logs:
    custom_components.eismoinfo: debug
```

### Diagnostika

**Nustatymai → Įrenginiai ir paslaugos → Eismo Info → ⋮ → Atsisiųsti diagnostiką** prie stotelės ir pridėkite failą prie [pranešimo apie klaidą](https://github.com/tadasburovas/HAEismoInfo/issues).

## Integracijos pašalinimas

1. **Nustatymai → Įrenginiai ir paslaugos → Eismo Info → ⋮ → Ištrinti** kiekvienai stotelei.
2. Pašalinkite per **HACS** (arba ištrinkite `custom_components/eismoinfo`) ir perkraukite Home Assistant.

## Techninė informacija

<details>
<summary>Kaip veikia</summary>

- Endpointas: `GET https://eismoinfo.lt/weather-conditions-service` – visų stotelių JSON sąrašas; užklausos parametrus paslauga ignoruoja.
- Visi įrašai naudoja vieną bendrą coordinator'ių, kuris nepriklauso jokiam vienam įrašui, todėl pašalinus vieną stotelę kitų atnaujinimas nesustoja.
- Reikšmės gaunamos kaip tekstas arba tušti tekstai ir paverčiamos skaičiais; trūkstamos tampa nepasiekiamos.
- „Kelio pavojus“ įspėjimų kodus `GS` ir `NMS` (geros / nesudėtingos sąlygos) laiko ne pavojumi.

</details>

## Pakeitimų istorija

Žr. [GitHub Releases](https://github.com/tadasburovas/HAEismoInfo/releases).

## Licencija

[MIT](LICENSE)
