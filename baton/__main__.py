"""Cho phép chạy `python -m baton` mà không cần cài đặt gì."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
