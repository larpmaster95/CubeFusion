# CubeFusion 0.13.0 — ARCHIVE

A native ClassiCube-derived Java 1.8.9 compatibility client. This release extends NEXUS 0.12.0's resource handling and menus. The engine is C; the network bridge and original local simulation are JavaScript. No Java runtime is required.

## What changed

- **Complete local resource preservation:** importing your own `client.jar` stores all supported non-executable resources, including model JSON, blockstates, PNGs, font metadata, language files, shader source, text files, animation metadata and pack artwork in `fusion-java-assets.zip`, with a SHA-256 manifest. This inner archive avoids basename collisions in ClassiCube's texture loader. The source JAR and extracted resources are NOT included in this GitHub package. The converter rejects unsafe paths, duplicate entries and excessive sizes; it never executes imported classes or shaders. The actual supplied JAR contained 3,085 resources under `assets/minecraft/` plus `pack.png`; every byte of those 3,086 entries was preserved locally. It contained no OGG audio. Archive preservation is not equivalent to rendering/executing every resource.
- **Minecraft-mode main menu:** choose Minecraft Main Menu on the Play tab. A separate launcher window uses a scrolling projection of the locally imported six-face panorama, the title sprite, and the widget button textures. Singleplayer opens the existing world workflow; Multiplayer opens a real saved-server/address selection window; account/options, resource packs and return buttons route to the launcher. Original fallback artwork is used without a JAR. The main menu is part of the desktop launcher, not a native C title screen. The old ClassiCube launch flow is unchanged.
- **Native container layouts:** dispenser/dropper, hopper, brewing stand, enchanting table, anvil, villager, beacon and horse inventory textures and protocol slot positions. Unknown slot counts retain the generic inventory. Standard slot clicks remain server-authoritative. The enchanting table accepts one of three server-advertised choices and forwards protocol-47 enchant_item; only valid active offers are enabled. The GUI does not implement all special actions (anvil name input, villager trade selection, beacon power selection, animated horse preview, full brewing progress or full offline equivalents). Layout coverage is not a claim that all container gameplay exists.
- **Weather artwork:** native clouds, rain and snow loaders now consume the corresponding local Java textures. Existing model baking, item icons, skin/cape/head/banner support, font conversion, HUD, continuous chunks, local mobs, redstone and movement paths remain intact.

## Build & launch

Replace your repository with this source tree, including `.github/workflows/ci.yml` and `client/`. Run **Actions → Build CubeFusion (Windows and Linux)**. Extract the appropriate packaged artifact. Start `CubeFusion.exe` on Windows or `./CubeFusion` on Linux. Import your own `client.jar` in Appearance (or place it beside the launcher before its first startup). The new pack cache is `~/.cubefusion/appearance-0.13.zip`; older packs, worlds and authentication caches are retained. Click **Minecraft Main Menu**. Accept the local in-game resource pack prompt and restart Java mode after changing packs. No local compiler is required.

## Tests and limitations

78 Node tests passed in each decoder mode; the native decoder binary was reused from 0.12 because its source is unchanged. Four archive/import tests and one native container layout harness passed. The entire C engine compiled and linked on Linux with its terminal/software renderer (the local environment required linking versioned Xi/GL libraries). A Linux Xvfb smoke test opened the launcher, panorama and server selector. JAR import resolved all 315 catalogue texture slots and verified all 3,086 archived resources against the original bytes. Actual Windows/Linux GPU builds, live server menus and Microsoft login are unverified. Github CI adds tests for the new importer and layout code. No proprietary assets are bundled. Full model/animation/Unicode/GUI/physics/gameplay parity and shader execution are not implemented. Archived assets are not automatically usable until an engine path consumes them.

---

## Previous release documentation

# CubeFusion 0.12.0 — NEXUS (Models, Mobs and Redstone)

An experimental native ClassiCube / Minecraft Java 1.8.9 protocol-47 compatibility client. This update builds on 0.11.0, not on Minecraft source. The renderer and movement path are C; the network translation and original offline simulation are JavaScript. No Java runtime is required, and no Minecraft JAR or extracted assets are distributed.

