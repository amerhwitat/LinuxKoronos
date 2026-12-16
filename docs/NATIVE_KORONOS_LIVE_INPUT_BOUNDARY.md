# Native Koronos Live console input boundary

The `koronos:/#` prompt belongs to the separate freestanding x86-64 Koronos kernel shipped by ChimeraIIOS. LinuxKoronos is a Linux-hosted process runtime and does not own the native IDT, legacy PIC, PS/2 controller, UART interrupt handlers, ring-3 PID 1, or the ChimeraIIOS ISO boot path.

The upstream native console issue is tracked in [ChimeraIIOS PR #408](https://github.com/amerhwitat/ChimeraIIOS/pull/408). The identified defect is a collision between legacy PIC keyboard IRQ1 (IDT vector `0x21`) and a scheduler software-yield gate assigned to the same vector. The upstream change reserves `0xF1` for scheduler yield and adds PS/2 keyboard input to the native console while preserving COM1 input.

No native-kernel code is copied into this hosted adapter. Linux continues to supply keyboard input, terminal handling, scheduling, and device drivers. A successful LinuxKoronos build cannot validate the ChimeraIIOS ISO, native PID 1, keyboard IRQ delivery, or Aurora compositor startup.

## Acceptance boundary

- LinuxKoronos: validate the hosted process runtime with its Linux build and CTest workflows.
- ChimeraIIOS: validate the native IRQ fix in BIOS and UEFI QEMU boots, including actual keyboard command input.
- OctavianOS: sync the upstream native kernel fix before claiming its vendored ISO has working PS/2 input.
- Graphical session: require separate compositor/session readiness evidence; the text prompt is not graphical-session acceptance.
