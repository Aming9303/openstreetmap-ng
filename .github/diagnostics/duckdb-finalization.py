import os
import subprocess
import sys

cases = {
    'speedup-control': 'import speedup',
    'duckdb-import': 'import duckdb; print(duckdb.__version__, flush=True)',
    'duckdb-query-closed': (
        'import duckdb; '
        'c = duckdb.connect(); '
        'assert c.execute("SELECT 42").fetchone() == (42,); c.close()'
    ),
    'numpy-duckdb-query-closed': (
        'import numpy; import duckdb; '
        'c = duckdb.connect(); '
        'assert c.execute("SELECT 42").fetchone() == (42,); c.close()'
    ),
    'app-db-import': 'import app.db',
}

failed = []
for name, source in cases.items():
    print(f'CASE {name}', flush=True)
    try:
        result = subprocess.run(
            [sys.executable, '-X', 'faulthandler', '-c', source],
            env={**os.environ, 'PYTHONFAULTHANDLER': '1'},
            timeout=60,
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
