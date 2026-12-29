# vim-pilot-light

English | [French](README.fr.md)

**An agent of code in Vim, through the
[Agent Client Protocol](https://agentclientprotocol.com) (ACP).** You ask for a
small change in a few words; the agent reads the project and proposes it; you
see it in Vim's diff mode and say yes or no. For every Vim from 8.0 on.

![a request and its answer in the panel](assets/panel.png)

The agent is any program that speaks ACP: OpenCode, Gemini CLI, Claude Code
(through an adapter), Goose, or your own, even one in a container or a VM.
Vim finds the ones installed on the computer, starts one in the background,
in the folder of the project, and talks to it on its standard input and
output.

- **Nothing to set**: `:PilotLight` finds the agents of the computer, says
  when the server of one runs (OpenCode), and `C` connects to it.
- **Each change in diff mode** before it is made: the file as it is on the
  left, as the agent wants it on the right. `y` yes, `a` always, `n` no.
- **Always a diff, even when the agent does not ask**: at the end of a
  request, each change it made by itself is shown in diff mode. `y` keeps
  it, `n` puts the file back as it was.
- **Type in the panel**: a window under it takes your request; `<CR>`
  sends it.
- **A menu to start with**: `:PilotLight` tells what is in place, what is
  missing and which key sets it, and how it works.
- **The files it changed are read again** in Vim. Files you have not saved
  are asked about before a request: the agent reads the disk.
- **Context you choose**: the selection, the file, or the file and the
  names of the open files of the project. Change it at any time.
- **The options of the agent** (model, mode...), as it gives them, changed
  from the menu.
- **Vim gives the agent no access**: no `fs` nor `terminal` capability.
  The agent works by itself, where it runs, and asks first.
- **Works with** [vim-status-quo](https://github.com/Alexiisgrd/vim-status-quo)
  (`pilot:working` in the status line) and
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) for the options. None
  is needed.
- **In English or in French**: in French with the French mode of
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) (`g:tuner_french`) or
  `g:pilotlight_french`.
- **Plain ASCII**, in the colors of your color scheme.
- Tested on Vim 8.0.0000 and on Vim 9.

## Screenshots

| A change in diff mode | The menu, with the options of the agent |
| --- | --- |
| ![diff](assets/diff.png) | ![menu](assets/menu.png) |

| A change made without asking: keep or undo |
| --- |
| ![check](assets/check.png) |

## Installation

The repository follows the standard plugin layout, so any method works.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-pilot-light.git
```

Then run `:Helptags` once to build the help tags.

### Vim 8 native packages

No plugin manager needed (see `:help packages`):

```sh
mkdir -p ~/.vim/pack/plugins/start
cd ~/.vim/pack/plugins/start
git clone https://github.com/Alexiisgrd/vim-pilot-light.git
vim -u NONE -c 'helptags vim-pilot-light/doc' -c q
```

### [vim-plug](https://github.com/junegunn/vim-plug)

```vim
Plug 'Alexiisgrd/vim-pilot-light'
```

Then `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-pilot-light'
```

Then `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-pilot-light')
```

Then `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-pilot-light')
```

Then `:call dein#install()`.

### Manually

