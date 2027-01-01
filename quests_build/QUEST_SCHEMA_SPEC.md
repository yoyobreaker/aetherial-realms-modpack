# Aetherial Realms v1.1.0 — Heracles 2.0.3 Quest Schema & Writer Spec

Verified directly via `javap -p -c` against `/home/antigravity/mc-modpack/.cache/heracles-neoforge-1.21.1-2.0.3.jar` and `/home/antigravity/mc-modpack/.cache/resourcefullib-neoforge-1.21-3.0.12.jar` on Minecraft 1.21.1 / NeoForge 21.1.269.

---

## 1. Verified `QuestHandler` ID, File Path & Command Behavior

### Quest ID Derivation (`FileUtils.readFileAndParse` + `QuestHandler.load`)
- **Source verified**: `com.teamresourceful.resourcefullib.common.utils.FileUtils.readFileAndParse`
  ```java
  String name = path.getFileName().toString();
  name = name.substring(0, name.indexOf('.'));
  ```
- **Exact behavior**:
  - Heracles walks `config/heracles/quests/` recursively (`Files.walk`) and parses every `*.json`.
  - The **quest ID** is the **filename stem up to the FIRST `.` verbatim** (e.g., `ch1netherprep.json` → `"ch1netherprep"`).
  - **Underscores (`_`) ARE NOT stripped** from quest IDs (and `QuestHandler.lambda$remove$7` uses `.replace(".json", "")`).
  - **HOWEVER**, `QuestHandler.pickQuestPath()` and `QuestHandler.renameGroup()` run:
    ```java
    groupName.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]", "")
    ```
    **ONLY on the subfolder name** derived from a group's display name (and CJK group names like `"1. 啟程與多人同樂"` collapse to `"1"` if Heracles ever auto-saves a quest edited in-game).
  - `CompleteCommand` uses Brigadier `StringArgumentType.string()`, and `QuestHandler.load()` silently strips any dependency key not present in `QUESTS` (`removeIf(not(QUESTS::containsKey))`).
- **Standardized Rule for This Pack**:
  - **Quest IDs / filenames**: pure ASCII lowercase + digits **`^[a-z0-9]+$`** (no spaces, no uppercase, no extra dots before `.json`, no underscores — even though `_` is safe in bytecode, pure `[a-z0-9]` guarantees zero quoting issues, zero ambiguity, and matches folder names).
  - **Folder names**: pure ASCII lowercase + digits (listed in Section 3 below).
  - Every quest file path is `config/heracles/quests/<folder>/<questid>.json`.

### `groups.txt` & `group_settings.json` Schema
- `config/heracles/groups.txt`: UTF-8 plain text, one **display group name** per line in exact tab order. Any group key present in quests but missing from `groups.txt` is appended automatically.
- `config/heracles/group_settings.json`: exact keys read by `QuestHandler.loadGroupSettings()` and `GroupSettings`:
  ```json
  {
    "1. 啟程與多人同樂": {
      "icon": "heracles:quest_book",
      "iconEnabled": true,
      "background": "",
      "backgroundOpacity": 100
    }
  }
  ```
  - `icon` (`string`): item registry ID (`BuiltInRegistries.ITEM`, parsed via `ResourceLocation.parse`). Empty or invalid falls back to `minecraft:book`.
  - `iconEnabled` (`boolean`): `true` to show the item icon on the chapter tab.
  - `background` (`string`): background URL/path, default `""`.
  - `backgroundOpacity` (`int`): clamped `0..100`, default `100`.

---

## 2. Critical Codec Gotchas (from `javap` — DO NOT BREAK THESE!)

