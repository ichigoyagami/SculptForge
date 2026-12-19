# Rebuild SculptForge 0.14.4 RZ1

The application source is GPL-3.0-or-later. The source ZIP includes the complete
0.14.4 tree with the RZ changes, tests, documentation and dependency references.

Use CMake 3.24 or later, Ninja and a C++20 compiler. CMake downloads pinned
third-party dependencies, so the first configuration needs network access.

## Windows

MSVC is supported by upstream. For this release the cross compiler is
llvm-mingw 20261006 UCRT x86_64, Clang 23.1.3, with static runtime libraries.
The compiler archive SHA256 is
`5f9c6ed95b2d4bdb2869a488c5fd5857fbdabcf288a0aa3eb1da43f6a08d8ab4`.

The rebuild folder contains the CMake toolchain used for the cross build.
Change its SF_LLVM path and the workspace path in run-env.sh for your machine.

```sh
cmake -S SculptForge-0.14.4-RZ1 -B build -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/absolute/path/windows-toolchain.cmake \
  -DCMAKE_BUILD_TYPE=Release -DSCULPTFORGE_BUILD_TESTS=OFF \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build build -j4
cmake --install build --prefix /absolute/path/staged
```

WebRTC is enabled. Windows WebAssembly plugins need the upstream MSVC runtime
and are unavailable in this MinGW package. The source retains MSVC support.

## Installer

NSIS 3.09 or later builds installer.nsi. Pass absolute paths before the filename:

```sh
makensis -DSF_PAYLOAD=/path/staged -DSF_EXTRA=/path/support \
  -DSF_SOURCE=/path/source -DSF_ICON=/path/sculptforge.ico \
  -DSF_OUTPUT=/path/SculptForge-0.14.4-RZ1-Setup.exe installer.nsi
```

SF_SOURCE contains the complete application source ZIP, this guide,
installer.nsi and uninstall-files.nsh. The support folder contains test fixtures,
the test scripts and installed-files.json. That manifest hashes every payload
file except itself. The uninstaller lists only exact package files and empty
directories. Regenerate both lists when changing the package payload.

See the accompanying test report for validation on the release sources.

## Python scripting in this Windows package

The package enables SCULPTFORGE_APP_PYTHON and ships the pinned CPython 3.13.9
runtime downloaded by tools/ci/python-runtime.sh (Windows archive SHA256
76e0a9749c4deeb975a4b6b36d54be4e43f0c2a4c654bedab5d2e4d62dbc3006).
For an MSVC build, pass -DSCULPTFORGE_APP_PYTHON=ON and
-DSCULPTFORGE_PYTHON_RUNTIME=/path/to/windows/python.

For this Linux-to-Windows cross build, the host interpreter used for CMake's
queries was the same 3.13.9 Linux runtime. Pass its python3.13 as
Python_EXECUTABLE, the Windows runtime include folder as Python_INCLUDE_DIR,
its libs/python313.lib as Python_LIBRARY, and its root as
Python_RUNTIME_LIBRARY_DIRS. Set CMAKE_POLICY_DEFAULT_CMP0190=OLD for these
explicit host/target artifacts. The toolchain disables host pkg-config lookup.
The CMake integration removes host Unix libraries from Python::Python in a
Windows cross build and links the MinGW scripting host's C++ runtime statically.
Copy vcruntime140.dll and vcruntime140_1.dll from the pinned Windows Python runtime
beside the application and host DLL. The runtime's license is installed under
bin/python/LICENSE.txt.
