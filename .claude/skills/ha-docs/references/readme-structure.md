# README structure (in this order)

```markdown
<p align="center"><img src="custom_components/<domain>/brand/logo@2x.png" alt="<Name>" height="128"></p>

# <Name>

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)   <- only once listed in hacs/default
[![Validate](.../actions/workflows/validate.yml/badge.svg)](.../actions/workflows/validate.yml)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=<owner>&repository=<repo>&category=integration)

<One paragraph: what it does, for which devices/service, what problem it solves.>

> Unofficial / not affiliated note, region limits, relation to a core integration – only if relevant.

## Features
## Supported devices          (or "Data source" for cloud services: provider, account/API needs, rate limits)
## Requirements               (min HA version from hacs.json, device-side settings, permissions, ports)
## Installation
### HACS (recommended)        (Open-in-HACS button, numbered steps, restart)
### Manual
## Configuration              (config_flow_start button, numbered steps, field table: Field | Description)
### Options                   (what can be changed later)
### Reconfigure and re-authentication
## Entities                   (table: Entity | Type | Description | Default)
## Data updates               (how and how often data is fetched; behaviour when the device/service is down)
## Examples                   (automation and/or dashboard YAML)
## Known limitations
## Troubleshooting            (### per symptom; then "Debug logging" snippet + "Diagnostics" download)
## Removing the integration   (Settings → Devices & services → <Name> → ⋮ → Delete; then remove via HACS)
## Technical details          (<details><summary>…</summary> endpoints, protocols, encodings, tools </details>)
## Changelog                  (one line: see GitHub Releases link)
## License                    ([MIT](LICENSE) – the house default; same licence in every repo)
```

Debug logging snippet:
```yaml
logger:
  logs:
    custom_components.<domain>: debug
```

## Lithuanian section headings (same order)
`# Lietuviškai` · Galimybės · Palaikomi įrenginiai / Duomenų šaltinis · Reikalavimai · Diegimas (HACS (rekomenduojama), Rankiniu būdu) · Konfigūravimas (Parinktys, Perkonfigūravimas ir pakartotinis prisijungimas) · Entity · Duomenų atnaujinimas · Pavyzdžiai · Žinomi apribojimai · Trikčių šalinimas · Integracijos pašalinimas · Techninė informacija · Pakeitimų istorija · Licencija

Lithuanian HA UI terms: **Nustatymai → Įrenginiai ir paslaugos → Pridėti integraciją**.