1. **`display.icon`, `tasks[].icon`, `rewards[].icon` (`ItemQuestIcon`)**: uses `ItemValue.CODEC` = `either(ItemStackCodec.STACK_CODEC, TagKey)`. **MUST be an object `{"id": "ns:item", "count": 1}` (or tag string `"#ns:tag"`), NEVER a bare item string `"ns:item"`!**
2. **`heracles:item` task**: field `"item"` is a **bare string** (`"ns:item"` or `"#ns:tag"`). Field `"collection"` is **REQUIRED** (no default in codec!) and must be **`"AUTOMATIC"`**.
3. **`heracles:item` reward**: field `"item"` uses `ItemStackCodec.CODEC`. Always write **`{"id": "ns:item", "count": N}`**.
4. **`heracles:kill_entity` task**: field `"entity"` is a **`RestrictedEntityPredicate` JSON object**: `{"type": "ns:entity_id"}` (NOT a bare string!).
5. **`heracles:structure` task**: plural field name **`"structures"`**, but value is a **SINGLE string** (`"ns:struct"` or `"#ns:tag"`), **NOT an array**!
6. **`heracles:biome` task**: plural field name **`"biomes"`**, but value is a **SINGLE string** (`"ns:biome"` or `"#ns:tag"`), **NOT an array**!
7. **`heracles:advancement` task**: plural field name **`"advancements"`**, value is a **JSON array (Set)** of strings (`["ns:path"]`).
8. **`heracles:xp` casing mismatch**:
   - **Task** (`heracles:xp`): `"xpType"` (**camelCase**) and `"collectionType"` (`"AUTOMATIC"`).
   - **Reward** (`heracles:xp`): `"xptype"` (**all lowercase**).
   - Valid `xpType`/`xptype` enum strings (`EnumCodec.of`): `"LEVEL"` or `"POINTS"`.
9. **`heracles:loottable` reward**: type ID has **NO underscore** (`"heracles:loottable"`), while its field **DOES** (`"loot_table"`).
10. **`settings` casing mismatch**: `"individual_progress"` is **snake_case**; `"unlockNotification"`, `"showDependencyArrow"`, `"autoClaimRewards"` are **camelCase**.
11. **`display.groups.<groupName>.position`**: 2-int JSON array **`[x, y]`**, NOT `{"x": x, "y": y}`.
12. **Mod Registry Traps Verified Against Real JARs**:
    - `dungeons-and-taverns-v4.4.4.jar` → data namespace is **`nova_structures`**, `dnt` is lang-only (**NO real `dnt:*` items exist**).
    - `xptome-1.21.1-2.4.jar` → use **`xpbook:xp_tome`** (NOT `xpbook:xp_book`, which is `"OLD - RIGHTCLICK TO CONVERT"`).
    - `Cataclysm 3.33` includes `cataclysm:scylla` (`cataclysm:acropolis`) and `cataclysm:maledictus` (`cataclysm:frosted_prison`).
    - `Mowzie's Mobs 1.8.2` uses `mowziesmobs:umvuthi` (NOT old `barako`).
    - `YUNG's` structures: `betterfortresses:fortress`, `betterstrongholds:stronghold`, `betterdungeons:*_dungeon`, `bettermineshafts:mineshaft_*`.
    - `registry_index.json` has **5,269 verified items** (all backed by `models/item/*.json` or `recipe` output), 536 entities, 285 structures, 172 biomes, 624 non-recipe advancements, 6 dimensions (`aether:the_aether`, `deeperdarker:otherside`, `irons_spellbooks:pocket_dimension`, `minecraft:overworld`, `minecraft:the_nether`, `minecraft:the_end`).
    - **Never invent or guess any ID** — validate against `registry_index.json` or the chapter JSONs (`registry_ch12.json`, `registry_ch36.json`, `registry_ch4.json`, `registry_ch5.json`, `registry_ch78.json`).

---

## 3. Exact 8 Chapters (`groups.txt`), Folders & Counts (Total: 134 Quests)

