import os
import subprocess
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Open all local dev terminals (infra, backend, frontend, worker) via scripts/run-all-terminals.ps1."

    def add_arguments(self, parser):
        parser.add_argument(
            "--frontend-port",
            type=int,
            default=3001,
            help="Frontend port to pass to the launcher script (default: 3001).",
        )
        parser.add_argument(
            "--skip-bootstrap",
            action="store_true",
            help="Skip infra bootstrap terminal.",
        )

    def handle(self, *args, **options):
        if os.name != "nt":
            raise CommandError("run_all_terminals is currently supported on Windows only.")

        project_root = Path(__file__).resolve().parents[3]
        script_path = project_root / "scripts" / "run-all-terminals.ps1"
        if not script_path.exists():
            raise CommandError(f"Launcher script not found: {script_path}")

        cmd = [
            "powershell",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(script_path),
            "-FrontendPort",
            str(options["frontend_port"]),
        ]
        if options["skip_bootstrap"]:
            cmd.append("-SkipBootstrap")

        try:
            subprocess.Popen(cmd, cwd=str(project_root))
        except Exception as exc:
            raise CommandError(f"Failed to start launcher: {exc}") from exc

        self.stdout.write(
            self.style.SUCCESS(
                "Launcher started. New terminals should open shortly."
            )
        )
