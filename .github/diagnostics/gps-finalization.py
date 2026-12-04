import os
import sys
from pathlib import Path

executable = Path('/proc/self/exe').resolve(strict=True)
with executable.open('rb') as handle:
    if handle.read(4) != b'\x7fELF':
        raise RuntimeError('The active interpreter is not a Linux ELF executable')

os.environ['PYTHONPATH'] = os.pathsep.join((os.getcwd(), *sys.path))
os.execv(
    '/usr/bin/gdb',
    [
        'gdb',
        '--batch',
        '--return-child-result',
        '-ex',
        'set pagination off',
        '-ex',
        'run',
        '-ex',
        'thread apply all bt',
        '--args',
        str(executable),
        '-m',
        'coverage',
        'run',
        '-m',
        'pytest',
        '--verbose',
        '--no-header',
        '--randomly-seed=108',
        '--extended',
    ],
)
