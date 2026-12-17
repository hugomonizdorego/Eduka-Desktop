# The SDE applications of Edukasaun OS

Edukasaun Desktop Suite 1.2.20 comes with five applications of SDE, the
Selviana Desktop Environment (github.com/hugomonizdorego/SDE-Desktop):

| Package | Program | What it is |
|---|---|---|
| merkadu | Merkadu | the software center: Debian (PackageKit and AppStream), Flathub and Snap |
| sde-gallery | Gallery | the photo library: by date, albums, places, cameras, duplicates |
| sde-photo | Photo (`sde-view`) | the photo viewer and editor |
| xanara | Xanara | the PDF viewer and editor |
| taca | Taca | the archive manager |

SDE is built and tested on Debian testing. Its packages, built there, ask
for the versions of testing of the libraries they use (in December 2026
libapt-pkg 3.3, libqpdf 12.4, poppler 26, AppStream 1.2 …) and do not
install on Debian 13. Built on Debian 13, they install and run there. What had to change is in
`patches/`, against the commit of `SOURCE`:

1. **Build on Debian 13**: `libaudit-dev` in Build-Depends (pam.pc of
   Debian 13 requires audit, so CMake's PAM check failed without it); the
   five applications suggest `sde-core` instead of recommending it (on
   another desktop they run on their own, and apt does not bring the SDE
   session); version `0.2.0~alpha4+eduka1`.
2. **Every desktop**: the launchers had `OnlyShowIn=SDE`, so no other
   desktop (LXQt, Eduka-Desktop) listed the programs.
3. **Xanara keeps a password**: qpdf 12.2 of Debian 13 wrote an encrypted
   PDF without its encryption when its streams were kept byte for byte, so
   a protected PDF that was edited came out unprotected (SDE's own test
   `sde-xanara` failed on Debian 13). Fixed, with a check that refuses to
   write a protected document without its protection.
4. **Merkadu updates the system**: in SDE the system's updates belong to
   SDE's Software Updater (`sde-update`), which Edukasaun OS does not have,
   so Merkadu's Updates page sent people to a program that was not there.
   Without `sde-update` the page now offers **Update the System…**: every
   update of the system is marked and the review of All Software shows what
   changes before anything is installed (with an administrator password,
   through PackageKit, as every change of Merkadu).

The programs themselves needed no other change: everything compiles with
GCC 14 and the libraries of Debian 13, and SDE's tests of the five
programs pass there (the unit tests of Gallery, Photo, Xanara, Taca and
Merkadu and the window tests of Xanara and Merkadu).

## Building

`tools/build-sde-apps.sh` fetches the source at the pinned commit, applies
the patches, installs the build dependencies with apt and builds SDE's own
Debian packaging without the session components (SDE WM and compositor;
Edukasaun OS uses Openbox and picom of Debian). The five packages are
copied to `dist/`. It runs as root on Debian 13, or with `--chroot` and the
folder of a Debian 13 chroot (made with debootstrap, with `deb-src` lines
in its apt sources). It needs git and the network (github.com and the
Debian archive).

The packages are built for the processor of the build machine (amd64 on a
PC); for another one, build them on Debian 13 for that processor.

## Updating SDE

Put the new commit in `SOURCE`, build, and if a patch no longer applies,
make it again from a checkout of that commit (`git format-patch`).
