cmake_minimum_required(VERSION 3.20)
project(LinuxKoronos VERSION 0.1.0 LANGUAGES CXX)
include(CTest)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
add_executable(koronos-host src/main.cpp)
add_executable(koronos-fs tools/chm_namespace_cli.cpp)
target_include_directories(koronos-fs PRIVATE ${CMAKE_SOURCE_DIR}/tools)
target_compile_features(koronos-fs PRIVATE cxx_std_17)
target_compile_options(koronos-fs PRIVATE -Wall -Wextra -Wpedantic -Werror)
add_executable(chm-namespace-tests tests/chm_namespace_tests.cpp)
target_include_directories(chm-namespace-tests PRIVATE ${CMAKE_SOURCE_DIR}/tools)
target_compile_features(chm-namespace-tests PRIVATE cxx_std_17)
target_compile_options(chm-namespace-tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
target_compile_options(koronos-host PRIVATE -Wall -Wextra -Wpedantic -Werror)
install(TARGETS koronos-host koronos-fs RUNTIME DESTINATION bin)
install(FILES desktop/koronos_gui.py DESTINATION share/koronos)
install(FILES packaging/linuxkoronos.desktop DESTINATION share/applications)
if(BUILD_TESTING)
  add_test(NAME chm_namespace_read_only COMMAND chm-namespace-tests)
  add_test(NAME host-info COMMAND koronos-host info)
  add_test(NAME host-profile COMMAND koronos-host profile)
  add_test(NAME desktop-profile-plan COMMAND koronos-host desktop --profile aurora --plan)
  add_test(NAME desktop-invalid-profile COMMAND koronos-host desktop --profile invalid --plan)
  set_tests_properties(desktop-invalid-profile PROPERTIES WILL_FAIL TRUE)
  add_test(NAME process-adapter-smoke
           COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/process_adapter_smoke.sh
                   $<TARGET_FILE:koronos-host>)
endif()

# Optional VoiceConnect P2P client profile and desktop launcher. The app binary
# is installed separately; this package never embeds credentials or a relay.
install(FILES packaging/voiceconnect/voiceconnect.json
        DESTINATION share/voiceconnect)
install(FILES packaging/voiceconnect/voiceconnect-p2p.desktop
        DESTINATION share/applications)
