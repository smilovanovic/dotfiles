# dotfiles

Managed with [GNU Stow](https://www.gnu.org/software/stow/). Each top-level folder is a package that mirrors `$HOME`.

```sh
brew install stow
git clone git@github.com:smilovanovic/dotfiles.git ~/Projects/dotfiles
cd ~/Projects/dotfiles
stow -t ~ */
```

Install or remove a single package: `stow -t ~ nvim` / `stow -D -t ~ nvim`.
