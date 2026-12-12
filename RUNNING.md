# Running CubeFusion 0.7 Frontier

1. Extract the entire GitHub build package. On Windows open `CubeFusion.exe`; on Linux run `./CubeFusion` or `./Start-CubeFusion.sh`. The runtime and patched client are bundled. No Java or compiler needed.
2. To use actual Minecraft textures, copy your local `client.jar` next to the launcher before opening it, or select it under **Appearance → Import Java 1.8 resource pack**. The imported pack persists locally. Do not upload the JAR or imported assets into the public repository.
3. Select Minecraft Java 1.8.9, enter a server and complete official Microsoft authentication. Accept the local texture pack prompt if shown. Classic mode is unchanged.
4. E opens native inventory, 1–9 or scroll chooses hotbar slots, Ctrl sprints, Shift sneaks. Right-click a crafting table for crafting; Tab in creative inventory opens the catalogue. Esc shows the game menu; Disconnect returns to the bridge lobby.
5. Terrain columns now update continuously after initial login. A new map should only appear on initial world entry, dimension change or disconnect. The sliding 192×192 render cache can still briefly rebuild meshes when rebased. `/mc refresh` requests incremental refresh.

On Arch Linux, install missing runtime dependencies if needed: openal, libglvnd, libxi, libx11. Debian/Ubuntu equivalents: libopenal1, libgl1, libxi6, libx11-6. Keep the previous working version. Desktop builds and live-server gameplay are not verified in the development environment; see README.md for test scope and limitations.

## Singleplayer

Choose **Singleplayer → Create or open world** in the launcher. Enter a world name. New worlds offer creative/survival, seed and hills/flat; existing names reopen saves. No account needed. Use `/save` to save immediately; disconnect normally. Alternatively `/mc singleplayer MyWorld creative 42 flat` from the Minecraft lobby. Existing worlds keep their original settings. Saves: `~/.cubefusion/worlds/`.

Import your local JAR again for patterned banner masks and entity textures. Capes and map-frame graphics appear automatically on compatible servers; these visual paths are experimental and have not been live-tested.