## New in 0.12

- **Native model baking:** the local importer now resolves Java 1.8 block-state variants, model parents, texture indirection, per-face UVs, element rotations, and block-state rotations into textured native quads. The catalog preserves existing IDs and adds metadata-specific definitions, including colored redstone signal levels. Models and additional texture tiles are loaded from the locally generated texture pack. All mesh face counts are 32-bit and large draw ranges are split to fit the GPU index buffer. Air, barrier and older-client palette safeguards remain intact. Supported models include levers, torches, rails, ladders, buttons, pressure plates, hoppers, cauldrons, brewing stands, stairs (straight), trapdoors, fence gates, slabs, crops, flowers, piston geometry and more. The renderer still uses procedural fallbacks for many neighbor-derived states and special tile-entity models. Weighted variants choose the first model; UV lock, exact biome tint, connected stair corners and arbitrary model namespaces are not fully implemented. Do not confuse coverage of numerical states with full visual parity.
- **Offline creatures:** eight local creature types (pig, sheep, cow, chicken, zombie, skeleton, spider, creeper), day/night spawning, simple wandering, local obstacle avoidance and pursuit, gravity, basic contact damage and local entity interaction/drops. New native cow mesh and local cow texture import. Multiplayer mob movement remains server-authoritative. Several other multiplayer species still have placeholder models. The offline hostile types use simplified shared melee behavior; no bow AI, creeper explosions, breeding, taming, full pathfinding, mob persistence or vanilla spawning rules yet.
- **Offline redstone:** bounded nearby circuit solver, wire attenuation and clearing unpowered loops, levers, timed buttons, player-activated pressure plates, delayed directional repeaters, simple torch inversion, comparator compare/subtract and basic container fullness, daylight sensors, lamps, powered door/gate/trapdoor edges, and basic normal/sticky pistons with blocked movement checks. Redstone dust displays power-dependent colors. Basic circuits are single-height and direct-neighbor; not all indirect power, vertical dust, quasi-connectivity, redstone torches' directional rules, repeater locking, piston timing, entity collisions, comparator inputs or other vanilla rules are implemented. Multiplayer receives redstone block changes from the server rather than running local simulation.
- **Native Java-mode movement:** swept Y/X/Z AABB clipping, two-part straight stair collision, step-up attempt, sneak edge protection, grounded/air friction, normal/ice/slime surface coefficients, gravity, jump, liquid drag, ladder limits and basic soul sand/slime response. This is a closer independent implementation, not tick-for-tick vanilla parity. Complex collision shapes, dynamic liquids, entity pushing and creative flight are not fully matched. Classic mode uses the existing ClassiCube movement path.

## Build and run

Upload the complete source tree (including hidden `.github`) and run **Actions → Build CubeFusion (Windows and Linux)**. Rebuild both native engine and bridge. Import your local Minecraft 1.8 JAR again in Appearance; the 0.12 pack cache is separate (`appearance-0.12.zip`). The previous pack is not deleted. Your account cache and local worlds are retained. Back up the worlds before testing.

For local verification, create a creative flat world. Place a lever, a short horizontal line of redstone dust, and a lamp adjacent to the end. Toggle the lever and check that the wire changes brightness and the lamp turns on and off. Try a repeater facing the lamp and a piston facing a stone block. Test movement on stairs, slabs, ice, water and slime in local worlds first. The simulation spawns animals during daytime and basic hostile mobs at night.

## Verification

75/75 Node tests passed in both the C decoder and JS fallback modes. Four synthetic model-baker tests and four native C harnesses passed (mesh counts, ID guard, chunks and movement). Full Linux terminal/software renderer compiled and linked. Local JAR import and record validation completed. Desktop GPU builds and visual behavior, Microsoft login and live multiplayer were not verified here. No claim of exact full vanilla compatibility.

---

## Previous release documentation

# CubeFusion 0.11.0 — Foundations Update

