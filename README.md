# finger-checkup

![Python](https://img.shields.io/badge/python-3.13-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Output](https://img.shields.io/badge/output-entry.txt-lightgrey)

A small Python program that writes a single line of text to `entry.txt` in the
output directory (`$MAKEFUN_OUTPUT_DIR`, or `/output` by default). The write is
atomic, the file is verified after writing, and repeated runs produce identical
bytes.

## Run

```sh
python3 main.py
```
