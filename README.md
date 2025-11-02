# js2py Python 3.12 Fix

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A simple patch to make js2py work with Python 3.11+.

## Problem

`js2py` is unmaintained and fails on Python 3.11+ with two known errors:

**1. `KeyError` on import (Python 3.12+):**
This is due to new bytecode instructions in Python 3.12.
```
KeyError: 3
  File "js2py/utils/injector.py", line 121, in append_arguments
    arg = name_translations[inst.arg]
```

**2. `AttributeError` during evaluation (Python 3.11+):**
This is due to changes in the `inspect.stack()` API.
```
AttributeError: 'frame' object has no attribute 'f_locals'
```

This repository provides a single script to fix both issues.

## Solution

The patch script applies two fixes:
1.  It changes a dictionary access in `injector.py` from `[...]` to `.get()` to handle unknown bytecode instructions gracefully.
2.  It updates the fragile `inspect.stack()` call in `jseval.py` to be compatible with the modern `inspect` API in Python 3.11+.

## Installation

This command will install `js2py` and then apply the patches to the installed library files.

```bash
pip install js2py
python patch_js2py.py
```

### Manual Patch

If the automatic script fails, you can apply the fixes manually.

**Fix 1: `injector.py`**

1.  Locate `js2py/utils/injector.py` in your `site-packages` directory.
2.  Find the line: `arg = name_translations[inst.arg]`
3.  Change it to: `arg = name_translations.get(inst.arg)`

**Fix 2: `jseval.py`**

1.  Locate `js2py/host/jseval.py` in your `site-packages` directory.
2.  Find the line: `local_scope = inspect.stack()[3][0].f_locals['var']`
3.  Replace it with this block:
    ```python
    import sys
    if sys.version_info >= (3, 11):
        frame = inspect.stack()[3].frame
        local_scope = frame.f_locals.get('var')
    else:
        local_scope = inspect.stack()[3][0].f_locals.get('var')
    ```

## Usage

After patching, use js2py normally:

```python
import js2py

# Evaluate JavaScript
result = js2py.eval_js('2 + 2')
print(result)  # 4
```

## Note

This is an unofficial patch. The original js2py library is not actively maintained. Consider using alternatives like:
- [PyMiniRacer](https://github.com/sqreen/PyMiniRacer)
- [PyExecJS](https://github.com/doloopwhile/PyExecJS)

## License

This patch is provided as-is. js2py original license applies.