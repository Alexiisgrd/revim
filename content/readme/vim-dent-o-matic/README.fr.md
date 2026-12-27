# vim-dent-o-matic

[English](README.md) | Français

**La bonne indentation dans chaque fichier** : espaces ou tabulations, 2 ou 4,
détectée à l'ouverture du fichier. Et tout le fichier réindenté avec une
commande. Pour tous les Vim depuis 8.0.

![demo](assets/demo.gif)

- **Chaque fichier a son style** : le plugin regarde le fichier et fait pareil.
  Vos réglages restent pour les fichiers qui ne disent rien.
- **Un nouveau fichier** fait comme ses voisins du dossier.
- **Des langages que Vim ne connaît pas** : Puppet, TOML, Nix, Swift, Dart,
  Elixir, Svelte... et sur Vim 8.0 aussi Rust, TypeScript, Terraform, Kotlin.
- **`:DentOMatic`** réindente tout le fichier, et le curseur ne bouge pas.
- **`:DentOMatic 4`** change le style du fichier : 2 espaces, 4 espaces,
  tabulations.
- **Prudent** : il ne touche pas à l'intérieur des chaînes sur plusieurs lignes,
  et demande un `!` là où l'indentation a un sens (Python, YAML).
- **Marche avec** [vim-status-quo](https://github.com/Alexiisgrd/vim-status-quo),
  qui peut montrer `sp:2`, et
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) pour les options. Aucun
  de ces plugins n'est nécessaire.
- **ASCII simple**, et aucune couleur à lui.
- Testé sur Vim 8.0.0000 et sur Vim 9.

## Captures d'écran

| Avant | Après `:DentOMatic` |
| --- | --- |
| ![avant](assets/before.png) | ![après](assets/after.png) |

Les options dans vim-tuner :

![tuner](assets/tuner.png)

## Installation

Le dépôt suit l'organisation habituelle des plugins : toutes les méthodes
conviennent.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-dent-o-matic.git
```

Lancez ensuite `:Helptags` une fois pour créer les index de l'aide.

### Paquets natifs de Vim 8

Aucun gestionnaire de plugins n'est nécessaire (voir `:help packages`) :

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

Puis `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-dent-o-matic'
```

Puis `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-dent-o-matic')
```

Puis `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-dent-o-matic')
```

Puis `:call dein#install()`.

### À la main

Copiez `plugin/`, `autoload/` et `doc/` dans `~/.vim/` (ou `vimfiles\` sous
Windows), puis lancez `:helptags ~/.vim/doc`.

Votre vimrc a besoin de cette ligne, que beaucoup ont déjà :

```vim
filetype plugin indent on
```

## Utilisation

Le style est détecté sans rien demander. Pour le reste :

| Commande | Effet |
| --- | --- |
| `:DentOMatic` | réindenter tout le fichier, ou les lignes choisies |
| `:DentOMatic!` | pareil en Python, YAML, Markdown... |
| `:DentOMatic 2` | passer le fichier à 2 espaces, ou un autre nombre |
| `:DentOMatic tab` | passer le fichier aux tabulations |
| `:DentOMatic info` | montrer le style du fichier, et d'où il vient |
| `:DentOMatic detect` | le détecter de nouveau |

Un seul `u` annule toute la commande. Aucune touche n'est prise. Par exemple :

```vim
nmap <Leader>= <Plug>(dentomatic)
xmap <Leader>= <Plug>(dentomatic)
```

## Langages

Le plugin a des règles pour : Astro, Bicep, CUE, Dart, Dockerfile, Elixir, Fish,
GLSL, shaders Godot, GraphQL, Groovy, HCL, HLSL, JSON5, JSONC, Jsonnet, Kotlin,
Metal, Nix, PowerShell, Prisma, Protocol Buffers, Puppet, Rego, Rust, Solidity,
Svelte, Swift, Terraform, Thrift, TOML, TypeScript, Vue, WGSL, Zig.

Elles ne servent que si Vim n'en a pas. Les autres langages gardent les règles
de Vim.

Sur Vim 8.0, certains de ces fichiers n'ont aucun type.
[vim-coolor](https://github.com/Alexiisgrd/vim-coolor) leur en donne un, avec
leurs couleurs.

## Configuration

Les valeurs par défaut :

```vim
let g:dentomatic_enabled = 1      " détecter le style de chaque fichier
let g:dentomatic_neighbors = 1    " un nouveau fichier fait comme ses voisins
let g:dentomatic_default = ''     " ou '2', '4', 'tab' : si rien n'est trouvé
let g:dentomatic_rules = 1        " règles des langages que Vim ne connaît pas
let g:dentomatic_skip = []        " types de fichiers laissés tranquilles
let g:dentomatic_status = 0       " 1 : sp:2 ou tab:8 dans vim-status-quo
```

Dans votre propre barre d'état :

```vim
set statusline=%f\ %{dentomatic#statusline()}
```

Les limites et tout le reste sont dans `:help dentomatic@fr`.

## Lancer les tests

```sh
test/run.sh                 # avec le vim de votre PATH
test/run.sh /path/to/vim    # avec un autre Vim, par exemple un Vim 8.0.0000
```

## Licence

MIT, voir [LICENSE](LICENSE).
