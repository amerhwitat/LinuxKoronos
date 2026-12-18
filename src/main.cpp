#include <arpa/inet.h>
#include <cerrno>
#include <cstring>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
#include <netdb.h>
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
std::string capture(const std::vector<std::string>& args, int& exit_code) {
  int pipefd[2];
  if (pipe(pipefd) != 0) { exit_code = 1; return std::strerror(errno); }
  const pid_t pid = fork();
  if (pid < 0) { close(pipefd[0]); close(pipefd[1]); exit_code = 1; return std::strerror(errno); }
  if (pid == 0) {
    close(pipefd[0]);
    dup2(pipefd[1], STDOUT_FILENO);
    close(pipefd[1]);
    std::vector<char*> av;
    for (const auto& a : args) av.push_back(const_cast<char*>(a.c_str()));
    av.push_back(nullptr);
    execvp(av[0], av.data());
    _exit(errno == ENOENT ? 127 : 126);
  }
  close(pipefd[1]);
  std::string output;
  char buffer[1024];
  ssize_t n = 0;
  while ((n = read(pipefd[0], buffer, sizeof(buffer))) > 0) {
    if (output.size() < 16384) output.append(buffer, static_cast<std::size_t>(n));
  }
  close(pipefd[0]);
  int status = 0;
  while (waitpid(pid, &status, 0) < 0 && errno == EINTR) {}
  exit_code = WIFEXITED(status) ? WEXITSTATUS(status) : 1;
  return output;
}
bool detached(const std::vector<std::string>& args) {
  const pid_t pid = fork();
  if (pid < 0) return false;
  if (pid == 0) {
    const pid_t child = fork();
    if (child < 0) _exit(1);
    if (child > 0) _exit(0);
    setsid();
    std::vector<char*> av;
    for (const auto& a : args) av.push_back(const_cast<char*>(a.c_str()));
    av.push_back(nullptr);
    execvp(av[0], av.data());
    _exit(127);
  }
  int status = 0;
  while (waitpid(pid, &status, 0) < 0 && errno == EINTR) {}
  return WIFEXITED(status) && WEXITSTATUS(status) == 0;
}
std::string url_encode(const std::string& value) {
  const char* hex = "0123456789ABCDEF";
  std::string out;
  for (unsigned char c : value) {
    if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
        (c >= '0' && c <= '9') || c == '-' || c == '_' || c == '.' || c == '~') out.push_back(static_cast<char>(c));
    else if (c == ' ') out.push_back('+');
    else { out.push_back('%'); out.push_back(hex[c >> 4]); out.push_back(hex[c & 15]); }
  }
  return out;
}
int web_search(int argc, char** argv) {
  if (argc < 3) { std::cerr << "usage: koronos-host web-search QUERY...\n"; return 2; }
  std::string query;
  for (int i = 2; i < argc; ++i) { if (!query.empty()) query.push_back(' '); query += argv[i]; }
  const std::string url = "https://duckduckgo.com/?q=" + url_encode(query);
  if (!detached({"xdg-open", url})) { std::cerr << "Could not launch xdg-open; install a desktop URL handler.\n"; return 1; }
  return 0;
}
int network_settings(bool vpn) {
  if (detached({"gnome-control-center", "network"})) return 0;
  if (!vpn && detached({"nm-connection-editor"})) return 0;
  std::cerr << "No supported graphical network settings panel found. Configure networking with your desktop environment or NetworkManager.\n";
  return 1;
}
void dns_check(const char* host) {
  addrinfo hints{}; hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;
  addrinfo* result = nullptr;
  const int rc = getaddrinfo(host, "443", &hints, &result);
  if (rc != 0) { std::cout << "DNS " << host << ": FAILED (" << gai_strerror(rc) << ")\n"; return; }
  std::cout << "DNS " << host << ": ";
  bool first = true;
  char address[INET6_ADDRSTRLEN]{};
  for (addrinfo* p = result; p != nullptr; p = p->ai_next) {
    const void* src = p->ai_family == AF_INET ? static_cast<const void*>(&reinterpret_cast<sockaddr_in*>(p->ai_addr)->sin_addr)
                                                : static_cast<const void*>(&reinterpret_cast<sockaddr_in6*>(p->ai_addr)->sin6_addr);
    if (inet_ntop(p->ai_family, src, address, sizeof(address))) {
      if (!first) std::cout << ", ";
      std::cout << address; first = false;
    }
  }
  std::cout << "\n";
  freeaddrinfo(result);
}
int netdiag(bool public_ip) {
  std::cout << "LinuxKoronos hosted network diagnostics (read-only)\n";
  dns_check("ipinfo.io");
  dns_check("connectivitycheck.gstatic.com");
  dns_check("www.cloudflare.com");
  for (const char* endpoint : {"https://connectivitycheck.gstatic.com/generate_204", "https://www.cloudflare.com/cdn-cgi/trace"}) {
    int code = 0;
    const std::string status = capture({"curl", "--silent", "--show-error", "--max-time", "8", "--output", "/dev/null", "--write-out", "%{http_code}", endpoint}, code);
    std::cout << "HTTPS " << endpoint << ": " << (code == 0 ? status : "FAILED (curl exit " + std::to_string(code) + ")") << "\n";
  }
  const char* proxy_names[] = {"HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"};
  bool configured = false;
  for (const char* name : proxy_names) if (std::getenv(name) != nullptr) { std::cout << "Proxy environment: " << name << " is configured (value hidden)\n"; configured = true; }
  if (!configured) std::cout << "Proxy environment: no standard proxy variables detected\n";
  if (public_ip) {
    int code = 0;
    const std::string body = capture({"curl", "--fail", "--silent", "--show-error", "--max-time", "8", "https://ipinfo.io/json"}, code);
    if (code == 0) std::cout << "Public IP / ISP lookup (ipinfo.io):\n" << body << "\n";
    else std::cout << "Public IP / ISP lookup failed (curl exit " << code << ")\n";
    std::cout << "Privacy: this explicit option sends your public IP to ipinfo.io.\n";
  } else {
    std::cout << "Public IP lookup skipped. Re-run with --public-ip to share your IP with ipinfo.io.\n";
  }
  std::cout << "A failed endpoint alone does not prove ISP blocking; compare DNS and HTTPS results on another network.\n";
  return 0;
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
    std::cout << "usage: koronos-host {info|profile|run -- PROGRAM [ARG ...]|netdiag [--public-ip]|web-search QUERY...|network-settings|vpn-settings|desktop --profile ID (--plan|--launch)|voiceconnect [URI ...]}\n";
    return argc < 2 ? 2 : 0;
  }
  const std::string cmd(argv[1]);
  if (cmd == "info") return info();
  if (cmd == "profile") return profile();
  if (cmd == "desktop") return desktop_command(argc, argv);
  if (cmd == "run") return run_command(argc, argv);
  if (cmd == "netdiag") return netdiag(argc > 2 && std::string(argv[2]) == "--public-ip");
  if (cmd == "web-search") return web_search(argc, argv);
  if (cmd == "network-settings") return network_settings(false);
  if (cmd == "vpn-settings") return network_settings(true);
  if (cmd == "voiceconnect") return voiceconnect_command(argc, argv);
  std::cerr << "unknown command: " << cmd << '\n'; return 2;
}
