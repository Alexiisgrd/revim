# vim-dent-o-matic

English | [French](README.fr.md)

**The right indentation in each file**: spaces or tabs, 2 or 4, detected when
the file is opened. And the whole file indented again with one command. For
every Vim from 8.0 on.

![demo](assets/demo.gif)

- **Each file has its style**: the plugin looks at the file and does the same.
  Your own settings stay for the files that do not tell.
- **A new file** does like its neighbors in the folder.
- **Languages that Vim does not know**: Puppet, TOML, Nix, Swift, Dart, Elixir,
  Svelte... and on Vim 8.0 also Rust, TypeScript, Terraform, Kotlin.
- **`:DentOMatic`** indents the whole file, and the cursor does not move.
- **`:DentOMatic 4`** changes the style of the file: 2 spaces, 4 spaces, tabs.
- **Careful**: it does not touch the inside of strings on several lines, and
  asks for a `!` where the indentation has a meaning (Python, YAML).
- **Works with** [vim-status-quo](https://github.com/Alexiisgrd/vim-status-quo),
  which can show `sp:2`, and
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) for the options. None of
  these plugins is needed.
- **Plain ASCII**, and no color of its own.
- Tested on Vim 8.0.0000 and on Vim 9.

## Screenshots

| Before | After `:DentOMatic` |
| --- | --- |
| ![before](assets/before.png) | ![after](assets/after.png) |

The options in vim-tuner:

![tuner](assets/tuner.png)

## Installation

The repository follows the standard plugin layout, so any method works.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-dent-o-matic.git
```

Then run `:Helptags` once to build the help tags.

### Vim 8 native packages

No plugin manager needed (see `:help packages`):

```sh
mkdir -p ~/.vim/pack/plugins/start
cd ~/.vim/pack/plugins/start
git clone https://github.com/Alexiisgrd/vim-dent-o-matic.git
vim -u NONE -c 'helptags vim-dent-o-matic/doc' -c q
```

### [vim-plug](https://github.com/junegunn/vim-plug)

```vim
Plug 'Alexiisgrd/vim-dent-o-matic'
```

Then `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-dent-o-matic'
```

Then `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-dent-o-matic')
```

Then `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-dent-o-matic')
```

Then `:call dein#install()`.

### Manually

Copy `plugin/`, `autoload/` and `doc/` into `~/.vim/` (or `vimfiles\` on
Windows), then run `:helptags ~/.vim/doc`.

Your vimrc needs this line, which many already have:

```vim
filetype plugin indent on
```

## Usage

The style is detected without asking. For the rest:

| Command | Effect |
| --- | --- |
| `:DentOMatic` | indent the whole file again, or the selected lines |
| `:DentOMatic!` | the same in Python, YAML, Markdown... |
| `:DentOMatic 2` | change the file to 2 spaces, or another number |
| `:DentOMatic tab` | change the file to tabs |
| `:DentOMatic info` | show the style of the file, and where it comes from |
| `:DentOMatic detect` | detect it again |

One `u` undoes the whole command. No key is mapped. For example:

```vim
nmap <Leader>= <Plug>(dentomatic)
xmap <Leader>= <Plug>(dentomatic)
```

## Languages

The plugin has rules for: Astro, Bicep, CUE, Dart, Dockerfile, Elixir, Fish,
GLSL, Godot shaders, GraphQL, Groovy, HCL, HLSL, JSON5, JSONC, Jsonnet, Kotlin,
Metal, Nix, PowerShell, Prisma, Protocol Buffers, Puppet, Rego, Rust, Solidity,
Svelte, Swift, Terraform, Thrift, TOML, TypeScript, Vue, WGSL, Zig.

They are only used when Vim has none. The other languages keep the rules of
Vim.

On Vim 8.0, some of these files have no type at all.
[vim-coolor](https://github.com/Alexiisgrd/vim-coolor) gives them one, and their
colors.

## Configuration

The defaults:

```vim
let g:dentomatic_enabled = 1      " detect the style of each file
let g:dentomatic_neighbors = 1    " a new file does like its neighbors
let g:dentomatic_default = ''     " or '2', '4', 'tab': when nothing is found
let g:dentomatic_rules = 1        " rules for the languages Vim does not know
let g:dentomatic_skip = []        " file types left alone
let g:dentomatic_status = 0       " 1: sp:2 or tab:8 in vim-status-quo
```

In your own status line:

```vim
set statusline=%f\ %{dentomatic#statusline()}
```

The limits and everything else are in `:help dentomatic`.

## Running the tests

```sh
test/run.sh                 # with the vim in your PATH
test/run.sh /path/to/vim    # with another Vim, e.g. a Vim 8.0.0000 build
```

## License

MIT, see [LICENSE](LICENSE).