| Order | ASCII Folder | Exact `groups.txt` Display Name | Quests | Suggested Tab Icon |
|---:|---|---|---:|---|
| 1 | `ch1onboarding` | `1. 啟程與多人同樂` | 15 | `heracles:quest_book` |
| 2 | `ch2explorationfood` | `2. 探索準備與農夫料理` | 13 | `farmersdelight:cooking_pot` |
| 3 | `ch3combatloot` | `3. 神兵武裝與奇珍飾品` | 14 | `minecraft:netherite_sword` |
| 4 | `ch4magic` | `4. 雙軌魔法：奧術 × 魔藝` | 24 | `ars_nouveau:archmage_spell_book` |
| 5 | `ch5techstorage` | `5. 輕量機械與智慧倉儲` | 24 | `create:precision_mechanism` |
| 6 | `ch6dungeonsbosses` | `6. 地牢征途與史詩 Boss` | 20 | `cataclysm:the_incinerator` |
| 7 | `ch7dimensions` | `7. 異界維度遠征` | 16 | `aether:aether_portal_frame` |
| 8 | `ch8endgame` | `8. 終局榮耀：世界征服者` | 8 | `minecraft:nether_star` |

---

## 4. Reserved Cross-Chapter Milestone Quest IDs (For Ch.8 Dependencies)

Writers 1–4 **MUST** use these exact quest IDs for the milestone quests below so Writer 5 (Ch.8) can safely reference them in `dependencies`:

| Chapter | Milestone Description | Exact Reserved Quest ID |
|---|---|---|
| Ch.1 | Final milestone (Nether preparation / 整備前往地獄) | `ch1netherprep` |
| Ch.2 | Final milestone (Co-op feast / 團隊盛宴) | `ch2coopfeast` |
| Ch.3 | Final milestone (Fully geared / 武裝完備) | `ch3fullygeared` |
| Ch.4 (Upper branch) | Iron's Spells master (奧術宗師) | `ch4ironsmaster` |
| Ch.4 (Lower branch) | Ars Nouveau master (魔藝大法師) | `ch4arsmaster` |
| Ch.5 (Upper branch) | Smart storage hub (智慧倉儲中樞) | `ch5storagehub` |
| Ch.5 (Lower branch) | Create & Enchantment Industry master (機械附魔大師) | `ch5createmaster` |
| Ch.6 | Final milestone (Cataclysm conquest / 災變征服者) | `ch6cataclysmconquest` |
| Ch.7 (Aether branch) | Aether Gold Dungeon / Sun Spirit (天境太陽神) | `ch7aethersunspirit` |
| Ch.7 (Otherside branch) | Deeper & Darker Warden armor / Soul Elytra (幽匿守衛裝 / 靈魂鞘翅) | `ch7othersidewarden` |

---

## 5. Complete Verified Quest JSON Template

```json
{
  "dependencies": [
    "ch1firstshelter"
  ],
  "tasks": {
    "task1": {
      "type": "heracles:item",
      "title": "收集鐵錠 ×8",
      "icon": {
        "type": "heracles:item",
        "item": {
          "id": "minecraft:iron_ingot",
          "count": 1
        }
      },
      "item": "minecraft:iron_ingot",
      "amount": 8,
      "collection": "AUTOMATIC"
    }
  },
  "rewards": {
    "xp1": {
      "type": "heracles:xp",
      "xptype": "LEVEL",
      "amount": 3
    },
    "pack1": {
      "type": "heracles:selectable",
      "title": "自選補給包",
      "amount": 1,
      "rewards": {
        "opt_a": {
          "type": "heracles:item",
          "item": {
            "id": "minecraft:torch",
            "count": 32
          }
        },
        "opt_b": {
          "type": "heracles:item",
          "item": {
            "id": "farmersdelight:beef_stew",
            "count": 4
          }
        }
      }
    },
    "sync_nearby": {
      "type": "heracles:command",
      "title": "同步附近隊友進度 (64格)",
      "icon": {
        "type": "heracles:item",
        "item": {
          "id": "minecraft:compass",
          "count": 1
        }
      },
      "command": "heracles complete ch1ironage @a[distance=..64]"
    }
  },
  "display": {
    "title": "鋼鐵時代",
    "subtitle": {
      "text": "熔煉首批鐵錠，邁向實用裝備。"
    },
    "description": [
      "將粗鐵放入熔爐或高爐燒製成鐵錠。",
      "",
      "小提示：安裝 JEI 可直接查詢所有合成配方！"
    ],
    "icon": {
      "type": "heracles:item",
      "item": {
        "id": "minecraft:iron_ingot",
        "count": 1
      }
    },
    "icon_background": "heracles:textures/gui/quest_backgrounds/default.png",
    "groups": {
      "1. 啟程與多人同樂": {
        "position": [64, 0]
      }
    }
  },
  "settings": {
    "individual_progress": false,
    "hidden": "LOCKED",
    "unlockNotification": true,
    "showDependencyArrow": true,
    "repeatable": false,
    "autoClaimRewards": false
  }
}
```
> Note: `title` and `subtitle` use `ComponentSerialization.FLAT_CODEC` — both plain string `"鋼鐵時代"` and `{"text": "..."}` are valid in MC 1.21.1. Plain strings are simplest and cleanest!
> Note: `description` accepts a string or list of strings — always use a **list of strings** (`["line1", "", "line2"]`).

