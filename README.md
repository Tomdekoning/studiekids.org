# studiekids.org — voortgang Frederike en Olivier

Dashboard met per dag, week en maand de sessies en level-ups van Frederike en
Olivier. Vue 3 (runtime + htm, zonder bouwstap), één databestand per run.

## Hoe het bijblijft

Elk kwartier haalt de GitHub Action `Tomdekoning/Frederike` en
`Tomdekoning/Olivier` op. Is een van beide veranderd, dan telt
`scripts/bouw-data.py` de kaarten in `progressie/` en de sessielogs, en zet de
Action `site/` live op Cloudflare Pages (`studiekids-org.pages.dev`). Niets
veranderd: dan doet hij niets. Met de hand: Actions > *Dashboard bouwen en live
zetten* > *Run workflow*.

Er gaan alleen tellingen en de namen van onderdelen online: geen sessielogs,
voortgang, sleutels of foto's.

## Eenmalig instellen

Secrets in Settings > Secrets and variables > Actions:

| secret | wat |
|---|---|
| `FREDERIKE_KEY` | privésleutel van een read-only deploy key op Tomdekoning/Frederike |
| `OLIVIER_KEY` | privésleutel van een read-only deploy key op Tomdekoning/Olivier |
| `CLOUDFLARE_API_TOKEN` | Cloudflare API-token met *Account > Cloudflare Pages > Edit* |
| `CLOUDFLARE_ACCOUNT_ID` | Account-ID uit het Cloudflare-dashboard |

## Lokaal

    python3 -I scripts/bouw-data.py <map met frederike/ en olivier/> site/data.js
    python3 -m http.server -d site
