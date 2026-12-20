#!/bin/sh
cd "$(dirname "$0")" || exit 1

pick_python() {
  if command -v python3.12 >/dev/null 2>&1; then
    echo python3.12
    return
  fi
  if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)'; then
    echo python3
    return
  fi
  if command -v python >/dev/null 2>&1 && python -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)'; then
    echo python
    return
  fi
}

PY=$(pick_python)
if [ -z "$PY" ]; then
  echo "Python 3.12 is required: https://www.python.org/downloads/"
  exit 1
fi

if [ ! -x .venv/bin/python ]; then
  "$PY" -m venv .venv || exit 1
fi

. .venv/bin/activate
python -m pip install -r requirements.txt || exit 1
python manage.py migrate || exit 1

if command -v xdg-open >/dev/null 2>&1; then
  (sleep 2 && xdg-open http://127.0.0.1:8000/) >/dev/null 2>&1 &
elif command -v open >/dev/null 2>&1; then
  (sleep 2 && open http://127.0.0.1:8000/) >/dev/null 2>&1 &
fi

exec python manage.py runserver 127.0.0.1:8000
