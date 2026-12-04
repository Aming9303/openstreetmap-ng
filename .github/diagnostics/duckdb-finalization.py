import os
import subprocess
import sys

cases = {
    'app-db-query-closed': [
        '-c',
        'import app.db; import duckdb; '
        'c = duckdb.connect(); '
        'assert c.execute("SELECT 42").fetchone() == (42,); c.close()',
    ],
    'pytest-collection-no-coverage': [
        '-m', 'pytest', '--collect-only', '-q', '--randomly-seed=108', '--extended',
    ],
    'pytest-full-no-coverage': [
        '-m', 'pytest', '-q', '--randomly-seed=108', '--extended',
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