This is an experimental native ClassiCube / Java 1.8 protocol-47 client, not a complete reimplementation of vanilla Minecraft. It builds on the 0.10.0 Mechanics source. The C engine renders the world, GUI, particles and movement; the Node bridge handles network packets and the independent local-world simulation. The supplied Minecraft JAR is used only as a local asset source; Java bytecode is not translated or redistributed.

## New features

- Native furnace screen for Minecraft-mode multiplayer and local worlds, with progress and fuel indicators. Uses the local resource pack furnace GUI when imported, or the original fallback layout. Added protocol-47 container property handling and output-slot prediction.
- Persistent singleplayer chests and furnaces, fuel consumption, smelting, lit furnace state and container quick transfer. Containers are stored as optional fields in the existing local-world JSON save format. No double chests or hoppers yet.
- Original local crafting rule additions (tools, several armor sets, building materials and utilities). The existing PrismarineJS minecraft-data dependency is now also declared directly; its versioned static recipes are interpreted with metadata matching, shaped/mirrored and shapeless inputs, and supported remaining-container results. Dynamic recipes and unsupported multi-count rules are not complete. The dependency-backed path is tested with synthetic recipe fixtures here, not a full installed data set.
- Local food consumption with a 32-tick hold, cancellation, exhaustion, approximate regeneration/starvation, underwater air and drowning, tool wear, basic drops, door toggling, and bed/door placement. These are simplified simulations; not full vanilla gameplay.
- Native air bubble HUD, mining progress indicator, nearby server-confirmed block-break particles and existing engine sound effects. Right-click interactions on common containers and doors are debounced; multiplayer remains server-authoritative.
- Existing 4096-slot block palette, chunk streaming, resource importer, accounts, menus, head/cape/banner/scoreboard systems and original Classic mode retained.

## Build and test

Upload the whole source tree, including `.github/workflows/ci.yml`, then run Build CubeFusion (Windows and Linux). Rebuild the bridge and native engine together. Reimport your own `client.jar` in Appearance to enable the furnace GUI texture. No proprietary JAR or its extracted assets are included in this ZIP.

Local verification: 66 tests passed with native C decoder and 66 with the JS fallback, using no npm-installed protocol/data dependencies; mesh, block-ID and chunk C test harnesses passed. The full terminal/software-rendered Linux C executable compiled and linked. Python launcher/importer syntax checked, and your local JAR resolved 299/299 existing terrain slots and the furnace GUI texture. Desktop GPU builds, the installed recipe data set, real Microsoft authentication and live multiplayer have not been verified locally. GitHub CI installs the dependencies and runs the tests and package smoke checks.

## Not yet implemented completely

Exact vanilla models, arbitrary JSON model import, all 1.8 metadata/collision variants, exact physics and PvP, full mobs and AI, projectiles, entity equipment, all animations/sounds/particles, dimensions, redstone, enchanting, brewing, specialized menus, complete Unicode and exact vanilla world generation. Minecraft's compiled JAR cannot simply be converted into a working native C game by extracting it. Keep your working prior build and back up saves before testing.

---

## Previous release documentation (0.10.0 and earlier)

# CubeFusion 0.10.0 — Mechanics Update

**Experimental, not full vanilla Java parity.** This update builds on 0.9.1 and retains its resource-pack packaging fix, launcher login, local worlds, continuous chunks, 4096-slot palette and Classic mode. Both bridge and native engine must be rebuilt together.

### New in 0.10.0
- Survival mining uses incremental 20 Hz progress, with approximate material/tool rules, efficiency enchantments, haste, fatigue, airborne and underwater penalties. Server still decides the result. Bedrock and barriers remain protected.
- Speed, slowness and jump boost effects update the native movement controller. Sprint jumps use a forward impulse; standard local speed settings no longer multiply Java-mode horizontal velocity. This is not exact vanilla movement or collision.
- Rain start/stop packets map to negotiated CPE weather.
- Shift-click, number-key swapping, Q/Ctrl+Q and outside cursor clicks are forwarded to the server. Special operations use authoritative slot updates. Offline worlds implement basic player inventory transfers; offline dropping removes stacks rather than spawning item entities. Shift-crafting offline remains unsupported.
- Native modal death/respawn menu and brief damage tint. Respawn requests wait for server acknowledgement.
- Additional offline crafting shapes (chest, torch, cobblestone slabs, bed, wooden door, ladder) and approximate fall damage. No complete vanilla recipe, redstone, mob or entity simulation.
- Existing server-authoritative multiplayer, animations, local asset importer and account systems are retained. Full GUI parity, all sound/particle/animation features, complete collision and PvP, native Unicode, and live interoperability remain unfinished.

