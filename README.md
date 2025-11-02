# js2py Python 3.12 Fix

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A simple patch to make js2py work with Python 3.12+.

## Problem

`js2py` is unmaintained and fails on Python 3.12 with two known errors:

**1. `KeyError` on import:**
```
KeyError: 3
  File "js2py/utils/injector.py", line 121, in append_arguments
    arg = name_translations[inst.arg]
```

**2. `AttributeError` during evaluation:**
```
AttributeError: 'frame' object has no attribute 'stack'
  File "js2py/host/jseval.py", line 11, in Eval
    local_scope = inspect.stack()[3][0].f_locals['var']
```

This repository provides a single script to fix both issues.

## Solution

The patch script applies two fixes:
1.  It changes a dictionary access in `injector.py` from `[...]` to `.get()` to handle unknown bytecode instructions gracefully.
2.  It changes the fragile `inspect.stack()` call in `jseval.py` to the more direct `sys._getframe()` to correctly access the caller's scope.

## Installation

### Automatic Patch (Recommended)

This command will install `js2py` and then apply the patches to the installed library files.

```bash
pip install js2py
python patch_js2py.py
```

### Manual Patch

If the automatic script fails, you can apply the fixes manually.

**Fix 1: `injector.py`**

1.  Locate `js2py/utils/injector.py` in your `site-packages` directory.
2.  Go to the line containing `arg = name_translations[inst.arg]` (around line 121).
3.  Change it to: `arg = name_translations.get(inst.arg)`

**Fix 2: `jseval.py`**

1.  Locate `js2py/host/jseval.py` in your `site-packages` directory.
2.  Add `import sys` to the top of the file.
3.  Find the line: `local_scope = inspect.stack()[3][0].f_locals['var']` (around line 11).
4.  Change it to: `local_scope = sys._getframe(3).f_locals['var']`

## Usage

After patching, use js2py normally:

```python
import js2py

# Evaluate JavaScript
result = js2py.eval_js('2 + 2')
print(result)  # 4

# Run JavaScript code
js_code = """
function greet(name) {
    return "Hello, " + name + "!";
}
greet("World");
"""
print(js2py.eval_js(js_code))  # Hello, World!
```

## Compatibility

- ✅ Python 3.12
- ✅ Python 3.11
- ✅ Python 3.10 and below (original js2py)

## Note

This is an unofficial patch. The original js2py library is not actively maintained. Consider using alternatives like:
- [PyMiniRacer](https://github.com/sqreen/PyMiniRacer)
- [PyExecJS](https://github.com/doloopwhile/PyExecJS)

## License

This patch is provided as-is. js2py original license applies.

## Contributing

Found an issue? Please open an issue or submit a pull request.

## Credits

- Original js2py: [PiotrDabkowski/Js2Py](https://github.com/PiotrDabkowski/Js2Py)
- Fix discovered by: [Your Name]
