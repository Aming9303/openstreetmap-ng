import os
import subprocess
import sys

cases = {
    'duckdb-query-freeze': [
        '-c',
        'import gc; import duckdb; '
        'c = duckdb.connect(); '
        'assert c.execute("SELECT 42").fetchone() == (42,); c.close(); '
        'gc.collect(); gc.freeze()',
    ],
    'duckdb-query-freeze-unfreeze': [
        '-c',
        'import gc; import duckdb; '
        'c = duckdb.connect(); '
        'assert c.execute("SELECT 42").fetchone() == (42,); c.close(); '
        'gc.collect(); gc.freeze(); gc.unfreeze()',
    ],
    'pytest-full-unfreeze-at-exit': [
        '-c',
        'import atexit; import gc; import pytest; '
        'atexit.register(gc.unfreeze); '
        'raise SystemExit(pytest.main(["-q", "--randomly-seed=108", "--extended"]))',
    ],
}

failed = []
for name, arguments in cases.items():
    print(f'CASE {name}', flush=True)
    try:
        result = subprocess.run(
            [sys.executable, '-X', 'faulthandler', *arguments],
            env={**os.environ, 'PYTHONFAULTHANDLER': '1'},
            timeout=240,
            check=False,
        )
        code = result.returncode
    except subprocess.TimeoutExpired:
        code = 'timeout'
    print(f'RESULT {name}: {code}', flush=True)
    if code != 0:
        failed.append(name)

print(f'FINAL failed={failed}', flush=True)
sys.exit(bool(failed))
