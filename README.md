# mymake.py

A minimal, custom `make`-like build tool written in pure Python.

## Features
- Parses simple Makefiles
- Supports variables (`CC`, `CFLAGS`, ...)
- Builds targets based on dependencies
- No external dependencies

## Usage

```bash
python mymake.py [target]
# or just
python mymake.py        # builds first target

##Limitations

- Very basic parsing
- No pattern rules, no phony targets, no automatic timestamp checking yet

You can create these files directly on GitHub after the first push, or locally:

```bash
# Example: create README
echo "# mymake.py" > README.md
git add README.md
git commit -m "Add README"
git push
