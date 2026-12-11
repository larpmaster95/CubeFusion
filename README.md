# CubeFusion 0.6 — HORIZON

Two worlds, one engine. Experimental Minecraft Java 1.8–1.8.9 compatibility client using the supplied ClassiCube 1.4.0 native C engine, a local Node.js Java protocol bridge and Microsoft authentication. No Java runtime or separate Minecraft game process is used. Classic mode remains available.

## GitHub build (Windows and Linux x64)

Replace your CubeFusion repository with the contents of this source archive, including `.github/workflows/ci.yml` and `client/`. GitHub Desktop or Git is recommended. In **Actions → Build CubeFusion (Windows and Linux) → Run workflow**, build and download `CubeFusion-Windows-x64` or `CubeFusion-Linux-x64`. Extract the inner ZIP/TAR.GZ and run `CubeFusion.exe` or `./CubeFusion`. The workflow compiles the patched native renderer, runs C and Node tests, and packages the runtime, native decoder and frozen launcher. No local compiling is required.

## Continuous Java world streaming

- `CubeFusionChunks` is a new negotiated native extension. After the initial Minecraft world load, the bridge sends chunk columns individually as atomic, run-length-encoded 16-bit block updates. Unload packets clear the corresponding columns. A priority queue coalesces pending changes and prioritizes the player’s nearby terrain. Normal block updates remain small block packets.
- Java chunk positions remain signed global coordinates. A 192×256×192 native render cache (12×12 columns, 144 resident slots, about 18 MiB for two block planes) follows the player. A rebase copies only overlapping terrain to new local positions, clears entering space, shifts entity interpolation and player coordinates, and streams entering columns. Movement and block interactions include the current epoch; stale packets are ignored. Ordinary movement and same-dimension teleports no longer invoke `World_NewMap` or send Classic level-init/finalize packets. A dimension change or joining/leaving a server still loads a new world. Debug coordinates are adjusted to the global Java origin.
- This is a continuous **bounded sliding cache**, not a full replacement of every finite-array assumption in ClassiCube. Rebasing still invalidates GPU meshes (which are baked in local coordinates) and lighting, so it can produce a brief render hitch; the visible region is limited by the cache and the server's view distance. It does not create terrain independently of the Minecraft server. Very distant teleports wait for the destination chunk. Older clients without the extension retain the legacy 96×96 full-map behavior.

## Blocks and appearance

- 711 custom definitions, 297 atlas tiles; all 197 non-air base numerical block IDs of Java 1.8 are represented, with 16-bit IDs and selected metadata-aware variants. 104 oriented stair models, connected fences and stained panes, extra sapling/leaf species, flowers, slabs, crop stages, rails, trapdoors and oriented furnace faces. Some metadata still aliases a representative state of the same block. Exact collision shapes, complex multipart models, biome-specific tint, animation, chest/banner tile entities and other special rendering remain incomplete.
- **Use your local `client.jar`**: put it next to the compiled launcher before opening it, or choose **Appearance → Import Java 1.8 resource pack (.zip or .jar)**. The converter reads supported PNG assets, resolves alias names, approximates chest atlas faces, builds the block and item atlas, and imports the local GUI widgets/icons, player inventory, crafting and generic chest sheets. The imported pack is saved locally in `~/.cubefusion/appearance-0.6.zip`; reset it in Appearance. Accept the in-game local texture pack prompt and restart Minecraft mode after changing packs. The JAR and its textures are **not** bundled in this source release. The included fallback is original generated art.
- Minecraft-style native nine-slot hotbar, selected-slot outline, item icons and quantities, hearts, hunger, XP bar and level. Solid block icons have a simple isometric projection. Player inventory and crafting table have distinct slot positions; chest windows use a chest layout; other containers and creative catalogue use a generic layout. Cursor stack and hover tooltip are drawn in the native UI. The pause menu in Java mode uses Back to game, Options, Resource packs, Controls, and Disconnect (returns to the local lobby). Imported GUI button and crosshair textures also apply to game menus. The UI uses the native font and does not reproduce all vanilla screens, entity previews, armor display or animations.

## Gameplay retained from 0.5

Server-authoritative inventory, crafting click transactions, entity interaction, basic mob models, health/food/XP updates, sprint/sneak, movement precision, server knockback, and player skins from official profile texture metadata. Survival/combat/collision and nonstandard-client compatibility remain experimental. There is no complete vanilla recipe book, full projectile/mob animation, special container interaction, or exact physics implementation.

## Controls

Choose Minecraft mode, enter server address and follow the official Microsoft sign-in instructions in the private launcher log. Press E for inventory, right-click a crafting table for server crafting, 1–9 or scroll for hotbar, Ctrl sprint, Shift sneak, configured drop binding to drop. Tab in creative inventory opens the creative catalogue; PgUp/PgDn change its page. `/mc join host:port`, `/mc leave`, `/mc status`, `/mc slot 1`, `/mc use`, `/mc refresh` and `/mc respawn` remain available. `/mc refresh` schedules a chunk refresh rather than loading a whole new level in native streaming mode. Use a server that permits nonstandard clients.

## Validation scope

25 mock Node tests pass using the JS fallback and native N-API decoder. The C column test exercises actual native chunk packet decoding, atomic writes, 16-bit IDs, malformed and stale packets, overlap preservation, entity shifts and distant rebases. The JS integration walks 220 blocks across multiple cache origins and teleports to a distant negative coordinate without new level packets. Native geometry tests and a Linux terminal/software-renderer link build pass. The desktop Windows/OpenGL builds, live Microsoft login, live server performance and visual fidelity have not been verified here; use GitHub Actions for the actual desktop build. Keep the previous working release as a backup.

## Source layout

`client/`: supplied ClassiCube 1.4.0 source and upstream license. `client/src/FusionChunks.c`: native streaming and rebase. `src/chunks.js`: bridge chunk queue and codec. `client/src/Fusion.c`: HUD and inventory. `FusionMesh.h` / `FusionModels.h`: multipart meshes. `packtools.py`: local asset converter. `scripts/`: build, package, model generation and C regression tests. `npm test` runs mock tests. `python scripts/models.py` regenerates model tables. `python packtools.py` regenerates the original fallback atlas. Do not commit the locally imported Minecraft assets or Microsoft account tokens.

ClassiCube: https://github.com/ClassiCube/ClassiCube (supplied source, upstream commit 38206c309f759fb7cec126e0857682d56eabbb08, see client/license.txt and credits.txt). Java networking: https://github.com/PrismarineJS/node-minecraft-protocol. CubeFusion is unofficial; the two games are separate projects.
