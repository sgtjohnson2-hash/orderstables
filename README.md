# Order Stables

This is an add-on for the official [Feverstone's Horses](https://mods.vintagestory.at/feverstonehorses) 2.4.2, by Ahrondus and Verlia (GPL-3.0). It requires that mod. It doesn't change or bundle any of Feverstone's files; everything below is applied as JSON patches at load time, or comes from our own items.

## What it adds

- **Fix for tamed foals despawning.** Tamed foals despawn in 2.4.2. This applies the upstream fix from Ahrondus/VS_Horse commit `231b7a6`, which landed after the 2.4.2 release.
- **Cavalry tags on every Feverstone horse:**
  - `cavalryMount: true`
  - `mountClass` is `destrier` for shire and percheron, `courser` for quarter and arabian, and `pack` for donkey.
- **Order barding** for shire and quarter horses. It goes into two new tack slots, which are added after the existing ones so saved tack doesn't move:
  - `orderstables:caparison-{knight|sergeant}-{shire|quarter}`: knight is white with a red cross pattée, sergeant is black with a red cross.
  - `orderstables:chanfron-{shire|quarter}`: an iron face plate. It's cosmetic only and adds no armour.

## Recipes

| Item | Pattern | Ingredients |
|---|---|---|
| Caparison for a shire | `FFF,FRF,FTF` | F = white cloth (knight) or black cloth (sergeant), R = red cloth, T = flax twine |
| Caparison for a quarter horse | `FRF,FTF` | Same ingredients |
| Chanfron for a shire | `P` / `L` | P = iron plate, L = leather |
| Chanfron for a quarter horse | `PL` | Same ingredients |

## Build

```
pip install pillow
python3 tools/gen.py
cd resources && zip -r ../orderstables_0.1.0.zip .
```

## License

The code and assets in this repository are our own, under MIT. Feverstone's Horses is GPL-3.0 and is a separate download.