### Verification
Run `npm test` to exercise bridge regressions, including the seven new mechanics tests. GitHub Actions continues to compile the bundled C engine and package Windows/Linux artifacts. No Minecraft JAR or extracted proprietary assets are distributed. Use your own local asset importer.

---


Experimental native ClassiCube / Minecraft Java 1.8.9 protocol-47 compatibility client, built from the supplied ClassiCube 1.4.0 engine. The project remains a partial implementation, not a replacement with full vanilla parity.

## 0.9.1 resource pack hotfix

The frozen importer resolves cp437.json beside the explicit catalog.json path, rather than relative to the PyInstaller _internal module directory. The packaged launcher self-test now imports a synthetic texture pack with an ASCII font and checks the output ZIP. Existing users can temporarily copy assets/cp437.json to _internal/assets/cp437.json. No user saves or account caches need to be removed.

## What's new in Aurora

- **4,096 renderer block slots** (IDs 0–4095). The desktop engine's arrays, 12-bit world mask, CPE definition validation and native chunk handling support this range. New `CubeFusionBlocks4096` negotiation prevents sending high IDs to legacy 768-slot clients. Air remains ID 0. The original 767 definitions remain; 12 new metadata definitions exercise the expanded range. Chest orientation definitions share approximate chest artwork. Vertical dispensers and droppers have new texture slots. Capacity is not a claim that 4,096 distinct vanilla blocks exist.
- **Launcher accounts:** sign in or refresh from Account before starting online multiplayer. Cached authentication remains in `~/.cubefusion/auth/` and profile metadata (not tokens) is sent to the launcher UI. An offline username profile is explicitly selectable for offline-mode servers and local play only. No automatic downgrade to offline mode. Microsoft authentication and ownership checks remain required for online-mode servers.
- **Aurora launcher:** original dark design with gradient/geometry hero, Account, Play, Appearance, Unicode Chat and Logs tabs. Recently entered server addresses and offline profile settings are saved locally. The supplied GitHub packaging workflow builds the launcher with the native client and runtime.
- **Font:** local JAR importer builds a CP437-aligned bitmap font from Java ASCII and Unicode-page images; bridge text no longer replaces all non-ASCII symbols. In-game text still has ClassiCube's 256-character limitation; the separate UTF-8 launcher chat preserves arbitrary Unicode text, with platform font support. Native full Unicode, rich text, bidi and custom resource pack glyph rendering are not complete.
- **Animation and PvP:** local attack arm swing and server arm-animation packet handling, plus local animated terrain strips converted into ClassiCube's animation format. Fixed interval playback only; per-frame durations, interpolation, all entity/held-item animations and exact Minecraft PvP physics remain incomplete. No automated attacks or altered reach. Existing normal multiplayer, BedWars sidebar, shops, barriers, heads, capes, banners and world streaming retained.
- **Menus:** Java-mode pause menu and options category layout now provide direct video, controls, chat, sound, resource pack and interface settings; ordinary ClassiCube options remain intact. Not all vanilla screens are implemented.

## Verification scope

50/50 automated Node tests in each decoder mode. Native C regression tests cover ID 4095, legacy negotiation bounds, no air alias, chunk commits and mesh geometry. Linux terminal/software renderer compiled and linked; launcher GUI opened under Xvfb. Supplied local JAR importer resolved 299/299 terrain slots, generated eight animated texture strips and a bitmap font. Windows desktop and Linux GPU builds, real Microsoft login and live multiplayer were not tested in this environment. The original Minecraft JAR and extracted artwork are not bundled.


