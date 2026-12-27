# vim-bar-tender

[English](README.md) | Français

**Le curseur est une barre verticale**, pas un bloc sur le caractère. Pour tous
les Vim depuis 8.0.

![demo](assets/demo.gif)

- **Dans tous les modes**, comme dans la plupart des éditeurs, ou seulement dans
  ceux que vous choisissez.
- **Votre terminal retrouve son curseur** quand Vim quitte ou lance une commande.
- **Rien à régler**, aucune touche prise.
- **Prudent** : rien n'est envoyé aux consoles qui ne savent pas le faire.
- **Dans gvim aussi.**
- **Marche avec [vim-tuner](https://github.com/Alexiisgrd/vim-tuner)** : les
  options se changent dans `:Tuner`, et le curseur change aussitôt. Il n'est pas
  nécessaire.
- Testé sur Vim 8.0.0000 et sur Vim 9.

## Captures d'écran

| Avant | Après |
| --- | --- |
| ![bloc](assets/block.png) | ![barre](assets/bar.png) |

Les options dans vim-tuner :

![tuner](assets/tuner.png)

## Installation

Le dépôt suit l'organisation habituelle des plugins : toutes les méthodes
conviennent.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-bar-tender.git
```

Lancez ensuite `:Helptags` une fois pour créer les index de l'aide.

### Paquets natifs de Vim 8

Aucun gestionnaire de plugins n'est nécessaire (voir `:help packages`) :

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

Puis `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-bar-tender'
```

Puis `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-bar-tender')
```

Puis `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-bar-tender')
```

Puis `:call dein#install()`.

### À la main

Copiez `plugin/`, `autoload/` et `doc/` dans `~/.vim/` (ou `vimfiles\` sous
Windows), puis lancez `:helptags ~/.vim/doc`.

## Utilisation

La barre est là dès le démarrage de Vim. `:BarTender` rend le curseur du
terminal, ou remet la barre.

La plupart des terminaux peuvent changer leur curseur : Terminal de macOS,
iTerm2, xterm, ceux de GNOME et KDE, kitty, Alacritty, WezTerm, Windows
Terminal, et tmux dans l'un d'eux. Les autres gardent leur bloc.

## Configuration

Les valeurs par défaut :

```vim
let g:bartender_enabled = 1
let g:bartender_normal = 'bar'      " ou 'block', 'underline'
let g:bartender_insert = 'bar'
let g:bartender_replace = 'bar'
let g:bartender_blink = 0
let g:bartender_exit = 'default'    " ou une forme, quand Vim quitte
let g:bartender_force = 0           " 1 : dans tous les terminaux
```

Pour un bloc en mode normal, et une barre seulement pour taper :

```vim
let g:bartender_normal = 'block'
```

Dans un terminal, Vim ne distingue pas le mode visuel et la ligne de commande du
mode normal : ils ont la même forme. Tout le reste est dans
`:help bartender@fr`.

## Lancer les tests

```sh
test/run.sh                 # avec le vim de votre PATH
test/run.sh /path/to/vim    # avec un autre Vim, par exemple un Vim 8.0.0000
```

## Licence

MIT, voir [LICENSE](LICENSE).
