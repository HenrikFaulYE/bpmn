"""One-command wrapper for the offline synthetic demo dataset generator."""

from __future__ import annotations

from demo_generator.cli import main


if __name__ == "__main__":
    raise SystemExit(main(["all", *__import__("sys").argv[1:]]))