## GitHub build (Windows and Linux x64)

Replace your CubeFusion repository with the contents of this source archive, including `.github/workflows/ci.yml` and `client/`. GitHub Desktop or Git is recommended. In **Actions → Build CubeFusion (Windows and Linux) → Run workflow**, build and download `CubeFusion-Windows-x64` or `CubeFusion-Linux-x64`. Extract the inner ZIP/TAR.GZ and run `CubeFusion.exe` or `./CubeFusion`. The workflow compiles the patched native renderer, runs C and Node tests, and packages the runtime, native decoder and frozen launcher. No local compiling is required.

## 0.8 PvP Update

- **Barrier fix:** Java block 166 now uses low custom ID 50 (invisible, solid full cube) in both enhanced palettes. The basic fallback maps it to solid glass instead of air. Compact 16-bit mappings preserve the correct bytes even without full custom texture negotiation. This targets the falling-through-lobby-floor issue; the specific live server has not been tested.
- **BedWars HUD:** new 15-row native scoreboard sidebar follows the server's objectives, scores and team prefixes/suffixes. Server title/subtitle and action-bar messages use native announcement slots, with approximate timing. Shop item display names from NBT and equipped armor icons are now supported. Existing health, XP, hotbar, crafting and container synchronization remain.
- **PvP compatibility:** server explosion block updates and additive velocity are handled alongside existing entity interaction, hit targeting, sprint/sneak and server knockback. Arm animation is sent on a new click rather than each held-button poll. No automatic attacks, modified reach or anti-cheat evasion. Exact vanilla combat, projectile models, effects, armor models and physics are still incomplete.
- **Player heads:** skull tile entity action 4 reads embedded Owner/SkullOwner texture properties, validates official texture hashes, and uses the existing loopback skin cache. The native renderer draws a six-faced half-block head with standing/wall placement. Default skull types and heads without a texture use a simplified fallback block; name-only lookup, outer hat layers and exact skull rotation are not complete. Shares the 32 nearby decoration slots with banners and map frames.
- **Blocks:** 779 palette entries (including 12 new extended-ID definitions), with wall head orientations, ladder orientations, open/closed wood gate states and revised chest, pressure plate and door bounds. Every non-air numerical Java 1.8 block ID remains mapped; metadata coverage and complex models are not exact vanilla. Open gates currently have a simplified invisible shape.
- **Local add-ons:** declarative JSON HUD options, not executable Java Forge or Fabric mods. Create `~/.cubefusion/mods/` and copy `examples/mods/minimal-hud.json` there; edit `hud.scoreboard` and `hud.showTitles`, then restart the bridge. Only API version 1 and boolean options are accepted. No server-supplied or executable mods are loaded by this API. Existing ClassiCube plugin support is unchanged; use trusted plugins and follow server rules.
- Retains 0.7.1 connection diagnostics, local worlds, resource packs and Microsoft authentication cache. No original Minecraft JAR or extracted artwork is included.

**Validation for 0.8:** 41/41 Node tests in both fallback and native C decoder modes, C chunk and mesh tests, Python syntax checks, and a complete Linux software/terminal renderer compile/link using available system libraries. Windows and desktop OpenGL builds are configured in GitHub Actions, not run locally. Neither the specific BedWars server nor live profile texture fetching was verified. A successful build/test is not proof of live server compatibility or full vanilla parity.

## Frontier additions

