# CubeFusion 0.4 — Prism Native

Two worlds, one engine. Unofficial experimental Java Edition 1.8–1.8.9 compatibility client with the supplied ClassiCube 1.4.0 source tree included and modified directly. The native C engine renders translated worlds; a local Node.js protocol bridge handles Java networking and Microsoft authentication. No Java runtime.

## Build entirely on GitHub

Commit the contents of this directory into your CubeFusion repository, including `.github/workflows/ci.yml` and `client/`. GitHub Desktop or Git is recommended because the vendored C engine contains many files. Open Actions → Build CubeFusion (Windows and Linux) → Run workflow. Download `CubeFusion-Windows-x64` or `CubeFusion-Linux-x64`, extract the inner ZIP/TAR.GZ, then launch CubeFusion.exe or ./CubeFusion. No local compilation is needed. The workflow compiles the patched C engine from this repository (not a downloaded stock executable), runs tests, and bundles Node.js, the protocol dependency, the native decoder and the frozen launcher. Builds target x64.

## What's new in 0.4

- Native C inventory screen, native nine-slot Java hotbar, exact slot selection including duplicate items, health/hunger HUD, item names and quantities, container windows, cursor, left/right click requests and a paged creative catalogue. The launcher remains the entry point for account login, packs, and a fallback inventory panel.
- Negotiated `CubeFusionInventory` and `PluginMessages` extensions isolate native Java-mode features from ordinary ClassiCube servers. Original Classic mode remains available.
- Native mesh generation for bed mattresses and separate legs, fences with neighbor-dependent rails, connected glass panes and iron bars, and upper doors following lower door orientation. Chunk boundary updates refresh neighboring geometry. The existing collision bounding boxes are unchanged. These are approximate handcrafted shapes, not arbitrary Minecraft model JSON or exact Java collision.
- Retains 219 block definitions, 148 texture tiles, colored blocks, slab heights, oriented logs, custom bounds and approximate sky colors. Local Java resource pack ZIP or legitimately installed 1.8 JAR import converts supported block textures and an item icon atlas; unsupported textures use original fallback art or names. No Mojang texture assets are bundled by this project. Biome tint is approximate and animations use the first frame.
- Native ray target interaction sends held item and target face to the bridge. Survival digging approximates hardness, supports cancellation and sends start/finish packets. No client-side predicted block edits in Java mode. Server remains authoritative. Creative selection is gated by server gamemode. Movement, item use, and survival mechanics are not equivalent to vanilla.
- Prism launcher identity and Windows game executable icon; bundled upstream Classic texture pack, license and credits.

## Controls

Launch Minecraft mode from the launcher, enter the server address, and follow the official Microsoft sign-in instructions in the private log. An account that owns Java Edition and has multiplayer permission is required. Accept the local texture pack prompt if shown. E (or configured inventory key) opens/closes the native inventory; Escape closes it. Left/right click slots. In creative mode Tab toggles the creative catalogue, PgUp/PgDn change page, click an item to request it in the selected hotbar slot (Shift-click requests one item). Number keys 1–9 select exact slots. Scroll follows the existing game input bindings. Standard game mouse buttons target blocks. Commands `/mc join host:port`, `/mc leave`, `/mc status`, `/mc slot 1`, `/mc use`, `/mc refresh`, `/mc respawn` remain available. Restart Minecraft mode to change texture packs. Ordinary ClassiCube mode uses normal Classic controls.

## Validation and known limitations

The supplied C engine compiled on Linux using its terminal software-rendered backend. Desktop-target syntax checks, the C geometry harness, and 14 Node tests passed with both native and fallback decoders. The local environment did not have desktop OpenGL development headers or a Windows cross compiler; GitHub desktop builds, in-game graphics, actual Microsoft login and live-server gameplay of this revision remain unverified. Inventory clicks are experimental: full transaction prediction, crafting, shift-click transfers, drag-and-drop and special container rules are incomplete; accepted clicks may require server slot updates. Exact held item models, mobs, combat, full physics, arbitrary Java models and infinite native chunks are not implemented. Keep a copy of the last working release. Use a nonstandard client only on servers that permit it.

## Source layout

`client/`: supplied ClassiCube 1.4.0 source and upstream license; `client/src/Fusion.c`, `Fusion.h`, `FusionMesh.h`, `FusionModels.h`: new native UI/mesh integration; `src/`: Minecraft protocol bridge; `native/`: C decoder; `assets/`: original project art/catalogue; `packtools.py`: texture converter; `launch.py`: launcher; `scripts/`: build, package and geometry tests. `npm test` runs mock protocol tests; `python scripts/models.py` regenerates model ID constants. `python packtools.py` regenerates the fallback atlas. Local development requires Node 22, Python/Tk/Pillow and platform C build tools. The bridge binds loopback only; account tokens and device codes must remain private.

## Attribution

ClassiCube: https://github.com/ClassiCube/ClassiCube (supplied source, upstream commit 38206c309f759fb7cec126e0857682d56eabbb08, see client/license.txt and client/credits.txt). Java network library: https://github.com/PrismarineJS/node-minecraft-protocol . Bridge and original project assets: root LICENSE. Minecraft and ClassiCube are separate projects; CubeFusion is unofficial.
