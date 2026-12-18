#include <cerrno>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
#include <utility>
#include <sys/utsname.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>
namespace {
int run_program(std::vector<char*> child_argv);

int info() {
  utsname u{};
  if (uname(&u) != 0) { std::cerr << "uname: " << std::strerror(errno) << '\n'; return 1; }
  std::cout << "LinuxKoronos hosted runtime 0.1.0\n"
            << "kernel=" << u.sysname << " " << u.release << "\n"
            << "machine=" << u.machine << "\n"
            << "execution=unprivileged-linux-process\n";
  return 0;
}
int profile() {
  std::cout << "profile=linux-hosted-v1\nprocess=linux\nfilesystem=host-managed\n"
            << "network=host-managed\ndevice_access=not-granted-by-default\n"
            << "bare_metal_kernel=false\n";
  return 0;
}
int desktop_command(int argc, char** argv) {
  std::string selected;
  bool plan = false;
  bool launch = false;
  for (int i = 2; i < argc; ++i) {
    const std::string arg(argv[i]);
    if (arg == "--profile" && i + 1 < argc) {
      selected = argv[++i];
    } else if (arg == "--plan") {
      plan = true;
    } else if (arg == "--launch") {
      launch = true;
    } else if (arg == "--help" || arg == "-h") {
      std::cout << "usage: koronos-host desktop --profile {aurora|marine|freexp|freewin11} (--plan|--launch)\n"
                << "  --plan   report the host launcher contract without starting a process\n"
                << "  --launch start octavian-desktop-shell when it is installed on PATH\n";
      return 0;
    } else {
      std::cerr << "desktop: unknown or incomplete option: " << arg << '\n';
      return 2;
    }
  }
  if (selected != "aurora" && selected != "marine" &&
      selected != "freexp" && selected != "freewin11") {
    std::cerr << "desktop: a supported --profile is required\n";
    return 2;
  }
  if (plan == launch) {
    std::cerr << "desktop: choose exactly one of --plan or --launch\n";
    return 2;
  }
  if (plan) {
    std::cout << "profile=" << selected << '\n'
              << "provider=octavian-desktop-shell\n"
              << "execution=linux-hosted-process\n"
              << "koronos_native_claim=false\n";
    return 0;
  }
  std::string profile_arg = "--desktop=" + selected;
  std::vector<char*> child_argv;
  child_argv.push_back(const_cast<char*>("octavian-desktop-shell"));
  child_argv.push_back(profile_arg.data());
  const int status = run_program(std::move(child_argv));
  if (status == 127) {
    std::cerr << "desktop: octavian-desktop-shell unavailable on PATH\n";
  }
  return status;
}
int run_program(std::vector<char*> child_argv) {
  if (child_argv.empty() || child_argv.front() == nullptr) return 2;
  child_argv.push_back(nullptr);
  const pid_t pid = fork();
  if (pid < 0) { std::cerr << "fork: " << std::strerror(errno) << '\n'; return 1; }
  if (pid == 0) {
    execvp(child_argv[0], child_argv.data());
    const int exec_error = errno;
    std::cerr << "exec " << child_argv[0] << ": " << std::strerror(exec_error) << '\n';
    _exit(exec_error == ENOENT ? 127 : 126);
  }
  int status = 0;
  while (waitpid(pid, &status, 0) < 0) {
    if (errno == EINTR) continue;
    std::cerr << "waitpid: " << std::strerror(errno) << '\n'; return 1;
  }
  if (WIFEXITED(status)) return WEXITSTATUS(status);
  if (WIFSIGNALED(status)) return 128 + WTERMSIG(status);
  return 1;
}
int run_command(int argc, char** argv) {
  if (argc < 4 || std::string(argv[2]) != "--") {
    std::cerr << "usage: koronos-host run -- PROGRAM [ARG ...]\n"; return 2;
  }
  std::vector<char*> child_argv;
  for (int i = 3; i < argc; ++i) child_argv.push_back(argv[i]);
  return run_program(std::move(child_argv));
}
int voiceconnect_command(int argc, char** argv) {
  std::vector<char*> child_argv;
  child_argv.push_back(const_cast<char*>("voiceconnect"));
  for (int i = 2; i < argc; ++i) child_argv.push_back(argv[i]);
  return run_program(std::move(child_argv));
}
}
int main(int argc, char** argv) {
  if (argc < 2 || std::string(argv[1]) == "--help" || std::string(argv[1]) == "-h") {
    std::cout << "usage: koronos-host {info|profile|desktop --profile ID (--plan|--launch)|run -- PROGRAM [ARG ...]|voiceconnect [URI ...]}\n";
    return argc < 2 ? 2 : 0;
  }
  const std::string cmd(argv[1]);
  if (cmd == "info") return info();
  if (cmd == "profile") return profile();
  if (cmd == "desktop") return desktop_command(argc, argv);
  if (cmd == "run") return run_command(argc, argv);
  if (cmd == "voiceconnect") return voiceconnect_command(argc, argv);
  std::cerr << "unknown command: " << cmd << '\n'; return 2;
}