- **Singleplayer:** choose Singleplayer in the launcher, enter a world name, then choose creative/survival, numeric seed and flat/hills. Re-enter the same name to resume. Original seeded hills, water, trees and ores stream from a local in-process world backend with no Microsoft sign-in, Java or internet required. Block edits, player position, health, hotbar and inventory save to `~/.cubefusion/worlds/<name>.json`. Saves are atomic, periodic and on normal disconnect; `/save` requests an immediate save. Basic mining, placing, inventory clicks, plank/stick/crafting table/furnace recipes and creative catalogue supported. This is **not** Mojang terrain generation, Anvil save compatibility or full vanilla survival; mob AI, redstone, furnaces, most recipes, dimensions and complete hunger/damage simulation are not implemented. Back up saves before upgrading.
- **Capes:** official profile CAPE texture hashes are validated and served through a loopback image cache. Native player models draw a textured cape with simple movement sway. Only capes supplied by the server/player profile are rendered; no cape unlock or account changes. Exact cloth animation and slim model differences remain approximate.
- **Server decorations:** `CubeFusionDecorations` negotiates a separate native RGB565 textured-surface stream, limited to 32 nearby surfaces. Tile entity action 6 supplies banner base dye and patterns; local mask assets compose a cloth texture. Standing banners use a slim pole, and wall banners have an independent cloth quad. The protocol also tracks map data patches and item frame entity metadata, and draws filled map images in the world (including many server map advertisements). Map rotation and placement are approximate, not all server ad systems are map-based. Title/subtitle packets have a chat fallback, not a full animated title screen. Banner and frame placement on live servers remains unverified.
- **JAR importer:** all 297 previously supported terrain textures, 39 banner pattern masks and nine entity texture files resolved from the supplied JAR in local tests. The imported pack adds supported player/mob textures, alongside the prior UI and item sprites. These local assets are not redistributed. Existing 0.6 users should import the JAR again. Unsupported Java models, sound events, shaders, recipes, animations, other GUIs and game logic are not automatically converted.
- **Bug fixes:** avoid full cube placeholder for banner blocks, clear decoration and cape resources on disconnect, support signed map dimensions, bound decoration storage and upload work, save local worlds on graceful shutdown, and preserve the existing native stream and Classic mode.

## Continuous Java world streaming

- `CubeFusionChunks` is a new negotiated native extension. After the initial Minecraft world load, the bridge sends chunk columns individually as atomic, run-length-encoded 16-bit block updates. Unload packets clear the corresponding columns. A priority queue coalesces pending changes and prioritizes the player’s nearby terrain. Normal block updates remain small block packets.
- Java chunk positions remain signed global coordinates. A 192×256×192 native render cache (12×12 columns, 144 resident slots, about 18 MiB for two block planes) follows the player. A rebase copies only overlapping terrain to new local positions, clears entering space, shifts entity interpolation and player coordinates, and streams entering columns. Movement and block interactions include the current epoch; stale packets are ignored. Ordinary movement and same-dimension teleports no longer invoke `World_NewMap` or send Classic level-init/finalize packets. A dimension change or joining/leaving a server still loads a new world. Debug coordinates are adjusted to the global Java origin.
- This is a continuous **bounded sliding cache**, not a full replacement of every finite-array assumption in ClassiCube. Rebasing still invalidates GPU meshes (which are baked in local coordinates) and lighting, so it can produce a brief render hitch; the visible region is limited by the cache and the server's view distance. Multiplayer terrain is server-supplied; the new local world backend generates offline terrain. Very distant teleports wait for the destination chunk. Older clients without the extension retain the legacy 96×96 full-map behavior.

## Blocks and appearance

