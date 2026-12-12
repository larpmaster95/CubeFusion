# 0.13 ARCHIVE quick start

Import your own Minecraft JAR again in Appearance. The new cache preserves the complete local asset archive and adds new container and weather textures. Open **Minecraft Main Menu** on Play to use the imported title-screen panorama and server selector. Existing worlds, accounts and packs are retained. Rebuild via the GitHub Actions workflow. The eight new native layouts support basic server inventory operations, not all specialized gameplay.

---

# Running CubeFusion 0.12.0 — NEXUS

1. Replace the GitHub repository with the entire source ZIP and run **Actions → Build CubeFusion (Windows and Linux)**.
2. Extract the OS artifact and run CubeFusion.exe or ./CubeFusion. Both the native renderer and bridge must come from 0.12.
3. In **Appearance**, import your own Minecraft 1.8 `client.jar` again; accept the local texture pack prompt inside the game. The new cache filename is `appearance-0.12.zip` so old baked model IDs are never accidentally reused. The JAR and locally converted textures are not part of this repository.
4. Create a flat creative singleplayer world to test the new redstone blocks, models and mobs. The original Classic mode, multiplayer profile selection and previous world saves are retained. Back up the saves first. Mobs are generated locally and do not persist across restarts in this release.
5. Test multiplayer with an authorized server that permits custom clients. The changed movement physics are experimental and may differ from server expectations. If movement rubber-bands, use your previous stable build and report coordinates, surface type and the private diagnostic log (without tokens or sign-in codes).

The actual Windows and Linux GPU builds, on-screen models and live-server behavior still need testing. See README.md for the limits of this implementation.

---

# Running CubeFusion 0.11.0 — Foundations Update

Replace your repository with this entire source ZIP and run **Actions → Build CubeFusion (Windows and Linux)**. Download the artifact for your OS. Rebuild both components together. Back up `~/.cubefusion/worlds/` first and keep the previous working version. In Appearance, import your local Minecraft JAR again (do not upload it to the public repo) for the new furnace UI.

In local Survival, right-click a placed chest or furnace, and use E for your inventory. To smelt, put an eligible item in the upper slot and fuel in the lower slot, then collect the result. Close and reopen to check contents. Hold right mouse while holding a food item to eat when hungry. Release to cancel. The air meter is visible underwater. The new native progress bar appears while mining. Singleplayer is still experimental and does not reproduce vanilla exactly.

---

## Earlier controls and troubleshooting

# Running CubeFusion 0.10.0 — Mechanics Update

Replace the complete 0.9.1 repository with this source, including `.github/workflows/ci.yml`. Rebuild both the bridge and native engine; the old executable cannot use 4,096 slots. Reimport your local JAR into the new appearance-0.9.zip cache. Keep the previous working version.

1. Extract the entire GitHub build package. On Windows open `CubeFusion.exe`; on Linux run `./CubeFusion` or `./Start-CubeFusion.sh`. The runtime and patched client are bundled. No Java or compiler needed.
2. To use actual Minecraft textures, copy your local `client.jar` next to the launcher before opening it, or select it under **Appearance → Import Java 1.8 resource pack**. The imported pack persists locally. Do not upload the JAR or imported assets into the public repository.
3. Open Account, select Microsoft / Java Edition and sign in or refresh. Then enter a server address and launch Minecraft Java 1.8.9. For an explicitly offline-mode server, select Offline username and enter a 1–16 character name. No automatic fallback. Accept the local texture pack prompt if shown. Classic mode is unchanged.
4. E opens native inventory, 1–9 or scroll chooses hotbar slots, Ctrl sprints, Shift sneaks. Right-click a crafting table for crafting; Tab in creative inventory opens the catalogue. Esc shows the game menu; Disconnect returns to the bridge lobby.
5. Terrain columns now update continuously after initial login. A new map should only appear on initial world entry, dimension change or disconnect. The sliding 192×192 render cache can still briefly rebuild meshes when rebased. `/mc refresh` requests incremental refresh.

On Arch Linux, install missing runtime dependencies if needed: openal, libglvnd, libxi, libx11. Debian/Ubuntu equivalents: libopenal1, libgl1, libxi6, libx11-6. Keep the previous working version. Desktop builds and live-server gameplay are not verified in the development environment; see README.md for test scope and limitations.

## Singleplayer

Choose **Singleplayer → Create or open world** in the launcher. Enter a world name. New worlds offer creative/survival, seed and hills/flat; existing names reopen saves. No account needed. Use `/save` to save immediately; disconnect normally. Alternatively `/mc singleplayer MyWorld creative 42 flat` from the Minecraft lobby. Existing worlds keep their original settings. Saves: `~/.cubefusion/worlds/`.

Reimport your local JAR for the new font atlas, animated textures, banner masks and entity textures. Capes and map-frame graphics appear automatically on compatible servers; these visual paths are experimental and have not been live-tested.

## 0.7.1 connection hotfix

Duplicate join attempts are ignored while connecting. The private connection log records authentication, TCP connection, protocol state, world login, world readiness, last incoming/outgoing packet names, error code and disconnect reason. No raw packet contents or authentication session objects are logged by these diagnostics. A reset is not automatically retried. If it persists, test the same address in an authorized vanilla Java 1.8.9 client, then send the `[Java]` lines only (never send sign-in codes or tokens). The cause of a particular remote TCP reset cannot be identified without its stage or server logs. This revision retains the original GitHub Actions build workflow and the world saves and authentication cache.

## PvP Update smoke test

Use an authorized Minecraft 1.8.9 server that permits custom clients. First confirm the waiting-area floor supports you and that the sidebar, armor indicators and shop names appear. Check heads with embedded texture properties, and then test ordinary gameplay with a friend in an allowed match. If the barrier issue persists, report the server address, the world/position, and the private `[Java]` connection log (without tokens or sign-in codes). The barrier fix covers palette negotiation and mapping; other collision or chunk issues can still exist.

Optional local HUD add-on: copy `examples/mods/minimal-hud.json` to `~/.cubefusion/mods/` and restart. It toggles scoreboard and titles; it does not load Forge JARs.

The launcher Chat tab can display and send Unicode even where the in-game CP437 chat cannot. Only the launcher account tab handles interactive Microsoft sign-in. If the cache expires and the bridge asks for authentication, close the game and refresh the account in the launcher.
