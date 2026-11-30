# Medieval Survivor – richiesta arte per la chat (30 nov 2026)

Tutto ciò che manca al gioco, in ordine di priorità. Le convenzioni sono quelle di `CLAUDE.md` (tabella "Sprite conventions"): pixel art, 3–4 toni per materiale, personaggi rivolti a destra (il gioco li specchia), filtro nearest, generati dai generatori Python in `tools/art/` con `build_art.py`. Ogni animazione è uno SpriteFrames `art/<key>/<key>.tres`. Per ogni voce indico **chiave**, **dimensione**, **punto d'appoggio** (dove sta il terreno/centro) e **animazioni**.

## 1. Mondo e tile (priorità alta: oggi il prato è tutto uguale)

Il mondo verrà generato per **zone a tema** collegate da sentieri. Servono tile 16×16 che si incastrano e oggetti di scena per ogni zona.

| Chiave | Cosa | Note |
| --- | --- | --- |
| `tile_grass_dark_0..3` | Erba scura / bosco | 16×16, si affianca all'erba attuale |
| `tile_grass_dry_0..3` | Erba secca / campi | 16×16 |
| `tile_dirt_0..3` | Terra battuta (fattoria, cimitero) | 16×16 |
| `tile_dirt_edge_*` | Bordi erba→terra (lati, angoli interni ed esterni) | 16×16, come `tile_path_edge` |
| `tile_field_0..3` | Campo arato a solchi | 16×16 |
| `tile_stone_0..3` | Lastricato rotto (rovine) | 16×16 + bordi |
| `tile_water_*` | Stagno/ruscello con bordi e riva (animato 2–4 frame) | 16×16; non calpestabile |
| `tile_path_corner_*`, `tile_path_cross` | Curve e incroci del sentiero | completano `tile_path` |
| `prop_tall_grass_0..2` | Ciuffi d'erba alta, ondeggiano (2 frame) | base in basso al centro |
| `prop_bridge` | Ponticello di legno sul ruscello | |
| **Zona fattoria** | casolare in rovina, recinto lungo (pezzi modulari), carro rotto, pozzo, mucchio di fieno, spaventapasseri decorativo | base in basso al centro |
| **Zona cimitero** | cancello, muretto (modulare), cripta piccola, alberi spogli, lanterne | |
| **Zona bosco** | pini, cespugli grandi, tronco caduto, funghi, rocce muschiose | |
| **Zona rovine** | archi, colonne crollate, statua spezzata, scale | |
| `prop_blocker_*` | 2–3 ostacoli grandi (masso, albero enorme) per dare forma alla mappa | |

## 2. Eventi sulla mappa (in uso con stand-in TEMP)

| Chiave | Cosa | Dimensione / animazioni |
| --- | --- | --- |
| `poi_arrow_<tipo>` | Freccia/icona al bordo schermo per: nest, elite_arena, cursed_altar, shrine | ~12×12, statica o 2 frame pulsanti |
| `prop_cursed_altar` | Altare maledetto | `idle` (bagliore rosso, loop 4), `used` (spento) – base in basso al centro, ~32×40 |
| `prop_shrine` | Santuario | `idle` (bagliore azzurro, loop 4), `used` |
| `field_slot` | Slot del campo, diversa dalla slot dei boon | come `slot_drop` / `slot_idle` / `slot_spin` / `slot_jackpot` (40×80 caduta, 40×48 in piedi, terreno in basso al centro) |
| `fx_nest_awaken` | Effetto quando il Nido si sveglia | one-shot ~64×32 a terra |
| Aura modificatori élite | Opzionale: piccolo effetto sopra l'élite per Veloce, Corazzato, Si divide, Evocatore, In fiamme | 16×16 loop, oggi uso solo una tinta |

## 3. Mago: classi finali (bloccate finché non c'è l'arte)

**Living Sun (finale Fuoco)**
- `mage_sun` – il Mago ridisegnato: `idle` 2, `walk` 4, `attack` 3, `hurt` 1 (48×44, piedi a 24,39).
- `fx_living_sun` – il sole che fluttua sopra l'eroe: `idle` loop, `fire` 3 frame (~32×32, centrato).
- `fx_supernova` – esplosione a tutto schermo: one-shot ~8 frame (~160×160 o anello scalabile).
- `fx_solar_flare` – brillamento a terra (sostituisce lo Scorch): loop ~24×12.
- `fx_comet` – la Fenice come cometa che scende dal sole: loop ~32×16, orientata a destra.
- `hud_bar_fill_heat` – riempimento barra Heat (76×4, come le altre barre HUD).

**Lich King (finale Negromanzia)**
- `mage_lich` – il Mago ridisegnato: `idle` 2, `walk` 4, `attack` 3, `hurt` 1.
- `mage_lich_ghost` – forma fantasma dopo la morte: `idle` 2, `walk` 4 (semitrasparente).
- `prop_phylactery` – filatterio: `idle` loop, `drain` (risucchio, loop), `revive` one-shot (~24×32, base in basso).
- `summon_bone_colossus` – il golem del Dottore come colosso d'ossa: `walk` 4, `attack` 3 (slam), `hurt` 1, `death` 4 (~80×80, piedi in basso al centro).

## 4. Mago: mancanze nelle famiglie esistenti

| Chiave | Cosa |
| --- | --- |
| `mage_fire`, `mage_necro` | Manca l'animazione `hurt` (1 frame) – oggi l'eroe lampeggia soltanto |
| `minion_flask_carrier` | Minion volante che porta le fiasche (Poison): `fly` loop 4, `drop` 2 (~24×24, ombra a terra come corvi/wisp) |
| `fx_flask_red`, `fx_poison_zone_red` | Fiasca rossa che indebolisce + pozza rossa (oggi uso la viola) – stesse misure di quelle verdi |
| `minion_skeleton`, `minion_brute`, `summon_doctor_golem` | Opzionale: animazione `idle` (2 frame) per quando non c'è un bersaglio |
| `fx_mark_burst` | Opzionale: scoppio del marchio runico, più grande dell'impatto (~32×32 one-shot) |
| `fx_rune_circle` | Opzionale: cerchio di rune attorno al Mago (Arcane III L3), one-shot ~140×70 a terra |

## 5. Interfaccia

| Chiave | Cosa |
| --- | --- |
| Icone livello albero | Icone 16×16 per Arcane I, II, III e Fire I–III, Necro I–III distinte (oggi le tre parti di ogni linea hanno la stessa icona) |
| `icon_lock`, `icon_token_<famiglia>` | Lucchetto e gettone sottoclasse (fire, necromancy) 16×16 |
| `icon_skill_point`, `icon_material`, `icon_coin`, `icon_boss_coin` | Icone 12×12 per hub e HUD |
| `hud_event_banner` | Cornice del messaggio eventi sotto il timer (9-slice ~120×14) |
| `tree_node_frame` | Cornice nodo dell'albero: normale, posseduto, selezionato, bloccato (36×36) |

## 6. Più avanti (non urgente)

- Livelli 2 e 3: **Cripta sommersa** e **Abbazia in fiamme** – tile, nemici (3 tipi + élite ciascuno, con `walk`, `hurt`, `death`), boss **Bone Abbot** e **Ash Wyrm** (come lo Spaventapasseri: idle, walk, attacchi, hurt, death, fase 2, avvisi a terra).
- Famiglia **Blood** del Mago (palette, accessori, effetti) – quando sarà progettata.
- Alberi di **Paladino** e **Maggiordomo** – quando saranno progettati nel Skill Tree Designer.
- Eroe **Tomo** (proposto).