- 779 custom definitions, 299 atlas tiles; all 197 non-air base numerical block IDs of Java 1.8 are represented, with 16-bit IDs and selected metadata-aware variants. 104 oriented stair models, connected fences and stained panes, extra sapling/leaf species, flowers, slabs, crop stages, rails, trapdoors and oriented furnace faces. Some metadata still aliases a representative state of the same block. Exact collision shapes, complex multipart models, biome-specific tint, animation, chest tile entities and other special rendering remain incomplete.
- **Use your local `client.jar`**: put it next to the compiled launcher before opening it, or choose **Appearance → Import Java 1.8 resource pack (.zip or .jar)**. The converter reads supported PNG assets, resolves alias names, approximates chest atlas faces, builds the block and item atlas, and imports the local GUI widgets/icons, player inventory, crafting and generic chest sheets. The imported pack is saved locally in `~/.cubefusion/appearance-0.9.zip`; reset it in Appearance. Accept the in-game local texture pack prompt and restart Minecraft mode after changing packs. The JAR and its textures are **not** bundled in this source release. The included fallback is original generated art.
- Minecraft-style native nine-slot hotbar, selected-slot outline, item icons and quantities, hearts, hunger, XP bar and level. Solid block icons have a simple isometric projection. Player inventory and crafting table have distinct slot positions; chest windows use a chest layout; other containers and creative catalogue use a generic layout. Cursor stack and hover tooltip are drawn in the native UI. The pause menu in Java mode uses Back to game, Options, Resource packs, Controls, and Disconnect (returns to the local lobby). Imported GUI button and crosshair textures also apply to game menus. The UI uses the native font and does not reproduce all vanilla screens, entity previews, armor display or animations.

## Gameplay retained from 0.5

Server-authoritative inventory, crafting click transactions, entity interaction, basic mob models, health/food/XP updates, sprint/sneak, movement precision, server knockback, and player skins from official profile texture metadata. Survival/combat/collision and nonstandard-client compatibility remain experimental. There is no complete vanilla recipe book, full projectile/mob animation, special container interaction, or exact physics implementation.

## Controls

Choose Minecraft mode, enter server address and follow the official Microsoft sign-in instructions in the private launcher log. Press E for inventory, right-click a crafting table for server crafting, 1–9 or scroll for hotbar, Ctrl sprint, Shift sneak, configured drop binding to drop. Tab in creative inventory opens the creative catalogue; PgUp/PgDn change its page. `/mc join host:port`, `/mc leave`, `/mc status`, `/mc slot 1`, `/mc use`, `/mc refresh` and `/mc respawn` remain available. `/mc refresh` schedules a chunk refresh rather than loading a whole new level in native streaming mode. Use a server that permits nonstandard clients.

## Validation scope

30 mock Node tests pass using the JS fallback and native N-API decoder. The C column test exercises actual native chunk packet decoding, atomic writes, 16-bit IDs, malformed and stale packets, overlap preservation, entity shifts and distant rebases. The JS integration walks 220 blocks across multiple cache origins and teleports to a distant negative coordinate without new level packets. Native geometry tests and a Linux terminal/software-renderer link build pass. The desktop Windows/OpenGL builds, live Microsoft login, live server performance and visual fidelity have not been verified here; use GitHub Actions for the actual desktop build. Keep the previous working release as a backup.

## Source layout

`client/`: supplied ClassiCube 1.4.0 source and upstream license. `client/src/FusionChunks.c`: native streaming and rebase. `src/chunks.js`: bridge chunk queue and codec. `client/src/Fusion.c`: HUD and inventory. `FusionMesh.h` / `FusionModels.h`: multipart meshes. `packtools.py`: local asset converter. `scripts/`: build, package, model generation and C regression tests. `npm test` runs mock tests. `python scripts/models.py` regenerates model tables. `python packtools.py` regenerates the original fallback atlas. Do not commit the locally imported Minecraft assets or Microsoft account tokens.

ClassiCube: https://github.com/ClassiCube/ClassiCube (supplied source, upstream commit 38206c309f759fb7cec126e0857682d56eabbb08, see client/license.txt and credits.txt). Java networking: https://github.com/PrismarineJS/node-minecraft-protocol. CubeFusion is unofficial; the two games are separate projects.

## 0.7.1 connection hotfix

Duplicate join attempts are ignored while connecting. The private connection log records authentication, TCP connection, protocol state, world login, world readiness, last incoming/outgoing packet names, error code and disconnect reason. No raw packet contents or authentication session objects are logged by these diagnostics. A reset is not automatically retried. If it persists, test the same address in an authorized vanilla Java 1.8.9 client, then send the `[Java]` lines only (never send sign-in codes or tokens). The cause of a particular remote TCP reset cannot be identified without its stage or server logs. This revision retains the original GitHub Actions build workflow and the 0.7 resource pack and world saves.