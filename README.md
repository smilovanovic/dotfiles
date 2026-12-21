# dotfiles

macOS dotfiles managed with [GNU Stow](https://www.gnu.org/software/stow/).

## Packages

Each top-level folder is a package whose contents mirror `$HOME`.

| Package | Links |
|---|---|
| `zsh` | `~/.zshrc`, `~/.zshenv`, `~/.zprofile`, `~/.p10k.zsh` |
| `nvim` | `~/.config/nvim` (LazyVim) |
| `tmux` | `~/.config/tmux` |
| `wezterm` | `~/.config/wezterm` |
| `rex` | `~/.config/rex` |
| `lazygit` | `~/.config/lazygit` |
| `vscode` | `~/.config/vscode` |
| `aicommit2` | `~/.aicommit2` |
| `aider` | `~/.aider.conf.yml` |

## Install

```sh
brew install stow
git clone git@github.com:smilovanovic/dotfiles.git ~/Projects/dotfiles
cd ~/Projects/dotfiles
stow -t ~ */
```

If a target already exists, Stow reports a conflict. Move the existing file away, or use
`stow --adopt` to pull it into the repo and then review `git diff`.

## Usage

- Add a config: move it into `<package>/<path relative to ~>`, then `stow -t ~ <package>`.
- Dry run: `stow -n -v -t ~ <package>`.
- Unlink a package: `stow -D -t ~ <package>`.

Runtime state written into stowed folders (tmux plugins, caches) is ignored via `.gitignore`.
No secrets in this repo: it is public.
