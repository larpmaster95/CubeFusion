# Running CubeFusion 0.2.0

Download the appropriate archive from the GitHub Actions run (inside GitHub's artifact ZIP). Extract the entire inner archive to a writable folder. Do not move individual executables out of the folder.

- Windows x64 (Windows 10/11): open CubeFusion.exe.
- Linux x86_64 (glibc 2.35+): extract with `tar -xzf CubeFusion-Linux-x64.tar.gz`, enter the folder, run `./CubeFusion`. X11/XWayland and desktop OpenGL/OpenAL libraries are required. On Ubuntu: `sudo apt install libopenal1 libgl1 libxi6 libx11-6`; on Arch: `sudo pacman -S --needed openal libglvnd libxi libx11`.

No Node.js, Python, Java or compiler installation needed. On first start, click ClassiCube and let its normal asset download finish, then close the game. Select Minecraft 1.8 in CubeFusion, enter the lobby, open chat and type `/mc join HOST:PORT`. Complete the official Microsoft account sign-in as shown in the private launcher log. Keep the launcher open during play. Use a server you have permission to join. If direct launch fails, use ClassiCube Direct Connect at 127.0.0.1:25566, name Player, empty mppass while the bridge is running.

This is a prototype, not a full Java client. See README.md for limitations. No Microsoft authentication or live multiplayer verification occurs in CI. Do not upload auth caches or private login codes.
