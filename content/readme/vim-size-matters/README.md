# vim-size-matters

English | [French](README.fr.md)

**Resize the windows with the mouse**, in the terminal too: drag a status line
or the separator between two windows. For every Vim from 8.0 on.

![demo](assets/demo.gif)

- **It works where it did not**: in many terminals (Terminal.app of macOS
  among them) Vim only hears the clicks, so nothing moves when you drag. The
  plugin sets `'ttymouse'` to a mode that tells the moves, when the terminal
  can.
- **Nothing to set**, and nothing else changes: the windows of the explorer
  or of a side panel are resized as the others.
- **Careful**: a `'ttymouse'` or a `'mouse'` of yours is kept, and
  `:SizeMatters` puts everything back as it was.
- **For the other plugins**: the event `User SizeMattersResized` after a
  resize with the mouse.
- **Works with [vim-tuner](https://github.com/Alexiisgrd/vim-tuner)**: the
  options can be changed in `:Tuner`. It is not needed.
- Tested on Vim 8.0.0000 and on Vim 9.

## Screenshots

After a few drags: the explorer is narrower, the file in the middle wider,
the window at the bottom right smaller:

![resized](assets/resized.png)

`:SizeMatters info` tells what Vim uses:

![info](assets/info.png)

## Installation

The repository follows the standard plugin layout, so any method works.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-size-matters.git
```

Then run `:Helptags` once to build the help tags.

### Vim 8 native packages

No plugin manager needed (see `:help packages`):

```sh
mkdir -p ~/.vim/pack/plugins/start
cd ~/.vim/pack/plugins/start
git clone https://github.com/Alexiisgrd/vim-size-matters.git
vim -u NONE -c 'helptags vim-size-matters/doc' -c q
```

### [vim-plug](https://github.com/junegunn/vim-plug)

```vim
Plug 'Alexiisgrd/vim-size-matters'
```

Then `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-size-matters'
```

Then `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-size-matters')
```

Then `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-size-matters')
```

Then `:call dein#install()`.

### Manually

Copy `plugin/`, `autoload/` and `doc/` into `~/.vim/` (or `vimfiles\` on
Windows), then run `:helptags ~/.vim/doc`.

## Usage

With the mouse, press the button on a status line and move up or down, or on
the vertical separator `|` and move left or right. Then release it.

`:SizeMatters` turns the plugin off (the options come back as they were) or
on again; `:SizeMatters on` and `:SizeMatters off` too. `:SizeMatters info`
tells `'mouse'`, `'ttymouse'`, and why the mouse cannot resize, if it cannot.

The terminals that get `'ttymouse'` "sgr": Terminal.app, iTerm2, WezTerm,
Ghostty, kitty, Alacritty, those of GNOME and KDE, Windows Terminal, xterm,
VS Code, and tmux in one of them (with `set -g mouse on` in `~/.tmux.conf`).
GNU screen and old xterms get "xterm2". The Linux console is left alone.

## Configuration

The defaults:

```vim
let g:sizematters_enabled = 1
let g:sizematters_mouse = 1         " set 'mouse' to 'a' when it is empty
let g:sizematters_ttymouse = 'auto' " or 'sgr', 'xterm2', 'keep'
let g:sizematters_event = 1         " User SizeMattersResized after a drag
```

If dragging still does nothing in your terminal, try the other mode:

```vim
let g:sizematters_ttymouse = 'xterm2'
```

A plugin that keeps the width of its window can follow the changes:

```vim
autocmd User SizeMattersResized call myplugin#save_width()
```

Everything else is in `:help sizematters`.

## Running the tests

```sh
test/run.sh                 # with the vim in your PATH
test/run.sh /path/to/vim    # with another Vim, e.g. a Vim 8.0.0000 build
```

## License

MIT, see [LICENSE](LICENSE).
