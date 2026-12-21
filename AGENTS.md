# Dotfiles

Personal macOS dotfiles managed with GNU Stow. This repo is **public**.

## Layout
- Each top-level folder is a Stow package whose contents mirror `$HOME`
  (e.g. `nvim/.config/nvim/` → `~/.config/nvim`).
- Top-level files (`README.md`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`) are not stowed.
- `~/.config/<tool>` entries are folder symlinks into this repo, so editing
  `~/.config/nvim/...` edits the repo directly.

## Adding a config
1. `mkdir -p <pkg>/<path relative to ~>` and move the real file/folder there.
2. `stow -n -v -t ~ <pkg>` (dry run), then `stow -t ~ <pkg>`.
3. Remove a package's links with `stow -D -t ~ <pkg>`.

## Rules
- Never commit secrets: tokens, `gh/hosts.yml`, `.npmrc`, `.pgpass`, `.env`, SSH keys,
  cloud credentials. Check new files before committing; the repo is public.
- Runtime state written into stowed folders (plugins, caches, history) goes in `.gitignore`.
- Run `stow` from the repo root with `-t ~`.
