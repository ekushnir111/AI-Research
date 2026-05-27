# Exercise — Bootstrap the environment

## Goal

A working dev environment + the real ARS repo cloned + a `mini-ars/` scaffold ready to extend in every later module.

## Steps

### 1. Clone the real repo

```bash
git clone https://github.com/Imbad0202/academic-research-skills.git ~/code/ars
cd ~/code/ars
```

### 2. Set up a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt pytest
```

### 3. Confirm pytest collects

```bash
pytest --collect-only -q | tail -20
```

You should see at least a few hundred test IDs. (At v3.9.4.2 there are 1561 tests; depending on optional deps, some will be skipped.) Failures here usually mean a missing optional dep — read the error, install, retry.

### 4. Run one small test file to confirm wiring

```bash
pytest tests/test_mark_read_args.py -v
```

This file is intentionally small and dependency-free — a good smoke check.

### 5. Scaffold `mini-ars/`

In a different directory (not inside the real repo):

```bash
mkdir -p ~/code/mini-ars/{research-brief/{agents,references,templates},contracts,scripts,tests/fixtures}
cd ~/code/mini-ars
git init
```

Copy the structure of `conftest.py` and a minimal `requirements-dev.txt`. Then run `pytest --collect-only` and confirm it finds zero tests but doesn't error.

### 6. Verify with the provided test

A test file lives at `solution/tests/test_setup.py` for this module. Copy it into your `mini-ars/tests/`:

```bash
cp <course>/00-setup/solution/tests/test_setup.py ~/code/mini-ars/tests/
cd ~/code/mini-ars
pytest tests/test_setup.py -v
```

It should pass.

## Definition of done

- `pytest --collect-only` succeeds on the real ARS repo.
- `pytest tests/test_mark_read_args.py` passes on the real ARS repo.
- `mini-ars/` exists with the layout above.
- `pytest tests/test_setup.py` passes inside `mini-ars/`.

## Stretch

Read `MODE_REGISTRY.md` end to end. You don't need to memorize the modes — you need to feel comfortable with the table shape.
