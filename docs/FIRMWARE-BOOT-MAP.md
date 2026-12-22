# BIOS / UEFI firmware and graphics handoff map

This document is the hosted LinuxKoronos edition of the shared Koronos firmware
reference. It is an interface map, not executable firmware code.

## Firmware interfaces

| Area | Legacy BIOS | UEFI | Handoff rule |
|---|---|---|---|
| Video | INT 10h; VBE controller/mode queries and set-mode functions 4F00h/4F01h/4F02h/4F03h | EFI_GRAPHICS_OUTPUT_PROTOCOL (GOP) | Firmware video services are boot-time interfaces; preserve the selected framebuffer description for the OS loader/kernel. |
| Equipment / memory | INT 11h equipment list; INT 12h conventional memory; INT 15h E820 memory map | EFI memory services / GetMemoryMap | Consume a validated memory map; do not infer RAM from legacy calls after handoff. |
| Storage | INT 13h disk services | EFI_BLOCK_IO_PROTOCOL, EFI_SIMPLE_FILE_SYSTEM_PROTOCOL | Bootloader owns firmware access; kernel uses its own drivers after handoff. |
| Input | INT 16h keyboard | EFI_SIMPLE_TEXT_INPUT_PROTOCOL | Firmware input is not a native kernel keyboard driver. |
| Serial / platform | INT 14h serial; INT 1Ah RTC/PCI BIOS services | EFI_SERIAL_IO_PROTOCOL and UEFI configuration/system tables | Treat as boot-time/platform interfaces, not Linux-host process APIs. |
| Boot | INT 19h bootstrap | EFI_LOADED_IMAGE_PROTOCOL, Boot Services, ExitBootServices | Firmware services cease to be available after the appropriate handoff. |

BIOS INT 10h/13h/15h/etc. are real-mode interfaces. They must not be invoked
as BIOS interrupts from x86-64 long mode. UEFI is protocol/table based and does
not provide a one-to-one interrupt-vector equivalent.

## Resolution preference for native Koronos boot paths

When a native bootloader can query and select a supported mode, try the
following modes in order and fall back to the next firmware-advertised mode:

1. 1920x1080
2. 1600x900
3. 1440x900
4. 1280x1024
5. 1024x768
6. 800x600
7. Firmware / bootloader automatic mode

BIOS implementations use VBE mode information and the linear-framebuffer
capability where available. UEFI implementations use GOP mode information.
The selected mode must be validated and its framebuffer base, size, pitch,
pixel format and channel masks handed to the native kernel. Keep the selected
payload/framebuffer through the bootloader handoff where supported.

## Native kernel interrupt namespace (not firmware vectors)

The native x86-64 Koronos kernel uses its own IDT namespace after handoff:
CPU exceptions 0x00-0x1F; remapped legacy PIC IRQs 0x30-0x3F; syscall gate
0x80; scheduler yield 0xF0. Hardware IRQ n maps to 0x30+n (timer IRQ0=0x30,
keyboard IRQ1=0x31, COM1 IRQ4=0x34). This mapping is independent of BIOS INT
vectors. INT 0x80 is a kernel syscall gate, not a BIOS service.

## LinuxKoronos hosted-runtime boundary

LinuxKoronos boots the Debian Linux kernel. Linux owns the IDT, scheduling,
memory management, filesystems, device drivers and display stack. The
`koronos-host` process does not call BIOS interrupts, UEFI Boot Services,
GOP, or install an IDT. Firmware selection and graphics mode handoff belong to
the PC firmware, bootloader and Linux kernel.

The hosted-runtime live ISO currently uses Debian live-build/ISOLINUX assets.
Its display mode is therefore selected by the firmware, bootloader and Linux
kernel graphics driver. This repository does not claim that a native Koronos
VBE/GOP mode ladder has been installed into that Linux boot chain. The native
resolution preference above is a shared contract for the freestanding
ChimeraIIOS/OctavianOS boot paths; LinuxKoronos records the equivalent firmware
interfaces and the hosted boundary without pretending to own that boot chain.

## Verification boundary

The LinuxKoronos regression check verifies this interface map and its hosted
boundary. Its Linux builder and hosted ISO workflows separately verify the
Linux process runtime and Debian image payload. Those checks are not native
Koronos BIOS/UEFI boot acceptance.
