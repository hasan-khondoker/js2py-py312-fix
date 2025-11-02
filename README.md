# js2py Python 3.12 Fix

![Python Version](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A script to patch the `js2py==0.74` library to make it compatible with Python 3.12.

## Problem

`js2py` version 0.74 is not compatible with Python 3.12 due to changes in bytecode handling (`LOAD_ATTR` opcode) and other minor incompatibilities. This results in `AttributeError` and `TypeError` exceptions during execution.

## Solution

This repository provides a single, comprehensive script that:
1.  Ensures you have a clean install of `js2py==0.74`.
2.  Applies the necessary patches to `injector.py` and `translating_nodes.py` to add Python 3.12 support.
3.  Verifies that the patches were successful.

## Installation and Patching

Simply run the patch script. It will handle uninstalling any existing `js2py` version and installing the correct one before patching.

```bash
python patch_js2py.py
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

## Contributing

Found an issue or have an improvement? Please open an issue or submit a pull request. Contributions are welcome!

## License

This patch script is released under the MIT License. The `js2py` library itself is under its own respective license.

## Credits

- **Original `js2py` library:** [PiotrDabkowski/Js2Py](https://github.com/PiotrDabkowski/Js2Py)
- **Fix discovered by:** [Your Name]

## Note on Alternatives

As the original `js2py` library is not actively maintained, you may want to consider more modern alternatives for new projects:
- [PyMiniRacer](https://github.com/sqreen/PyMiniRacer)
- [PyExecJS](https://github.com/doloopwhile/PyExecJS)