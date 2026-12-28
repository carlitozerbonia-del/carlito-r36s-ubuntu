# Carlito R36S Ubuntu 24.04 LTS (ARM64)

Custom **Ubuntu 24.04 LTS (`noble`, `arm64`)** desktop OS built for the **Real R36S** (Rockchip **RK3326**, `gameconsole,r36s-panel` / `sitronix,st7703` 640×480 DSI display, `odroidgo3-joypad`).

## Features
- **Custom Mainline Linux `6.12.114-r36s-ubuntu` Kernel (`arm64`):**
  - Built with Arch-R RK3326 patches (`odroidgo3-joypad`, `gameconsole,r36s-panel`, `generic-dsi`)
  - Hardware-accelerated **Panfrost Mali-G31 GPU** (`CONFIG_DRM_PANFROST=y`) with Xorg `modesetting` + `glamoregl`
  - **Real Linux Tux** boot logo (`CONFIG_LOGO=y`, `CONFIG_LOGO_LINUX_CLUT224=y`) + verbose framebuffer console (`console=tty0 loglevel=7`)
  - Built-in `CONFIG_ZRAM=y` (ZSTD/LZ4), `CONFIG_EXT4_FS=y`, `CONFIG_VFAT_FS=y`, `CONFIG_USB_GADGET=y` (`ecm` + `rndis`)
- **Three Selectable Desktops in LightDM:**
  - **XFCE** (default, compositor off, `Adwaita-dark`)
  - **MATE** (compositor off, `reduced-resources=true`, `Adwaita-dark`)
  - **Stripped-Down GNOME** (animations disabled, `tracker-miner-fs-3`, `evolution-*`, `gsd-*` extras, `orca`, and `update-notifier` disabled/masked for `<500 MB` RAM usage)
- **Memory Management (for 1 GB RAM):**
  - `r36s-zram.service`: **1 GB `/dev/zram0`** compressed swap (`pri=100`)
  - `/swapfile`: **2 GB** swapfile (`pri=10`)
- **Built-in R36S Gamepad Desktop Mouse & D-Pad Driver (`r36s-gamepad.service`):**
  - **Left Analog Stick:** Mouse cursor
  - **Right Analog Stick:** Vertical / horizontal scroll
  - **D-Pad:** Arrow keys
  - **A / R1:** Left click | **B / L1:** Right click
  - **X:** Enter | **Y:** Backspace
  - **Start:** Super / Menu | **Select:** Esc
  - **Select + Start together:** Toggle virtual mouse/keyboard mode on/off (for raw gamepad use in emulators)
- **USB-C OTG Debug Networking (`r36s-usb-gadget.service`):**
  - Patched `rk3326-gameconsole-r36s.dtb` (`dr_mode = "peripheral"`) exposes `CDC ECM` + `RNDIS` at `172.16.42.1/24` for instant SSH over USB-C (`ssh carlito@172.16.42.1`).

## Repository Structure
- `boot/` — `kernel-6.12.114-r36s-ubuntu.config`, `extlinux.conf`, patched `rk3326-gameconsole-r36s.dtb`
- `scripts/` — `r36s-gamepad-mouse.py`, `r36s-usb-gadget.sh`
- `systemd/` — `r36s-gamepad.service`, `r36s-usb-gadget.service`, `r36s-zram.service`, `r36s-led-green.service`, `fast-boot.conf`
- `desktop/` — `lightdm.conf`, `lightdm-gtk-greeter.conf`, `unmanage-usb0.conf`, `fstab`, XFCE XML configs
- `assets/` — `carlito-r36s.png` (640×480 Carlito wallpaper)
