#!/bin/bash
SF_TASK_ROOT=/workspace/scratch/5ad01a9b8127
export PATH="$SF_TASK_ROOT/build-tools/cmake/data/bin:$SF_TASK_ROOT/build-tools/bin:$SF_TASK_ROOT/test-runtime/usr/bin:$PATH"
export PYTHONPATH="$SF_TASK_ROOT/build-tools${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="$SF_TASK_ROOT/test-runtime/usr/lib/x86_64-linux-gnu:$SF_TASK_ROOT/test-runtime/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CPATH="$SF_TASK_ROOT/test-runtime/usr/include:$SF_TASK_ROOT/test-runtime/usr/include/x86_64-linux-gnu${CPATH:+:$CPATH}"
export LIBGL_ALWAYS_SOFTWARE=1
export LIBGL_DRIVERS_PATH=/usr/lib/x86_64-linux-gnu/dri
export NSISDIR="$SF_TASK_ROOT/test-runtime/usr/share/nsis"
exec "$@"
