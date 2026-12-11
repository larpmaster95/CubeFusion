# CubeFusion 0.2.0 — experimental ClassiCube / Minecraft Java 1.8 bridge

CubeFusion keeps the real ClassiCube executable as the renderer and input frontend. A loopback bridge accepts Classic protocol 7 and translates Minecraft Java protocol 47 into Classic map and entity packets. Java code is not decompiled or translated: the packet and block data is translated. A native C N-API module converts block sections; Node.js handles session orchestration and uses the open-source minecraft-protocol package for protocol serialization, compression, encryption and Microsoft account authentication. The JS decoder is a fallback if the C module cannot be compiled.

## Build on GitHub (no local compilation)

1. Create an empty GitHub repository and upload **all files and folders** from this source ZIP to its root, including `.github/workflows/ci.yml`. Commit them. GitHub web uploads may omit hidden folders; add the workflow separately with its exact path if necessary.
2. Go to Actions → Build CubeFusion (Windows and Linux) → Run workflow. Pushes also trigger the build.
3. Open the finished run. Download `CubeFusion-Windows-x64` or `CubeFusion-Linux-x64` from Artifacts. Extract the outer artifact ZIP, then extract the contained ZIP or tar.gz. Keep all files together.
4. Follow RUNNING.md. The package includes a frozen graphical launcher, compiled ClassiCube 1.4.0, a private Node 22 runtime, production npm dependencies, and the compiled C decoder. It does not require local build tools. Windows and Linux target x86-64 only; Linux requires normal system graphics libraries. CI checks the native addon, dependency loading and simulated protocol tests using the packaged runtime. Real login and rendering are not tested by CI.

## Development installation (Windows / Linux / macOS)

1. Install Node.js 22 or newer, and obtain the normal ClassiCube desktop client from https://www.classicube.net/ or https://github.com/ClassiCube/ClassiCube . For the optional mode selector, install Python 3 with Tkinter.
2. Unzip this project. Run `setup-windows.cmd` on Windows, or `sh setup-linux.sh` on Linux/macOS. Alternatively run `npm install`, `npm run build:native`, `npm test` in this directory. Native build requires Python and C compiler (Visual Studio C++ Build Tools on Windows, GCC/Clang and make on Linux, Xcode tools on macOS). The JS fallback can run without them.
3. Optional graphical launcher: `python launch.py` (Windows) or `python3 launch.py` (Linux/macOS). Browse for the original ClassiCube executable. Choose ClassiCube for its usual launcher, or Minecraft 1.8 for the bridge lobby. Keep the mode selector open while playing Minecraft. On Linux, Tkinter may be a separate OS package.
4. Manual fallback: `npm start` (or the supplied start script). In ClassiCube choose Direct Connect, username `Player`, IP:Port `127.0.0.1:25566`, Mppass empty. The local username is only for the frontend; the actual Minecraft account is authenticated separately.
5. In the in-game chat type `/mc join your-server.example:25565`. Replace the example hostname with a real server you have permission to join and that accepts 1.8.9. On first use the private bridge terminal/launcher log shows the Microsoft device login instructions. Follow the official Microsoft page and sign in to an account that owns Minecraft Java Edition and is allowed to play multiplayer. Do not give the bridge your password or paste device codes into Minecraft chat. Never share the code or cache. Sign-in may fail depending on Microsoft policies, account restrictions or library support; there is no alternative unauthorized login mode.
6. On join, the world is transferred to the ClassiCube renderer. `/mc leave` returns to the bridge lobby; close the client to return to the normal launcher.

The bridge is a local process, not a public proxy. It listens only on 127.0.0.1 and accepts one frontend. Do not expose its port or run on a shared computer. Auth cache is local under `~/.cubefusion/auth` (Windows: `%USERPROFILE%\.cubefusion\auth`). To sign out, stop the bridge and remove this cache directory; this only clears local cached authentication, not account-wide sessions. Do not commit it to GitHub. No credentials included in this project.

## In-game commands

- `/mc join HOST[:PORT]`: connect using Microsoft authentication and protocol 47.
- `/mc leave`: disconnect and return to Minecraft lobby.
- `/mc status`: show connection, decoder type and Java coordinates.
- `/mc slot 1` through `/mc slot 9`: choose the Java hotbar slot (not a full inventory UI).
- `/mc respawn`: request respawn after death.
- `/mc refresh`: reload the local world window.
- `/mc help`: command list.

## Implemented vs. experimental

Implemented in source: Classic handshake and lobby, gzip map generation, Java connection configuration, device-login callback, section and bulk chunk conversion, block updates, finite 96 × 256 × 96 window with recentering, movement forwarding, basic player entity positions, chat, health/food text, hotbar selection, constrained creative edits, disconnect and return to lobby, account cache integration. Graphics are genuine ClassiCube graphics and not rendered by Java Minecraft. Native C is limited to section conversion; the rest is not a native rewrite.

Known limitations: no full Minecraft renderer, exact texture pack, biome colors, lighting, partial block shapes, mobs, item entities, Minecraft inventory/chests/crafting, combat, survival mining or full physics. Some 1.8 blocks are visually and physically approximated by classic blocks, which may cause collision discrepancies. Chunk windows reload and may briefly flicker; this is not true infinite-world rendering. Movement is forwarded using Classic physics, which can disagree with Java physics. Server restrictions and anti-cheat still apply; no bypass is included. Use a private development server first. The ordinary Classic protocol does not expose detailed block click faces; creative placement infers the adjacent face and requires a matching actual Java hotbar item. Server is authoritative. Native C decoder optional. Normal ClassiCube mode is unchanged. Optional launcher is a separate frontend, not an upstream launcher source patch; the in-game Minecraft lobby is the actual ClassiCube client.

## Validation performed

Linux, Node 22: compiled the C addon using GCC and local N-API headers, tested all 65,536 input states against the mapping table, tested chunk parsing/negative coordinates/bulk data, gzip maps, packet boundaries, address/chat parsing, mock Java join/movement/chat/block update/leave, and a real local TCP Classic handshake. No real Microsoft authentication, upstream npm installation, Windows/macOS native build, actual ClassiCube rendering or real Minecraft server connection was possible in the isolated build environment. The new CI workflow targets Windows and Linux x64 and has not yet run on GitHub. This is a source prototype, not a tested replacement Minecraft client.

## Sources and dependencies

- ClassiCube: https://github.com/ClassiCube/ClassiCube (separate executable, upstream license applies)
- minecraft-protocol: https://github.com/PrismarineJS/node-minecraft-protocol (dependency; upstream license applies)
- Protocol 47 packet reference: https://prismarinejs.github.io/minecraft-data/protocol/pc/1.8/
- Classic protocol reference: https://c4k3.github.io/wiki.vg/Classic_Protocol.html
- Minecraft account and encryption context: https://minecraft.wiki/w/Java_Edition_protocol/Encryption

No Minecraft Java binaries or game assets are included in the source ZIP. GitHub Actions compiles the upstream ClassiCube renderer and includes its license in the binary packages. CubeFusion project source is MIT licensed. Not affiliated with Mojang, Microsoft, or ClassiCube.