Copy `plugin/`, `autoload/` and `doc/` into `~/.vim/` (or `vimfiles\` on
Windows), then run `:helptags ~/.vim/doc`.


## Setup

Nothing to set. Install an agent that speaks ACP (and log in to it, in a
terminal, as its documentation says), then open `:PilotLight`: its menu
tells what it found, and `C` connects.

| Agent | Command started by Vim |
| --- | --- |
| [OpenCode](https://opencode.ai) | `opencode acp` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | `gemini --experimental-acp` |
| Claude Code, through [claude-code-acp](https://github.com/zed-industries/claude-code-acp) | `claude-code-acp` |
| Codex, through [codex-acp](https://github.com/zed-industries/codex-acp) | `codex-acp` |
| [Goose](https://github.com/block/goose) | `goose acp` |
| [Qwen Code](https://github.com/QwenLM/qwen-code) | `qwen --experimental-acp` |

They are looked for in `$PATH` and in the folders where they install
themselves (`~/.opencode/bin`, `~/.local/bin`, `/opt/homebrew/bin`...), so
Vim finds them even when it was started without them in its `$PATH`. When
the server of an agent runs in the background (OpenCode has one), the menu
says so and that agent comes first. With several, `A` chooses.

Another agent, or one in a container or a VM behind a script: its command
in your vimrc, `{project}` being the folder of the project.

```vim
let g:pilotlight_agent = ['~/agent/sandbox.sh', 'acp', '{project}']
```

The first request asks for the folder of the project (the top of the Git
repository of your file, or the current folder) and the context. Both
answers are kept for the next times.

## Usage

**Start with `:PilotLight`.** The panel opens on its menu: what is in place
and what is missing (with the key that sets it), what you can do, and how it
works. Press the key of an action, or `<CR>` on its line; `?` goes from the
menu to the conversation and back.

Then ask: `i` in the panel (or `:PilotAsk`) goes to the window under it,
where you type the request; `<CR>` sends it, `CTRL-J` makes a new line. Or
from any window:

```vim
:PilotAsk the price of a coffee is 2, not 1
:'<,'>PilotAsk explain these lines
```

The panel opens on the right and shows the answer as it comes; the cursor
stays in your file. When the agent wants to change a file, a tab page opens
in diff mode.

| Command | |
| --- | --- |
| `:PilotAsk [request]` | send a request (typed under the panel when empty); with a range, about these lines |
| `:PilotLight` | open or close the panel, with its menu |
| `:PilotLight connect` | connect to the agent, without a request |
| `:PilotLight agent` | look for the agents again; choose one when there are several |
| `:PilotLight option [id]` | change an option of the session: model, mode... |
| `:PilotLight context [selection\|file\|project]` | what goes with a request |
| `:PilotLight project [dir]` | change the project |
| `:PilotLight cancel` | stop the request that runs |
| `:PilotLight restart`, `:PilotLight quit` | a new session, end the session |
| `:PilotLight login` | log in, when the agent asks for it |
| `:PilotLight log` | the messages exchanged with the agent (in memory only) |

In the panel: `C` connect, `i` request, `y` yes, `a` always, `n` no, `d` diff, `c` next
context, `p` project, `o` options of the agent, `A` look for the agents, `L` log in, `s`
stop, `R` new session, `l` log, `?` menu, `<CR>` the action of a line (or
open its file), `q` close. In the diff: `y`, `a`, `n`, and `q` for later.

When the agent changed a file without asking, the diff comes at the end of
the request: the file before on the left, now on the right. `y` keeps the
change, `n` undoes it (and the next request tells the agent), `a` keeps all,
`q` later. For a file that is not open in Vim, the text before comes from
the last Git commit when the agent writes before Vim hears of it (OpenCode
does): see `:help pilotlight-check`.

No key is mapped. To map some:

```vim
nmap <Leader>p <Plug>(pilotlight)
nmap <Leader>a <Plug>(pilotlight-ask)
xmap <Leader>a <Plug>(pilotlight-ask)
```

## Configuration

The defaults:

```vim
let g:pilotlight_agent = []        " the command of the agent: [] for the one found
let g:pilotlight_french = 0        " 1: in French (default: g:tuner_french)
let g:pilotlight_side = 'right'    " the side of the panel: 'right' or 'left'
let g:pilotlight_width = 60        " the width of the panel
let g:pilotlight_review = 1        " open the diff by itself when the agent asks
let g:pilotlight_check = 1         " the changes made without asking: keep or undo
let g:pilotlight_input_height = 4  " the window where you type, under the panel
```

The model and the mode are options the agent gives with each session: `o`
in the panel. Its other settings (keys, providers, tools) are in its own
configuration.

**Security**: the agent runs with your rights, where its command runs, and
works on the files of the project by itself. What it asks is shown before
you answer, but what it may do depends on the agent. To keep it in a closed
place, run it in a container or a VM, behind a script.

The colors are links to standard groups (`Title`, `WarningMsg`, `Comment`...),
so your color scheme decides. Everything is in `:help pilotlight`.

## Limits

- One session at a time, for one project.
- Nothing is suggested while you type, and a session is not kept when Vim
  quits.
- Images, plans and the commands of an agent (`/...`) are not shown.
- Neovim is not supported.

## Running the tests

```sh
test/run.sh                 # with the vim in your PATH
test/run.sh /path/to/vim    # with another Vim, e.g. a Vim 8.0.0000 build
```

A fake agent (`test/fake_agent.py`, Python 3) speaks ACP: no network, no key.

## License

MIT, see [LICENSE](LICENSE).
