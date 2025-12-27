from __future__ import annotations
from pathlib import Path
import re
import yaml
from .schema import StrategySpec
from .validators import validate_spec
from .templates import render_readme, render_run_py


def slugify(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s or "strategy"


def export_spec_yaml(spec: StrategySpec) -> str:
    # pydantic model -> dict -> yaml
    data = spec.model_dump()
    return yaml.safe_dump(data, sort_keys=False)


def generate_project(spec: StrategySpec, out_root: Path) -> dict:
    out_root.mkdir(parents=True, exist_ok=True)
    project_name = slugify(spec.name)
    project_dir = out_root / project_name
    data_dir = project_dir / "data"

    project_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    warnings = validate_spec(spec)

    # Write files
    (project_dir / "strategy.yaml").write_text(export_spec_yaml(spec), encoding="utf-8")
    (project_dir / "README.md").write_text(render_readme(spec, warnings), encoding="utf-8")
    (project_dir / "requirements.txt").write_text("pandas\nnumpy\npyyaml\n", encoding="utf-8")
    (project_dir / "run.py").write_text(render_run_py(spec), encoding="utf-8")

    # Data placeholder (not real data)
    placeholder = "ts,open,high,low,close,volume\n"
    (data_dir / "prices.csv").write_text(placeholder, encoding="utf-8")

    return {
        "project_name": project_name,
        "project_dir": str(project_dir),
        "warnings": warnings,
        "files": ["strategy.yaml", "README.md", "requirements.txt", "run.py", "data/prices.csv"],
    }
