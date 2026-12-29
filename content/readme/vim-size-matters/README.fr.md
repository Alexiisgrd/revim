# vim-size-matters

[Anglais](README.md) | Français

**Changer la taille des fenêtres à la souris**, aussi dans le terminal : faites
glisser une ligne d'état ou le séparateur entre deux fenêtres. Pour tous les
Vim depuis la 8.0.

![démo](assets/demo.gif)

- **Ça marche là où ça ne marchait pas** : dans beaucoup de terminaux
  (Terminal.app de macOS parmi eux), Vim n'entend que les clics, donc rien ne
  bouge quand on fait glisser. Le plugin règle `'ttymouse'` sur un mode qui
  transmet les mouvements, quand le terminal le peut.
- **Rien à régler**, et rien d'autre ne change : les fenêtres de
  l'explorateur ou d'un panneau latéral changent de taille comme les autres.
- **Prudent** : votre `'ttymouse'` ou votre `'mouse'` est gardé, et
  `:SizeMatters` remet tout comme avant.
- **Pour les autres plugins** : l'événement `User SizeMattersResized` après un
  changement de taille à la souris.
- **Marche avec [vim-tuner](https://github.com/Alexiisgrd/vim-tuner)** : les
  options se changent dans `:Tuner`. Il n'est pas nécessaire.
- Testé sur Vim 8.0.0000 et sur Vim 9.

## Captures d'écran

Après quelques glissements : l'explorateur est plus étroit, le fichier du
milieu plus large, la fenêtre en bas à droite plus petite :

![redimensionné](assets/resized.png)

`:SizeMatters info` dit ce que Vim utilise :

![info](assets/info.png)

## Installation

Le dépôt suit l'organisation habituelle des plugins : toutes les méthodes
conviennent.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-size-matters.git
```

Lancez ensuite `:Helptags` une fois pour créer les index de l'aide.

### Paquets natifs de Vim 8

Aucun gestionnaire de plugins n'est nécessaire (voir `:help packages`) :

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

Puis `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-size-matters'
```

Puis `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-size-matters')
```

Puis `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-size-matters')
```

Puis `:call dein#install()`.

### À la main

Copiez `plugin/`, `autoload/` et `doc/` dans `~/.vim/` (ou `vimfiles\` sous
Windows), puis lancez `:helptags ~/.vim/doc`.

## Utilisation

À la souris, appuyez sur une ligne d'état et montez ou descendez, ou sur le
séparateur vertical `|` et allez à gauche ou à droite. Puis relâchez.

`:SizeMatters` désactive le plugin (les options reviennent comme avant) ou le
réactive ; `:SizeMatters on` et `:SizeMatters off` aussi. `:SizeMatters info`
dit `'mouse'`, `'ttymouse'`, et pourquoi la souris ne peut pas changer la
taille, si elle ne le peut pas.

Les terminaux qui reçoivent `'ttymouse'` « sgr » : Terminal.app, iTerm2,
WezTerm, Ghostty, kitty, Alacritty, ceux de GNOME et de KDE, Windows
Terminal, xterm, VS Code, et tmux dans l'un d'eux (avec `set -g mouse on`
dans `~/.tmux.conf`). GNU screen et les vieux xterm reçoivent « xterm2 ». La
console Linux n'est pas touchée.

## Configuration

Les valeurs par défaut :

```vim
let g:sizematters_enabled = 1
let g:sizematters_mouse = 1         " mettre 'mouse' à 'a' quand elle est vide
let g:sizematters_ttymouse = 'auto' " ou 'sgr', 'xterm2', 'keep'
let g:sizematters_event = 1         " User SizeMattersResized après un glissement
```

Si le glissement ne fait toujours rien dans votre terminal, essayez l'autre
mode :

```vim
let g:sizematters_ttymouse = 'xterm2'
```

Un plugin qui garde la largeur de sa fenêtre peut suivre les changements :

```vim
autocmd User SizeMattersResized call monplugin#save_width()
```

Tout le reste est dans `:help sizematters`, en français avec
`:help sizematters@fr`.

## Lancer les tests

```sh
test/run.sh                 # avec le vim de votre PATH
test/run.sh /path/to/vim    # avec un autre Vim, par exemple un Vim 8.0.0000
```

## Licence

MIT, voir [LICENSE](LICENSE).
