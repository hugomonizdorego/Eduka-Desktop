Edukasaun Desktop Suite 1.2.1

All included components use the same version number:
- Eduka-Desktop 1.2.1
- Eduka-Panel 1.2.1
- Eduka-Menu 1.2.1
- Eduka-Settings 1.2.1
- Eduka-Quick 1.2.1
- Eduka-Notch 1.2.1
(Debian package version 1.2.1)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Wi-Fi and sound work at once. Everything the hardware needs is installed
  with Edukasaun Desktop Suite: the sound system (PipeWire with
  pipewire-pulse and WirePlumber, or PulseAudio) and its tools,
  NetworkManager with wpa_supplicant (Wi-Fi could not connect without it),
  Bluetooth, the X server with its drivers and Mesa, the tools for USB
  drives, and the firmware of Wi-Fi, sound, Bluetooth and graphics cards.
- Sound: the volume and the outputs also work with PipeWire alone (wpctl),
  so the Sound popup no longer shows "—" and "No output device" while the
  sound system runs. Without sound it says why, and "Check my sound" finds
  the cause.
- Wi-Fi: a wrong or changed password can be typed again at once; when no
  network is listed, the reason is shown (no adapter, no driver or
  firmware, switched off, not used by NetworkManager) with a button that
  helps.
- Eduka-Panel: slimmer popups, and − and + beside the volume and the
  brightness (Sound, Battery, Action Center, Eduka-Notch).
- Display scale: 85 % and 95 % too, and any size from 75 to 200 % with the
  slider, − and + or the mouse wheel.
- Two workspaces to start with; more with a right click on the switcher.
- The programs of a school computer and the LXQt tools are installed by
  default and can each be uninstalled again.
- Eduka-Notch starts switched off (also where it was on); every tab of
  Eduka-Settings -> Eduka-Notch has an On/Off switch, and the Action Center
  has its button.
- Eduka-Quick works from the first login and in the live system (Super+Q).
- Desktop icons: Home, Trash and Computer; Network is no longer shown, and
  Computer and Trash open without "Operation not supported".

Recommended settings and configuration (in addition to 1.1.30)
---------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.1_all.deb
   The package needs Debian's main and non-free-firmware sections (both are
   on by default in Debian 13); with the non-free section, unrar and
   7zip-rar come too.
   What the package needs (Depends) is always installed with it, also
   when recommended packages are left out:
     LXQt: lxqt-session, lxqt-globalkeys, lxqt-policykit, lxqt-qtplugin,
     Openbox (or xfwm4), pcmanfm-qt, gvfs, sddm, pkexec
     sound: pipewire-audio (or pulseaudio), pulseaudio-utils, alsa-utils,
     alsa-ucm-conf
     network: network-manager, wpasupplicant, wireless-regdb, rfkill,
     bluez
     screen: xserver-xorg, xserver-xorg-input-libinput,
     xserver-xorg-video-all, libgl1-mesa-dri, brightnessctl
     drives: udisks2, ntfs-3g, exfatprogs, dosfstools
     firmware: firmware-linux, firmware-linux-free, firmware-misc-nonfree,
     firmware-realtek, firmware-iwlwifi, firmware-atheros,
     firmware-brcm80211, firmware-sof-signed, firmware-intel-sound,
     firmware-amd-graphics, firmware-intel-graphics, bluez-firmware
   These are parts of the system: Eduka-Desktop -> Uninstall... refuses
   them.
   What helps (Recommends) is installed by apt by default and can be
   removed again without harm to the desktop:
     the LXQt tools: lxqt-config (LXQt Preferences), lxqt-powermanagement,
     lxqt-runner, lxqt-sudo, lxqt-archiver, qterminal, featherpad, qps,
     screengrab, xscreensaver (screen lock), obconf-qt, pavucontrol-qt,
     gvfs-backends (phones and network shares)
     programs: firefox-esr, thunderbird, libreoffice-writer,
     libreoffice-calc, libreoffice-impress, gimp, gimp-data-extras,
     transmission-gtk, audacious, seahorse, gucharmap, gparted, udiskie,
     blueman, pavucontrol, onboard
     codecs and fonts: libavcodec-extra, gstreamer1.0-plugins-good, -bad,
     -ugly, gstreamer1.0-libav, fonts-recommended, fonts-liberation,
     fonts-noto, fonts-dejavu
     archives and file systems: zip, unzip, unrar, p7zip-full, 7zip-rar,
     btrfs-progs, exfat-fuse, e2fsprogs, hfsprogs, gdisk, parted
     hardware: amd64-microcode, intel-microcode, firmware-mediatek, iw,
     wireless-tools, xbacklight, more X drivers (fbdev, vesa, intel,
     amdgpu, nouveau, evdev), xinit, xwayland, Mesa (mesa-utils,
     mesa-vulkan-drivers and its libraries)
   A newer kernel (for example from bookworm- or trixie-backports) is not
   part of the package: the ISO decides which kernel it carries.
2. Sound: nothing has to be set. When there is no sound, click the speaker
   on Eduka-Panel: the popup says why, and "Check my sound" (Eduka-Settings
   -> Sound -> Quality & Fixes) repairs what it can.
3. Wi-Fi: click the network and type its password in the popup. When no
   network is listed, the popup and Eduka-Settings -> Wi-Fi & Network say
   why; "Drivers..." opens Eduka-Settings -> Maintenance, which names the
   driver or firmware of an adapter that still has none.
4. Display scale: Eduka-Settings -> Display -> Scale (75, 85, 95, 100,
   125, 150, 175 or 200 %, or Custom size in steps of 5 %); it is used
   after logging out and in again.
5. Workspaces: two on new accounts, in the live system and, once, on
   accounts that kept the four of the window manager; a right click on the
   switcher of Eduka-Panel adds more (up to 8).
6. Eduka-Notch: off on new accounts, in the live system and, once, on
   accounts that had it on. Eduka-Settings -> Eduka-Notch (On/Off switch at
   the top of each tab) or the Eduka-Notch button of the Action Center
   switches it on.
7. Eduka-Quick: on from the first login (Super+Q); Eduka-Settings ->
   Eduka-Quick changes the key or switches it off.
8. Desktop icons: Home, Trash and Computer are set once per account (new
   accounts, the live account and accounts made with older versions);
   Eduka-Settings -> Wallpaper & Desktop -> Desktop Icons can hide them.
   Network is not offered.
9. The programs of LXQt that Eduka-Desktop does not use are not installed
   with it: lxqt-panel and lxqt-notificationd (Eduka-Panel replaces them),
   lxqt-admin (Eduka-Settings -> Users and Date & Time replace it),
   lxqt-about and LXImage-Qt.
