#!/bin/sh

set -eu

usage() {
    cat <<'EOF'
Usage: sh install.sh [--dev] [--test] [--dry-run] [--venv-dir DIR] [--python PATH]

Options:
  --dev        Install development dependencies in addition to the TUI/Bluetooth runtime.
  --test       Install dev dependencies and run the test suite after installation.
  --dry-run    Print the resolved install commands without executing them.
  --venv-dir   Override the virtualenv directory (default: .venv).
  --python     Override the base Python executable used to create the virtualenv.
  -h, --help   Show this help text.
EOF
}

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$script_dir"

venv_dir=${FUGAZI_VENV_DIR:-.venv}
python_bin=${PYTHON_BIN:-}
mode=runtime
dry_run=0

while [ $# -gt 0 ]; do
    case "$1" in
        --dev)
            mode=dev
            ;;
        --test)
            mode=test
            ;;
        --dry-run)
            dry_run=1
            ;;
        --venv-dir)
            shift
            [ $# -gt 0 ] || { printf '%s\n' 'missing value for --venv-dir' >&2; exit 2; }
            venv_dir=$1
            ;;
        --python)
            shift
            [ $# -gt 0 ] || { printf '%s\n' 'missing value for --python' >&2; exit 2; }
            python_bin=$1
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            printf '%s\n' "unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
    shift
done

if [ -z "$python_bin" ]; then
    if command -v python3 >/dev/null 2>&1; then
        python_bin=$(command -v python3)
    elif command -v python >/dev/null 2>&1; then
        python_bin=$(command -v python)
    else
        printf '%s\n' 'python3 or python is required to install Fugazi' >&2
        exit 1
    fi
fi

platform=$(uname -s 2>/dev/null || printf '%s' unknown)
case "$platform" in
    Linux*)
        bluetooth_extra=bluetooth-linux
        ;;
    Darwin*)
        bluetooth_extra=bluetooth-macos
        ;;
    *)
        bluetooth_extra=bluetooth
        ;;
esac

if [ -x "$venv_dir/bin/python" ]; then
    venv_python=$venv_dir/bin/python
elif [ -x "$venv_dir/Scripts/python.exe" ]; then
    venv_python=$venv_dir/Scripts/python.exe
else
    venv_python=$venv_dir/bin/python
    if [ "$dry_run" -eq 0 ]; then
        "$python_bin" -m venv "$venv_dir"
        if [ -x "$venv_dir/bin/python" ]; then
            venv_python=$venv_dir/bin/python
        else
            venv_python=$venv_dir/Scripts/python.exe
        fi
    fi
fi

install_spec='.[tui,'"${bluetooth_extra}"']'
if [ "$mode" != runtime ]; then
    install_spec='.[dev,tui,'"${bluetooth_extra}"']'
fi

if [ "$dry_run" -eq 1 ]; then
    printf '%s\n' "python: $python_bin"
    printf '%s\n' "venv: $venv_dir"
    printf '%s\n' "install: $venv_python -m pip install -e \"$install_spec\""
    if [ "$mode" = test ]; then
        printf '%s\n' "test: $venv_python -m pytest -q"
    fi
    exit 0
fi

"$venv_python" -m pip install --upgrade pip setuptools wheel
"$venv_python" -m pip install -e "$install_spec"

if [ "$mode" = test ]; then
    "$venv_python" -m pytest -q
fi

printf '%s\n' "Fugazi installed in $venv_dir"
printf '%s\n' "Activate with: . \"$venv_dir/bin/activate\""
printf '%s\n' "Launch with: python -m fugazi.cli.tui"