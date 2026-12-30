"""Compatibility notice only. Never run a job from a project copy."""
import sys

sys.exit('STOP: This file is only a notice. For a check, run python -I -S -B "<Blueprint folder>/scripts/setup.py" '
         'check-memory (or check-installed) from the project root. Only if the project uses the optional launcher: '
         'python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" with the job arguments. '
         'If AGENTIC_TEAM_HOME is set, substitute that folder for $HOME/.agentic-team.')
