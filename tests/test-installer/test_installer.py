from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALLER = REPO_ROOT / "installer" / "install.py"
UNINSTALLER = REPO_ROOT / "installer" / "uninstall.py"
DOCTOR = REPO_ROOT / "installer" / "doctor.py"
BUILDER = REPO_ROOT / "installer" / "build-dist.py"
SKILL_NAME = "knowledge-mastery-cocreators"


def run_script(
    script: Path,
    *args: str,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


class InstallerTests(unittest.TestCase):
    def test_dry_run_does_not_create_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            result = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
                "--dry-run",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[dry-run]", result.stdout)
            self.assertFalse(root.exists())

    def test_install_is_idempotent_and_doctor_detects_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            first = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(first.returncode, 0, first.stderr)
            installed = root / SKILL_NAME
            self.assertTrue((installed / "SKILL.md").is_file())
            self.assertTrue((installed / ".kmc-managed.json").is_file())

            second = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("Already installed", second.stdout)

            doctor = run_script(
                DOCTOR,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(doctor.returncode, 0, doctor.stderr)
            self.assertIn("[generic] installed", doctor.stdout)

    def test_default_doctor_returns_source_report_without_requiring_all_agents(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            env = os.environ.copy()
            env["HOME"] = temp
            env["USERPROFILE"] = temp
            result = run_script(DOCTOR, "--json", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(
                report["source"]["status"] if "status" in report["source"] else "ok",
                "ok",
            )
            generic = next(item for item in report["targets"] if item["target"] == "generic")
            self.assertEqual(generic["status"], "skipped")

    def test_managed_upgrade_backs_up_modified_install(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            install = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(install.returncode, 0, install.stderr)

            skill_file = root / SKILL_NAME / "SKILL.md"
            skill_file.write_text("user modification\n", encoding="utf-8")

            upgrade = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
                "--upgrade",
            )
            self.assertEqual(upgrade.returncode, 0, upgrade.stderr)
            self.assertIn("Previous version backed up", upgrade.stdout)
            self.assertIn("name: knowledge-mastery-cocreators", skill_file.read_text(encoding="utf-8"))

            backups = list(root.glob(f".{SKILL_NAME}.backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(
                (backups[0] / "SKILL.md").read_text(encoding="utf-8"),
                "user modification\n",
            )

    def test_unmanaged_directory_is_protected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            skill_dir = root / SKILL_NAME
            skill_dir.mkdir(parents=True)
            sentinel = skill_dir / "user-owned.txt"
            sentinel.write_text("keep me", encoding="utf-8")

            install = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertNotEqual(install.returncode, 0)
            self.assertIn("Unmanaged directory", install.stderr)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep me")

            uninstall = run_script(
                UNINSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertNotEqual(uninstall.returncode, 0)
            self.assertTrue(sentinel.exists())

    def test_force_backs_up_unmanaged_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            skill_dir = root / SKILL_NAME
            skill_dir.mkdir(parents=True)
            (skill_dir / "user-owned.txt").write_text("keep me", encoding="utf-8")

            result = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
                "--force",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((skill_dir / "SKILL.md").is_file())
            backups = list(root.glob(f".{SKILL_NAME}.backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(
                (backups[0] / "user-owned.txt").read_text(encoding="utf-8"),
                "keep me",
            )

    def test_uninstall_only_moves_managed_installation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            install = run_script(
                INSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(install.returncode, 0, install.stderr)

            uninstall = run_script(
                UNINSTALLER,
                "--target",
                "generic",
                "--dest",
                str(root),
            )
            self.assertEqual(uninstall.returncode, 0, uninstall.stderr)
            self.assertFalse((root / SKILL_NAME).exists())
            backups = list(root.glob(f".{SKILL_NAME}.uninstalled-*"))
            self.assertEqual(len(backups), 1)
            self.assertTrue((backups[0] / "SKILL.md").is_file())

    def test_adapter_catalog_and_overlay_files_are_valid(self) -> None:
        catalog_path = REPO_ROOT / "adapters" / "catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        self.assertEqual(catalog["skill_name"], SKILL_NAME)
        self.assertEqual(
            {entry["id"] for entry in catalog["adapters"]},
            {"generic", "codex", "claude-code", "gemini-cli", "cursor"},
        )

        for entry in catalog["adapters"]:
            manifest_path = REPO_ROOT / "adapters" / entry["manifest"]
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["id"], entry["id"])
            self.assertIn(manifest["status"], {"verified", "designed", "manual", "unsupported"})
            for overlay in manifest.get("files", []):
                self.assertTrue((manifest_path.parent / overlay["source"]).is_file())

    def test_designed_adapters_install_to_their_project_paths(self) -> None:
        expected_roots = {
            "codex": Path(".agents") / "skills",
            "claude-code": Path(".claude") / "skills",
            "gemini-cli": Path(".gemini") / "skills",
            "cursor": Path(".cursor") / "skills",
        }
        with tempfile.TemporaryDirectory() as temp:
            project_root = Path(temp) / "course-project"
            project_root.mkdir()
            for target, relative_root in expected_roots.items():
                with self.subTest(target=target):
                    result = run_script(
                        INSTALLER,
                        "--target",
                        target,
                        "--scope",
                        "project",
                        "--project",
                        str(project_root),
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    installed = project_root / relative_root / SKILL_NAME
                    marker = json.loads(
                        (installed / ".kmc-managed.json").read_text(encoding="utf-8")
                    )
                    self.assertEqual(marker["target"], target)
                    self.assertTrue((installed / "SKILL.md").is_file())
                    if target == "codex":
                        self.assertTrue((installed / "agents" / "openai.yaml").is_file())

    def test_build_dist_creates_installable_archive(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp)
            output = temp_root / "Knowledge-Mastery-CoCreators.zip"
            result = run_script(BUILDER, "--output", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.is_file())

            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
                self.assertIn("release-manifest.json", names)
                self.assertIn(
                    f"skill/{SKILL_NAME}/SKILL.md",
                    names,
                )
                self.assertIn(f"adapters/codex/agents/openai.yaml", names)

                extracted = temp_root / "extracted"
                archive.extractall(extracted)

            installed_root = temp_root / "installed-skills"
            install = run_script(
                extracted / "installer" / "install.py",
                "--target",
                "generic",
                "--dest",
                str(installed_root),
            )
            self.assertEqual(install.returncode, 0, install.stderr)
            self.assertTrue((installed_root / SKILL_NAME / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