---

## 6. Exact Verified Task & Reward Types

### Tasks (`tasks.<key>`)
| Type ID | Required / Key Fields | Exact Value Format |
|---|---|---|
| `heracles:item` | `item`, `amount` (default 1), `collection` (REQUIRED) | `"item": "ns:id"` or `"#ns:tag"`, `"collection": "AUTOMATIC"` |
| `heracles:kill_entity` | `entity`, `amount` (default 1) | `"entity": {"type": "ns:entity_id"}` |
| `heracles:changed_dimension` | `to` (optional), `from` (optional) | `"to": "aether:the_aether"` (dimension ID string) |
| `heracles:structure` | `structures` | **SINGLE string**: `"cataclysm:burning_arena"` or `"#minecraft:village"` |
| `heracles:biome` | `biomes` | **SINGLE string**: `"minecraft:deep_dark"` or `"#minecraft:is_forest"` |
| `heracles:advancement` | `advancements` | **Array (Set)** of strings: `["minecraft:story/mine_diamond"]` |
| `heracles:check` | *(optional `title`, `icon`)* | Manual checkbox — ideal for voicechat/pingwheel/OPAC/QoL tutorial quests |
| `heracles:xp` | `amount`, `xpType`, `collectionType` | `"xpType": "LEVEL"`, `"collectionType": "AUTOMATIC"` (note camelCase!) |

### Rewards (`rewards.<key>`)
| Type ID | Required / Key Fields | Exact Value Format |
|---|---|---|
| `heracles:item` | `item` | `"item": {"id": "ns:id", "count": 4}` (optional `"components"`) |
| `heracles:xp` | `xptype`, `amount` | `"xptype": "LEVEL"` or `"POINTS"` (note lowercase `xptype`!) |
| `heracles:selectable` | `amount` (default 1), `rewards` (map of QuestReward) | Lets player pick `amount` reward entries from `rewards` |
| `heracles:command` | `command` | Runs with permission level 2, suppressed output, player's source |
| `heracles:loottable` | `loot_table` | `"loot_table": "ns:chests/..."` (type ID has NO underscore!) |

### `sync_nearby` CommandReward Template (Team Co-op Milestones / Bosses / Dimensions)
Include this on **key co-op milestone, boss-kill, structure-clear, and dimension-entry quests** (NOT every trivial check task, to keep noise down — definitely include on all 10 reserved milestones and every major boss!):
```json
"sync_nearby": {
  "type": "heracles:command",
  "title": "同步附近隊友進度 (64格)",
  "icon": {
    "type": "heracles:item",
    "item": {
      "id": "minecraft:bell",
      "count": 1
    }
  },
  "command": "heracles complete <EXACT_QUEST_ID> @a[distance=..64]"
}
```
- Verified via `CompleteCommand` + `QuestsProgress.completeQuest`: `completeQuest()` sets `complete = true` and syncs progress without auto-claiming rewards, so nearby teammates can still claim their own rewards (and **always keep `autoClaimRewards: false`**).
- `<EXACT_QUEST_ID>` **must** exactly match the filename stem without `.json`.

---

## 7. Valid `icon_background` Textures (9 Verified PNGs)

