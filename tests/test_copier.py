from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from copier.main import run_copy

TEMPLATE_PATH = Path(__file__).parent.parent
COPIER_CONFIG = yaml.safe_load((TEMPLATE_PATH / "copier.yml").read_text())
ODOO_VERSIONS = COPIER_CONFIG["odoo_version"]["choices"]
DOCKER_ODOO_VERSION = COPIER_CONFIG["docker_odoo_version"]["default"]


class TestCopier(TestCase):
    def test_copy(self):
        for odoo_version in ODOO_VERSIONS:
            with self.subTest(odoo_version=odoo_version), TemporaryDirectory() as tmp:
                path = Path(tmp)
                run_copy(
                    src_path=str(TEMPLATE_PATH),
                    dst_path=path,
                    data=dict(
                        odoo_version=odoo_version,
                        project_slug="my-project",
                        project_name="My Project",
                    ),
                    vcs_ref="HEAD",
                    defaults=True,
                    unsafe=True,
                )
                self.assertTrue((path / "README.md").is_file())
                self.assertTrue((path / "requirements.txt").is_file())
                self.assertIn(
                    f"FROM ghcr.io/odoo-it/docker-odoo:{odoo_version}.{DOCKER_ODOO_VERSION}\n",
                    (path / "Dockerfile").read_text(),
                )
                self.assertIn(
                    f"branch = {odoo_version}", (path / ".gitmodules").read_text()
                )
