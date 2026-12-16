# Contributing to Executor Framework

Thanks for your interest in contributing! This guide covers how to set up the
project, the conventions we follow, and how to submit a great pull request.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Development Workflow](#development-workflow)
- [Coding Conventions](#coding-conventions)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Requesting Features](#requesting-features)

## Code of Conduct

Be respectful and constructive. Harassment, discriminatory language, or hostile
behavior will not be tolerated. By participating, you agree to keep every
discussion civil and focused on the project.

## Getting Started

1. **Fork** the repository and clone your fork:

   ```bash
   git clone git@github.com:<your-username>/executor.git
   cd executor
   ```

2. **Create a branch** for your change:

   ```bash
   git checkout -b feat/short-description
   ```

3. **Configure and build** the library (requires a C++20 compiler and CMake 3.12+):

   ```bash
   cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
   cmake --build build -j
   ```

   This produces the shared library (`libexecutor.so` / `libexecutor.dylib` /
   `executor.dll`) from the sources in `src/`.

4. **Build and run the examples** (optional, separate CMake project — needs
   `libcurl` for the HTTP examples):

   ```bash
   cd examples
   cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
   cmake --build build -j
   ```

5. **Run the unit tests / benchmarks** (optional):

   ```bash
   cd uts        # long-running timer tests
   cmake -S . -B build && cmake --build build -j
   ./build/<test-binary>
   ```

   Benchmark scripts and their data live in `benmark/`; they are for measuring
   throughput/latency, not part of the library build.

6. **Verify your change** before opening a pull request (see
   [Development Workflow](#development-workflow)).

## Project Structure

| Directory | Purpose |
|---|---|
| `include/` | Public headers (`EventLoop.h`, `EventQueue.h`, `TimerManager.h`, `Task.h`, `Promise.h`, `Handler.h`, `Message.h`, …) |
| `src/` | Library implementation |
| `examples/` | Standalone CMake project with usage examples (coroutines, promises, timers, HTTP) |
| `uts/` | Unit / stress tests |
| `benmark/` | Benchmarks, measurement scripts and raw results |
| `doc/` | Design diagrams (`.puml`, `.drawio`), QA notes, presentation, generated API docs |
| `docs/i18n/` | Localized READMEs |
| `docs/assets/` | Repository banner / social preview image |

## Development Workflow

- Keep changes small and focused; one logical change per pull request.
- Build and test before pushing.
- Add or update tests for new logic when applicable.
- Update documentation (including the README if behavior, API or setup changes).
- Public headers must compile standalone: always include what you use
  (`#include <...>`) and keep platform-specific code behind `#ifdef` guards.

### Checks

```bash
# Library build (must be warning-clean on GCC/Clang)
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j

# Examples build
cmake -S examples -B examples/build -DCMAKE_BUILD_TYPE=Release
cmake --build examples/build -j
```

If you add or change a public header, make sure it is also included and used by
at least one example or test so CI exercises it.

### Platform notes

- Linux uses `timerfd` + `epoll` (and optionally `SIGEV_THREAD`) timer backends.
- macOS and other POSIX platforms use a portable `std::thread` +
  `std::condition_variable` timer backend.
- Keep `#ifdef __linux__` guards intact when touching timer code; try to build on
  your platform at minimum.

## Coding Conventions

### General

- Write clear, self-documenting code and keep functions small.
- Prefer descriptive names over comments; use comments only to explain *why*.
- Do not commit secrets, editor settings, build artifacts, or benchmark scratch
  output (see `.gitignore`).
- No owning raw pointers: use `std::unique_ptr` / `std::shared_ptr` and RAII for
  timers, handlers and messages.
- Thread-safety rules of a class must be stated in its header comment.

### C++

- Follow the [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html)
  naming and formatting (PascalCase types, camelCase methods, `m` prefix for
  members).
- Target **C++20**; avoid compiler-specific extensions in public headers.
- Keep public API changes backward compatible where practical; if a break is
  needed, document it in the commit message and README.
- Coroutines: keep the awaitable alive until resume completes, and document
  ownership of any captured references.
- Prefer `std::chrono` for all time calculations; no raw `time_t` arithmetic.
- Do not throw across thread boundaries; capture errors in
  `std::promise`/`Promise<T>` or return statuses.

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>
```

Common types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`.

Examples:

```
feat(timer): add periodic timer with microsecond precision
fix(eventqueue): avoid busy-wait when queue is empty
docs(readme): add multi-language links
```

## Pull Request Process

1. Make sure your branch is up to date with `main`.
2. Verify the library build (and examples if you changed them) passes locally.
3. Fill in the pull request description: what changed, why, and how it was tested.
4. Link related issues (e.g. `Closes #12`).
5. Be responsive to review feedback. Maintainers may request changes or ask
   questions.
6. A maintainer will merge once the PR is approved and CI is green.

## Reporting Bugs

Open an issue with:

- A clear, descriptive title
- Steps to reproduce (minimal code snippet if possible)
- Expected vs. actual behavior
- Environment (OS, compiler and version, CMake version)
- Logs, stack traces, or diagrams when possible

Please search existing issues first to avoid duplicates.

## Requesting Features

Open an issue describing:

- The problem you're trying to solve
- Your proposed API / solution
- Any alternatives you considered
- Impact on performance, thread-safety or platform support

For larger changes, discuss the approach in an issue before writing code so we
can align early.

---

Thanks for helping make Executor Framework better!