Use these exact strings for `display.icon_background`:
- `heracles:textures/gui/quest_backgrounds/default.png` — standard quests
- `heracles:textures/gui/quest_backgrounds/rounded_squares.png` — utility / QoL / storage / crafting stations
- `heracles:textures/gui/quest_backgrounds/circles.png` — exploration / biomes / structures / dimension entry
- `heracles:textures/gui/quest_backgrounds/diamonds.png` — major milestones & endgame trophies
- `heracles:textures/gui/quest_backgrounds/hexagons.png` — magic (Iron's Spells / Ars Nouveau)
- `heracles:textures/gui/quest_backgrounds/gears.png` — Create / tech / automation
- `heracles:textures/gui/quest_backgrounds/pentagons.png` — mini-bosses / dungeon clears
- `heracles:textures/gui/quest_backgrounds/octagons.png` — major bosses (Cataclysm / Aether / Wither / Dragon)
- `heracles:textures/gui/quest_backgrounds/hearts.png` — food / farming / co-op team feasts

---

## 8. Layout Grid Convention (ZERO Overlaps!)

- Horizontal step: **`x` step = `64`** (e.g., `..., -192, -128, -64, 0, 64, 128, 192, ...`)
- Vertical step: **`y` step = `52`** (e.g., `..., -104, -52, 0, 52, 104, ...`)
- Center each chapter layout around `[0, 0]`.
- Every quest within the same chapter **MUST** have a unique `[x, y]` coordinate pair (`min Euclidean spacing >= 52`).
- Use upper (`y < 0`) / lower (`y > 0`) parallel tracks cleanly for branching chapters (especially Ch.4 Magic and Ch.5 Tech/Storage, and Ch.7 Aether vs Otherside), converging at a diamond milestone when appropriate.

---

## 9. `collection: "AUTOMATIC"` Mandate & Reward Tiers

- **All `heracles:item` tasks MUST use `"collection": "AUTOMATIC"`** — never consume player gear/ingredients unless explicitly needed (and for this modpack, never consume!).
- **All `heracles:xp` tasks MUST use `"collectionType": "AUTOMATIC"`**.
- **Light-but-generous reward tiers** (keep early-game fun without trivializing progression; use **`heracles:selectable`** gift packs frequently so players pick what suits their build!):
  - **Tier 1 (Onboarding / Simple Check / Early Ch.1–2)**: `1–3` XP levels + small consumables/utility (`torch ×32`, `bread ×8`, `iron_ingot ×4–6`, `farmersdelight` stews, or selectable utility pack).
  - **Tier 2 (Mid-game Crafting / Early Magic & Create / Ch.2–5)**: `3–5` XP levels + `selectable` pack (`diamond ×2–4`, `emerald ×6–10`, `gold_ingot ×8–12`, `experience_bottle ×8`, `arcane_essence ×6`, `source_gem ×6`, `brass_ingot ×8`, `upgrade_base ×2`, `waystones:warp_scroll ×2`).
  - **Tier 3 (Dungeon Clears / Mini-Bosses / Advanced Tiers / Ch.3–6)**: `5–8` XP levels + generous `selectable` pack (`diamond ×4–6`, `netherite_scrap ×2`, `golden_apple ×4`, `totem_of_undying ×1`, mod materials like `cataclysm:ancient_metal_ingot` / `irons_spellbooks:arcane_essence` / `create:precision_mechanism`).
  - **Tier 4 (Major Bosses / Reserved Milestones / Ch.6–7)**: `8–12` XP levels + `selectable` trophy pack (`netherite_ingot ×1–2`, `enchanted_golden_apple ×1`, `experience_bottle ×24`, `diamond_block ×1`) + `sync_nearby` command reward.
  - **Tier 5 (Ch.8 Endgame Conqueror)**: `15–30` XP levels + celebratory `selectable` luxury/building/relic packs + `sync_nearby` command reward.
- **Language**: All player-facing text (`title`, `subtitle`, `description`, task/reward custom `title`) in natural, concise **Traditional Chinese (zh-TW, 台灣繁體中文用語)**.
