# Arabic and English fonts

LinuxKoronos packages a curated set of **39** Google Fonts families pinned to
`4662aa00aa3cbe69de11428b65ead922c2ab9683`: 24 Arabic-script families and
15 Latin/multilingual families. Every family is distributed with its upstream
SIL Open Font License 1.1 text, a TSV inventory and SHA-256 checksums.

Build with `tools/build-arabic-font-pack.sh`; the package builder stages the
font binaries under `share/fonts/chimera-ar-en`. The set is broad but is not
claimed to include every open font published worldwide.

The LinuxKoronos project is a hosted Linux process adapter. It does not provide
a native desktop, compositor, taskbar or OS-wide input method. Install the
bundled fonts in a desktop host's user font directory and use the host's input
method framework to configure Arabic/English layouts.
