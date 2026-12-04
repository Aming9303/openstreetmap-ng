import os
import sys
from pathlib import Path

executable = Path('/proc/self/exe').resolve(strict=True)
with executable.open('rb') as handle:
    if handle.read(4) != b'\x7fELF':
        raise RuntimeError('The active interpreter is not a Linux ELF executable')

pythonpath = os.pathsep.join((os.getcwd(), *sys.path))
pythonhome = os.environ.pop('PYTHONHOME', None)
os.environ.pop('PYTHONPATH', None)
environment = ['-ex', f'set environment PYTHONPATH = {pythonpath}']
if pythonhome is not None:
    environment.extend(('-ex', f'set environment PYTHONHOME = {pythonhome}'))

arguments = (
    [
        '-c',
        'import sys; import speedup; '
        'assert sys.version_info[:2] == (3, 14); '
        'print("Debugger child Python:", sys.version, flush=True)',
    ]
    if '--smoke' in sys.argv[1:]
    else [
        '-m',
        'coverage',
        'run',
        '-m',
        'pytest',
        '--verbose',
        '--no-header',
        '--randomly-seed=108',
        '--extended',
    ]
)
os.execv(
    '/usr/bin/gdb',
    [
        'gdb',
        '--batch',
        '--return-child-result',
        '-ex',
        'set pagination off',
        *environment,
        '-ex',
        'run',
        '-ex',
        'thread apply all bt',
        '--args',
        str(executable),
        *arguments,
    ],
)
