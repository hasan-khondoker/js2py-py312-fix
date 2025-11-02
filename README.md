# js2py Python 3.12 Fix

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A simple patch to make js2py work with Python 3.12+

## Problem

js2py fails to import in Python 3.12 with the following error:
```
KeyError: 3
  File "js2py/utils/injector.py", line 121, in append_arguments
    arg = name_translations[inst.arg]
```

## Solution

The fix is simple - change one line in `injector.py` to handle unknown bytecode instructions gracefully.

## Installation

### Option 1: Automatic patch script

```bash
pip install js2py
python patch_js2py.py
```

### Option 2: Manual patch

1. Install js2py:
```bash
pip install js2py
```

2. Locate the file (usually at):
```bash
# Linux/Mac
~/.local/lib/python3.12/site-packages/js2py/utils/injector.py

# Windows
%APPDATA%\Python\Python312\site-packages\js2py\utils\injector.py

# Termux
/data/data/com.termux/files/usr/lib/python3.12/site-packages/js2py/utils/injector.py
```

3. Edit line 121 in `injector.py`:

**Before:**
```python
arg = name_translations[inst.arg]
```

**After:**
```python
arg = name_translations.get(inst.arg)
```

4. Save and test:
```bash
python3.12 -c "import js2py; print('Success!')"
```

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