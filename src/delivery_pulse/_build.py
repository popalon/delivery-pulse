"""Keep the checkout SQL authoritative while bundling it into built wheels."""

from pathlib import Path

from setuptools.command.build_py import build_py


class BuildPy(build_py):
    """Copy SQL into the installable package after Python modules are built."""

    def run(self) -> None:
        super().run()
        self.copy_tree("sql", str(Path(self.build_lib) / "delivery_pulse" / "sql"))
