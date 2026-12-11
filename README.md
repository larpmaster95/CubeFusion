# CubeFusion 0.5 — Survival update

Two worlds, one engine. Unofficial experimental Java Edition 1.8–1.8.9 compatibility client with the supplied ClassiCube 1.4.0 source tree included and modified directly. The native C engine renders translated worlds; a local Node.js protocol bridge handles Java networking and Microsoft authentication. No Java runtime.

## Build entirely on GitHub

Commit the contents of this directory into your CubeFusion repository, including `.github/workflows/ci.yml` and `client/`. GitHub Desktop or Git is recommended because the vendored C engine contains many files. Open Actions → Build CubeFusion (Windows and Linux) → Run workflow. Download `CubeFusion-Windows-x64` or `CubeFusion-Linux-x64`, extract the inner ZIP/TAR.GZ, then launch CubeFusion.exe or ./CubeFusion. No local compilation is needed. The workflow compiles the patched C engine from this repository (not a downloaded stock executable), runs tests, and bundles Node.js, the protocol dependency, the native decoder and the frozen launcher. Builds target x64.

## What's new in 0.5 — Survival update

- ExtendedBlocks and ExtendedTextures negotiated on the local bridge. 500 custom definitions and 260 atlas tiles. Every Java 1.8 numerical block ID 1–197 has a catalog representation, with selected metadata variants (carpets, stained panes, stone variants, crop stages and doors). Raw Java states are preserved. Missing or invalid metadata falls back to a representative variant of the same block. This is ID coverage, not exact model/texture fidelity. All texture assets from Minecraft must come from a local, legitimately installed 1.8 JAR or resource pack; the included fallback is original procedural artwork. Some entity-textured blocks use representative art, biome tint and animation remain approximate. Classic-only connections retain their original behavior.
- Native entity ray picking and server-authoritative entity interaction, basic mob rendering for existing ClassiCube models (other mobs use a humanoid placeholder), item use/release and dropping, server velocity application, health/food and experience bar. Combat damage and item effects remain server-side. Projectile rendering, mob equipment and complete combat animation are not implemented.
- Crafting through the player inventory and server-opened crafting table. Normal left/right click, splitting and merging, cursor prediction and rejection rollback; the server computes recipe results. Special slots, recipe preview, shift transfers, drag distribution, enchanting and other container-specific rules remain incomplete. The native inventory is a slot grid, not an exact vanilla GUI.
- Java-mode native sprint/sneak state forwarding, slower sneak, edge protection, 0.6-block step, gravity/drag order, server knockback, and precise 1/4096-block movement messages carrying native on-ground state. This is an approximation of 1.8 physics, not an exact simulation. Original collision shapes and the finite map window are still limitations. Server anti-cheat compatibility has not been verified.
- Skins from Java player-list texture metadata, including the signed-in player's skin when supplied by the server. Short loopback URLs let ClassiCube use its existing skin downloader. The proxy only fetches official textures.minecraft.net hashes; its cache is memory-only and bounded. Slim model detection depends on ClassiCube's skin support, capes not implemented.

## Controls

Launch Minecraft mode, enter the server address, and follow Microsoft's sign-in instructions. Accept the local texture pack prompt. Press E for the player inventory (slot 0 is crafting output; slots 1–4 are crafting input; slots 5–8 are armor). Right-click a crafting table to open its server inventory, with output slot 0 and input slots 1–9. Left/right click slots, 1–9 select the hotbar, Ctrl for sprint and Shift to sneak, configured drop binding for dropping an item (Ctrl + drop for the stack). The normal mouse buttons interact with the game and release held-item use. Creative mode retains Tab and PgUp/PgDn catalogue controls. Commands `/mc join host:port`, `/mc leave`, `/mc status`, `/mc slot 1`, `/mc use`, `/mc refresh`, `/mc respawn` remain available. Restart Minecraft mode after changing packs. Use a server that allows nonstandard clients.

## Validation and known limitations

21 Node tests pass on both the native and JS decoder. Patched C files pass syntax checking; the Linux terminal software renderer linked with `make -C client terminal JOBS=8 RELEASE=1 LIBS="-lpthread -ldl -lm"`. The existing geometry harness passes. No desktop GL/Windows build or real multiplayer session was executed here. Desktop builds are delegated to GitHub Actions. Keep 0.4 as backup. Real Microsoft login, resource-pack rendering and remote skins require testing on a live server. This is an experimental feature expansion, not complete vanilla parity.

## Source layout

`client/`: supplied ClassiCube 1.4.0 source and upstream license; `client/src/Fusion.c`, `Fusion.h`, `FusionMesh.h`, `FusionModels.h`: new native UI/mesh integration; `src/`: Minecraft protocol bridge; `native/`: C decoder; `assets/`: original project art/catalogue; `packtools.py`: texture converter; `launch.py`: launcher; `scripts/`: build, package and geometry tests. `npm test` runs mock protocol tests; `python scripts/models.py` regenerates model ID constants. `python packtools.py` regenerates the fallback atlas. Local development requires Node 22, Python/Tk/Pillow and platform C build tools. The bridge binds loopback only; account tokens and device codes must remain private.

## Attribution

ClassiCube: https://github.com/ClassiCube/ClassiCube (supplied source, upstream commit 38206c309f759fb7cec126e0857682d56eabbb08, see client/license.txt and client/credits.txt). Java network library: https://github.com/PrismarineJS/node-minecraft-protocol . Bridge and original project assets: root LICENSE. Minecraft and ClassiCube are separate projects; CubeFusion is unofficial.
