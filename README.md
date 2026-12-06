# Editing

Video-editing workspace for Claude Code, with 11 open-source tools installed and documented.

- **[PLAYBOOK.md](PLAYBOOK.md)**: what each tool does, when to use it, how to run it, and what runs where.
- `tools/repos.tsv`: pinned upstream repos. `scripts/bootstrap.sh` clones them into `vendor/`
  (runs automatically at session start); `scripts/bootstrap.sh --global` also links the skills into
  `~/.claude/skills` for every project on your machine.
- `.claude/skills/`: agent skills from those repos, committed so they load in every session.
- `scripts/matte.py`: CPU background removal for people (RobustVideoMatting, ONNX).
- `scripts/install-ml.sh mmaudio|acestep|asr`: on-demand installs of the audio models (CUDA or CPU PyTorch) and the Egyptian Arabic speech-to-text models; `scripts/transcribe.py` runs the latter.
- `scripts/music.py`: a music bed from a text prompt with ACE-Step (GPU, or CPU with ~14 GB RAM).
