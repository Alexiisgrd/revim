# vim-bar-tender

English | [French](README.fr.md)

**The cursor is a vertical bar**, not a block on the character. For every Vim
from 8.0 on.

![demo](assets/demo.gif)

- **In all modes**, as in most editors, or only in those you choose.
- **Your terminal gets its cursor back** when Vim quits or runs a command.
- **Nothing to set**, no key taken.
- **Careful**: nothing is sent to the consoles that cannot do it.
- **In gvim too.**
- **Works with [vim-tuner](https://github.com/Alexiisgrd/vim-tuner)**: the
  options can be changed in `:Tuner`, and the cursor changes at once. It is not
  needed.
- Tested on Vim 8.0.0000 and on Vim 9.

## Screenshots

| Before | After |
| --- | --- |
| ![block](assets/block.png) | ![bar](assets/bar.png) |

The options in vim-tuner:

![tuner](assets/tuner.png)

## Installation

The repository follows the standard plugin layout, so any method works.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-bar-tender.git
```

Then run `:Helptags` once to build the help tags.

### Vim 8 native packages

No plugin manager needed (see `:help packages`):

```sh
mkdir -p ~/.vim/pack/plugins/start
cd ~/.vim/pack/plugins/start
git clone https://github.com/Alexiisgrd/vim-bar-tender.git
vim -u NONE -c 'helptags vim-bar-tender/doc' -c q
```

### [vim-plug](https://github.com/junegunn/vim-plug)

```vim
Plug 'Alexiisgrd/vim-bar-tender'
```

Then `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-bar-tender'
```

Then `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-bar-tender')
```

Then `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-bar-tender')
```

Then `:call dein#install()`.

### Manually

Copy `plugin/`, `autoload/` and `doc/` into `~/.vim/` (or `vimfiles\` on
Windows), then run `:helptags ~/.vim/doc`.

## Usage

The bar is there when Vim starts. `:BarTender` gives the cursor of the terminal
back, or the bar again.

Most terminals can change their cursor: Terminal of macOS, iTerm2, xterm, those
of GNOME and KDE, kitty, Alacritty, WezTerm, Windows Terminal, and tmux in one
of them. The others keep their block.

## Configuration

The defaults:

```vim
let g:bartender_enabled = 1
let g:bartender_normal = 'bar'      " or 'block', 'underline'
let g:bartender_insert = 'bar'
let g:bartender_replace = 'bar'
let g:bartender_blink = 0
let g:bartender_exit = 'default'    " or a shape, when Vim quits
let g:bartender_force = 0           " 1: in every terminal
```

For a block in Normal mode, and a bar only when you type:

```vim
let g:bartender_normal = 'block'
```

Vim does not tell Visual mode and the command line from Normal mode in a
terminal: they have the same shape. Everything else is in `:help bartender`.

## Running the tests

```sh
test/run.sh                 # with the vim in your PATH
test/run.sh /path/to/vim    # with another Vim, e.g. a Vim 8.0.0000 build
```

## License

MIT, see [LICENSE](LICENSE).
