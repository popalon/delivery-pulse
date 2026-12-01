"""Build and install an actual wheel, then run away from the checkout."""

import subprocess
import sys
import tempfile
import venv
from pathlib import Path


def main() -> None:
    source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "wheel",
                str(source),
                "--no-deps",
                "--wheel-dir",
                str(root / "dist"),
            ],
            check=True,
        )
        venv.EnvBuilder(with_pip=True, system_site_packages=True).create(root / "venv")
        python = root / "venv" / "bin" / "python"
        if sys.platform == "win32":
            python = root / "venv" / "Scripts" / "python.exe"
        wheel = next((root / "dist").glob("*.whl"))
        subprocess.run(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--no-deps",
                "--ignore-installed",
                str(wheel),
            ],
            check=True,
        )
        work = root / "outside"
        work.mkdir()
        code = """
from pathlib import Path
import delivery_pulse
from delivery_pulse.generation import GenerationConfig, generate_dataset
from delivery_pulse.warehouse import BuildConfig, build_warehouse
from delivery_pulse.warehouse.pipeline import get_baseline_metrics
from delivery_pulse.hypotheses.datasets import load_delivery_dataset
assert "site-packages" in delivery_pulse.__file__, delivery_pulse.__file__
root = Path.cwd()
raw = generate_dataset(GenerationConfig(profile="test", orders=80,
    output_dir=root / "raw")).output_dir
db = root / "wheel.duckdb"
result = build_warehouse(BuildConfig(raw, db))
assert result.validation.passed
assert len(result.mart_row_counts) == 5
assert get_baseline_metrics(db)
assert len(load_delivery_dataset(db)) == 80
print("WHEEL_OUTSIDE_CHECKOUT_PASS", delivery_pulse.__file__)
"""
        subprocess.run([str(python), "-c", code], cwd=work, check=True)


if __name__ == "__main__":
    main()
