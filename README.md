# CubeFusion 0.3 — Prism

Two worlds, one engine. A ClassiCube 1.4.0 renderer with an experimental Java Edition 1.8–1.8.9 protocol bridge. No Java runtime. Windows and Linux x64 GitHub Actions builds; original ClassiCube mode stays available.

## Build on GitHub

Upload the contents of this repository (including `.github/workflows/ci.yml`) to GitHub. Open Actions → Build CubeFusion (Windows and Linux) → Run workflow. Download the Windows or Linux artifact, extract the inner ZIP or TAR.GZ and launch CubeFusion.exe or ./CubeFusion. The workflow compiles the existing upstream renderer, native C decoder, and bundles Node.js, the protocol library, Pillow and the frozen Python launcher. No local compilation is required. GitHub CI has not been run for this revision in the authoring environment.

## What's new in Prism

- Dark launcher, original cube logo, Windows executable icon, Linux window icon, Play / Appearance / Connection Log tabs, optional direct server address, local private inventory companion.
- Classic Protocol Extension negotiation: CustomBlocks, BlockDefinitions, BlockDefinitionsExt v2, EnvMapAspect, EnvColors, HeldBlock, SetHotbar, InventoryOrder, HackControl and MessageTypes. Unsupported clients fall back to the original byte mapping. InventoryOrder is negotiated but no custom inventory layout is sent.
- 219 renderer block definitions (189 Java mappings + 30 legacy fallback definitions), 148 texture slots, metadata-aware wool, stained glass, stained clay, logs, slabs, snow layers, thin doors, simplified beds, ladders, chests, farmland, cactus, panes, fence posts and other blocks. Raw Java block states are retained in the chunk cache. CPE single cuboids cannot represent arbitrary multipart Java models. Upper doors have an approximate orientation; connected fences/panes, stairs, block entity models, water levels and some metadata variants remain approximate. Unknown blocks fall back to legacy mappings. No exact Java rendering claim.
- Import an existing, local Java 1.8 resource pack ZIP or legitimately installed 1.8 JAR via Appearance. Converts supported block PNGs into a 256×256 atlas, using original generated textures when unavailable. Imported textures remain local. The bundled fallback art is original, not Mojang assets. Biome tint is a fixed approximation; animated textures use the first frame. Java model JSON, custom shaders, item textures, server resource-pack downloads and HD texture options in the launcher are not implemented.
- Local HTTP texture-pack delivery on loopback. Accept the ClassiCube texture pack prompt. Pack changes require restarting Minecraft mode. No public HTTP endpoint.
- Server inventory, container windows, cursor, item counts, selected Java hotbar slot, left/right click requests, transaction rejection acknowledgement, creative slot requests and server game mode tracking. Inventory GUI is a separate launcher window, not a native in-game inventory. Hotbar block icons sync using CPE; tools/food remain visible by name in the companion (not actual held-item models). Duplicate block types may be ambiguous in the renderer; /mc slot 1–9 or the companion selects an exact slot. Server may reject click predictions; full inventory prediction, crafting recipes, shift-click, drag and drop and enchantment GUIs are not implemented.
- Experimental survival block placement and timed digging. Server decides whether edits succeed. Digging approximates hardness and does not implement exact tool speed, held-button mining, enchantments or all vanilla mechanics. Creative item requests only when server reports creative. Flight permissions restricted by server mode/abilities; native movement/flight physics are not equivalent to Java. Adventure and spectator edits disabled. /mc use attempts a target interaction or held item use. No full combat, mobs, item entities or survival simulation. Health and hunger status text and approximate sky/fog time-of-day colors.

## Run

1. Launch CubeFusion. Optionally import a local pack in Appearance.
2. Enter a server address (or leave it blank to join from the lobby). Click Minecraft.
3. Complete Microsoft sign-in using the official device sign-in instructions shown in the private Connection Log, with an account that owns Java Edition and has multiplayer permissions. Do not share codes or tokens.
4. Accept the local texture pack prompt in ClassiCube. Open the launcher inventory with Alt+Tab → Open Java inventory. Use its hotbar row or `/mc slot 1` through `/mc slot 9`; use `/mc use` for interacting with a targeted block. Use `/mc join host:port`, `/mc leave`, `/mc status`, `/mc refresh`, `/mc respawn` as before.
5. Close the game and restart Minecraft mode when changing the resource pack.

## Tests and limits

`npm test` runs the original seven regression tests and five Prism tests. Both native and fallback decoders passed locally. Tests exercise mock Minecraft packets and loopback Classic traffic, not live servers. Linux Tk GUI creation and synthetic texture import were smoke-tested. Actual 1.4.0 rendering, Windows packaging, Microsoft sign-in and online inventory/mining behavior have not been verified for 0.3. Keep a copy of working 0.2.0. Use only servers where you have permission to connect with a nonstandard client.

## Developer commands

`npm install`, `npm run build:native`, `npm test`, `python -m pip install Pillow`, `python launch.py` (requires Tk and the ClassiCube executable). `python scripts/catalog.py` regenerates the palette; `python packtools.py` generates the original texture fallback atlas. `python packtools.py --source /path/to/local-pack.zip --output converted.zip --size 32` converts a local pack. The launcher uses the bundled 16px tile atlas. The bridge listens only on 127.0.0.1 and local inventory control uses a private temporary directory created by the launcher. Authentication files remain in the same user profile directory as 0.2.

## Credits and protocol references

Original renderer: https://github.com/ClassiCube/ClassiCube (upstream license bundled by CI). Protocol library: https://github.com/PrismarineJS/node-minecraft-protocol . Classic protocol extensions: https://wikivg.angelic.industries/index.php/Classic_Protocol_Extension . Java protocol schema: https://prismarinejs.github.io/minecraft-data/protocol/pc/1.8/ . CubeFusion bridge and original generated art: see LICENSE. Minecraft and ClassiCube are separate projects; CubeFusion is unofficial.
