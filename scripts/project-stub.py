"""Compatibility notice only. Never run a job from a project copy."""
import sys

sys.exit('STOP: From the project root use python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" '
         'with the job arguments, or add check-installed or check-memory for a check. '
         'If AGENTIC_TEAM_HOME is set, substitute that folder for $HOME/.agentic-team.')
