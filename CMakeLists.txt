cmake_minimum_required(VERSION 3.20)
project(LinuxKoronos VERSION 0.2.0 LANGUAGES C CXX)
include(CTest)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(koronos-host src/main.cpp)
target_compile_options(koronos-host PRIVATE -Wall -Wextra -Wpedantic -Werror)
install(TARGETS koronos-host RUNTIME DESTINATION bin)
install(PROGRAMS tools/isa/koronos-isa.py DESTINATION bin RENAME koronos-isa)
install(FILES
  tools/isa/riscv_codec.py
  tools/isa/rv32_machine.py
  tools/isa/rv32-machine-tested-subset.json
  DESTINATION share/koronos/isa)
install(DIRECTORY isa/ DESTINATION share/koronos/isa)

# Shared Koronos command implementation. This target is a Linux-hosted POSIX
# userspace build; it is not a freestanding Koronos ELF or proof of Linux ABI
# compatibility inside the Koronos kernel.
set(KORONOS_COMMAND_SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/vendor/koronos/userspace/chimera-cmd.c")
set(KORONOS_COMMAND_MANIFEST "${CMAKE_CURRENT_SOURCE_DIR}/vendor/koronos/userspace/native-multicall-commands.txt")
add_executable(koronos-command-runtime "${KORONOS_COMMAND_SOURCE}")
set_target_properties(koronos-command-runtime PROPERTIES
  OUTPUT_NAME chimera-cmd
  RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/native-bin")
target_compile_options(koronos-command-runtime PRIVATE -Wall -Wextra -Werror)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_custom_command(TARGET koronos-command-runtime POST_BUILD
  COMMAND ${Python3_EXECUTABLE}
    "${CMAKE_CURRENT_SOURCE_DIR}/tools/stage_native_commands.py"
    --binary "$<TARGET_FILE:koronos-command-runtime>"
    --manifest "${KORONOS_COMMAND_MANIFEST}"
    --destdir "${CMAKE_CURRENT_BINARY_DIR}/native-bin"
  VERBATIM)
add_custom_command(TARGET koronos-command-runtime POST_BUILD
  COMMAND ${Python3_EXECUTABLE}
    "${CMAKE_CURRENT_SOURCE_DIR}/tools/i18n/build_arabic_commands.py"
    --destdir "${CMAKE_CURRENT_BINARY_DIR}/arabic-stage"
  COMMAND ${CMAKE_COMMAND} -E copy_directory
    "${CMAKE_CURRENT_BINARY_DIR}/arabic-stage/usr/bin"
    "${CMAKE_CURRENT_BINARY_DIR}/native-bin"
  VERBATIM)
install(DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/native-bin/" DESTINATION bin USE_SOURCE_PERMISSIONS)

# The GTK shell is an optional Linux-host desktop client. It is not the
# Koronos-native Wayland compositor; the latter still needs native DRM/KMS,
# input, process, and graphics service backends.
find_package(PkgConfig QUIET)
if(PkgConfig_FOUND)
  pkg_check_modules(GTK4 QUIET IMPORTED_TARGET gtk4)
endif()
if(GTK4_FOUND)
  add_executable(koronos-desktop-shell desktop/native/chimera-desktop-shell.cpp)
  target_link_libraries(koronos-desktop-shell PRIVATE PkgConfig::GTK4)
  target_compile_options(koronos-desktop-shell PRIVATE -Wall -Wextra -Wpedantic)
  install(TARGETS koronos-desktop-shell RUNTIME DESTINATION bin)
endif()

if(BUILD_TESTING)
  add_test(NAME host-info COMMAND koronos-host info)
  add_test(NAME host-profile COMMAND koronos-host profile)
  add_test(NAME native-command-echo COMMAND "${CMAKE_CURRENT_BINARY_DIR}/native-bin/echo" "Koronos-userspace-ok")
  set_tests_properties(native-command-echo PROPERTIES PASS_REGULAR_EXPRESSION "Koronos-userspace-ok")
  add_test(NAME native-command-true COMMAND "${CMAKE_CURRENT_BINARY_DIR}/native-bin/true")
  add_test(NAME native-command-false COMMAND "${CMAKE_CURRENT_BINARY_DIR}/native-bin/false")
  add_test(NAME arabic-command-aliases COMMAND ${Python3_EXECUTABLE} "${CMAKE_CURRENT_SOURCE_DIR}/tools/i18n/build_arabic_commands.py" --destdir "${CMAKE_CURRENT_BINARY_DIR}/arabic-test")
  add_test(NAME isa-catalog-summary COMMAND ${Python3_EXECUTABLE} "${CMAKE_CURRENT_SOURCE_DIR}/tools/isa/koronos-isa.py" catalog)
  set_tests_properties(isa-catalog-summary PROPERTIES PASS_REGULAR_EXPRESSION "1613")
  add_test(NAME isa-rv32i-encode COMMAND ${Python3_EXECUTABLE} "${CMAKE_CURRENT_SOURCE_DIR}/tools/isa/koronos-isa.py" encode "ADD x1, x2, x3")
  set_tests_properties(isa-rv32i-encode PROPERTIES PASS_REGULAR_EXPRESSION "0x003100B3")
  add_test(NAME isa-python-tests COMMAND ${Python3_EXECUTABLE} -m unittest discover -s tests/isa -p test_*.py)
  set_tests_properties(native-command-false PROPERTIES WILL_FAIL TRUE)
  find_program(XVFB_RUN xvfb-run)
  if(GTK4_FOUND AND XVFB_RUN)
    add_test(NAME desktop-aurora-shell-client COMMAND "${XVFB_RUN}" -a $<TARGET_FILE:koronos-desktop-shell> --desktop=aurora --self-test)
    add_test(NAME desktop-marine-shell-client COMMAND "${XVFB_RUN}" -a $<TARGET_FILE:koronos-desktop-shell> --desktop=marine --self-test)
    add_test(NAME desktop-freexp-shell-client COMMAND "${XVFB_RUN}" -a $<TARGET_FILE:koronos-desktop-shell> --desktop=freexp --self-test)
    add_test(NAME desktop-freewin11-shell-client COMMAND "${XVFB_RUN}" -a $<TARGET_FILE:koronos-desktop-shell> --desktop=freewin11 --self-test)
  endif()
endif()
