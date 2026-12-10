# Mail clients and Windows 2000 shell icon compatibility

The shared catalog lists Thunderbird, Evolution, Geary, Claws Mail and KMail with Debian/Fedora/Arch package names, SPDX identifiers, upstream URLs and protocol notes. Thunderbird is recommended. Installation is explicit: `koronos-mail install <id>` or `koronos-mail install all`; it prompts before package changes. Add `--dry-run` to preview or `--yes` to explicitly skip the prompt. The launcher does not imply preinstallation.

The W2K PDF mentions Outlook Express only as an Exchange-like mail-message drag source/target in a shell integration test. It does not provide Outlook Express source code or its icon resources. The `outlook-express` profile is a Thunderbird launcher alias for POP3/IMAP/SMTP/NNTP workflows, not Microsoft Outlook, MAPI, Exchange, or a faithful UI clone. Drag-and-drop compatibility remains subject to testing.

The PDF's icon placeholders (for example `shortcut.bmp`) are text references; no embedded icon/bitmap files were extractable. The map points to existing freedesktop icon-theme names and Papirus/Adwaita/hicolor/Tango fallbacks. No Microsoft artwork is redistributed.

All packages listed are Linux distribution references. Native Koronos requires a native GUI/runtime and package-provider port before these apps can be called native.
