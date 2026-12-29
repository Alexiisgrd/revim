# vim-pilot-light

[English](README.md) | Français

**Un agent de code dans Vim, par
l'[Agent Client Protocol](https://agentclientprotocol.com) (ACP).** Vous
demandez un petit changement en quelques mots ; l'agent lit le projet et le
propose ; vous le voyez dans le mode diff de Vim et dites oui ou non. Pour
tout Vim à partir de la 8.0.

![une demande et sa réponse dans le panneau](assets/panel.png)

L'agent est n'importe quel programme qui parle ACP : OpenCode, Gemini CLI,
Claude Code (par un adaptateur), Goose, ou le vôtre, même dans un conteneur
ou une VM. Vim trouve ceux qui sont installés sur l'ordinateur, en lance un
en arrière-plan, dans le dossier du projet, et lui parle sur son entrée et
sa sortie standard.

- **Rien à régler** : `:PilotLight` trouve les agents de l'ordinateur, dit
  quand le serveur de l'un d'eux tourne (OpenCode), et `C` s'y connecte.
- **Chaque changement en mode diff** avant d'être fait : le fichier tel qu'il
  est à gauche, tel que l'agent le veut à droite. `y` oui, `a` toujours, `n`
  non.
- **Toujours un diff, même quand l'agent ne demande pas** : à la fin d'une
  demande, chaque changement qu'il a fait seul est montré en mode diff. `y`
  le garde, `n` remet le fichier comme avant.
- **On écrit dans le panneau** : une fenêtre en dessous prend votre demande ;
  `<CR>` l'envoie.
- **Un menu pour commencer** : `:PilotLight` dit ce qui est en place, ce qui
  manque et quelle touche le règle, et comment ça marche.
- **Les fichiers qu'il a changés sont relus** dans Vim. Les fichiers non
  enregistrés font l'objet d'une question avant une demande : l'agent lit le
  disque.
- **Le contexte que vous choisissez** : la sélection, le fichier, ou le
  fichier et les noms des fichiers ouverts du projet. À changer quand vous
  voulez.
- **Les options de l'agent** (modèle, mode...), telles qu'il les donne,
  changées depuis le menu.
- **Vim ne donne à l'agent aucun accès** : aucune capacité `fs` ni
  `terminal`. L'agent travaille lui-même, là où il tourne, et demande
  d'abord.
- **S'intègre à** [vim-status-quo](https://github.com/Alexiisgrd/vim-status-quo)
  (`pilot:working` dans la barre d'état) et à
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) pour les options.
  Aucun n'est nécessaire.
- **En anglais ou en français** : en français avec le mode français de
  [vim-tuner](https://github.com/Alexiisgrd/vim-tuner) (`g:tuner_french`) ou
  `g:pilotlight_french`.
- **ASCII seulement**, aux couleurs de votre thème.
- Testé sur Vim 8.0.0000 et sur Vim 9.

## Captures d'écran

| Un changement en mode diff | Le menu, avec les options de l'agent |
| --- | --- |
| ![diff](assets/diff.png) | ![menu](assets/menu-fr.png) |

| Un changement fait sans demander : garder ou annuler |
| --- |
| ![check](assets/check.png) |

## Installation

Le dépôt suit l'organisation habituelle des plugins : toutes les méthodes
conviennent.

### [Pathogen](https://github.com/tpope/vim-pathogen)

```sh
cd ~/.vim/bundle
git clone https://github.com/Alexiisgrd/vim-pilot-light.git
```

Lancez ensuite `:Helptags` une fois pour créer les index de l'aide.

### Paquets natifs de Vim 8

Aucun gestionnaire de plugins n'est nécessaire (voir `:help packages`) :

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

Puis `:PlugInstall`.

### [Vundle](https://github.com/VundleVim/Vundle.vim)

```vim
Plugin 'Alexiisgrd/vim-pilot-light'
```

Puis `:PluginInstall`.

### [minpac](https://github.com/k-takata/minpac)

```vim
call minpac#add('Alexiisgrd/vim-pilot-light')
```

Puis `:call minpac#update()`.

### [dein.vim](https://github.com/Shougo/dein.vim)

```vim
call dein#add('Alexiisgrd/vim-pilot-light')
```

Puis `:call dein#install()`.

### À la main

Copiez `plugin/`, `autoload/` et `doc/` dans `~/.vim/` (ou `vimfiles\` sous
Windows), puis lancez `:helptags ~/.vim/doc`.


## Mise en route

Rien à régler. Installez un agent qui parle ACP (et connectez-vous-y, dans
un terminal, comme le dit sa documentation), puis ouvrez `:PilotLight` : son
menu dit ce qu'il a trouvé, et `C` s'y connecte.

| Agent | Commande lancée par Vim |
| --- | --- |
| [OpenCode](https://opencode.ai) | `opencode acp` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | `gemini --experimental-acp` |
| Claude Code, par [claude-code-acp](https://github.com/zed-industries/claude-code-acp) | `claude-code-acp` |
| Codex, par [codex-acp](https://github.com/zed-industries/codex-acp) | `codex-acp` |
| [Goose](https://github.com/block/goose) | `goose acp` |
| [Qwen Code](https://github.com/QwenLM/qwen-code) | `qwen --experimental-acp` |

Ils sont cherchés dans `$PATH` et dans les dossiers où ils s'installent
(`~/.opencode/bin`, `~/.local/bin`, `/opt/homebrew/bin`...) : Vim les trouve
même s'il a été lancé sans eux dans son `$PATH`. Quand le serveur d'un agent
tourne en arrière-plan (OpenCode en a un), le menu le dit et cet agent passe
en premier. S'il y en a plusieurs, `A` choisit.

Un autre agent, ou un agent dans un conteneur ou une VM derrière un script :
sa commande dans votre vimrc, `{project}` étant le dossier du projet.

```vim
let g:pilotlight_agent = ['~/agent/sandbox.sh', 'acp', '{project}']
```

La première demande pose deux questions : le dossier du projet (le haut du
dépôt Git de votre fichier, ou le dossier courant) et le contexte. Les deux
réponses sont gardées pour les fois suivantes.

## Utilisation

**Commencez par `:PilotLight`.** Le panneau s'ouvre sur son menu : ce qui est
en place et ce qui manque (avec la touche qui le règle), ce que vous pouvez
faire, et comment ça marche. Tapez la touche d'une action, ou `<CR>` sur sa
ligne ; `?` passe du menu à la conversation et inversement.

Puis demandez : `i` dans le panneau (ou `:PilotAsk`) va dans la fenêtre en
dessous, où vous tapez la demande ; `<CR>` l'envoie, `CTRL-J` fait une
nouvelle ligne. Ou depuis n'importe quelle fenêtre :

```vim
:PilotAsk le prix d'un café est 2, pas 1
:'<,'>PilotAsk explique ces lignes
```

Le panneau s'ouvre à droite et montre la réponse au fur et à mesure ; le
curseur reste dans votre fichier. Quand l'agent veut changer un fichier, un
onglet s'ouvre en mode diff.

| Commande | |
| --- | --- |
| `:PilotAsk [demande]` | envoyer une demande (tapée sous le panneau si vide) ; avec une plage, à propos de ces lignes |
| `:PilotLight` | ouvrir ou fermer le panneau, avec son menu |
| `:PilotLight connect` | se connecter à l'agent, sans demande |
| `:PilotLight agent` | chercher les agents à nouveau ; en choisir un s'il y en a plusieurs |
| `:PilotLight option [id]` | changer une option de la session : modèle, mode... |
| `:PilotLight context [selection\|file\|project]` | ce qui part avec une demande |
| `:PilotLight project [dossier]` | changer de projet |
| `:PilotLight cancel` | arrêter la demande en cours |
| `:PilotLight restart`, `:PilotLight quit` | une nouvelle session, terminer la session |
| `:PilotLight login` | se connecter, quand l'agent le demande |
| `:PilotLight log` | les messages échangés avec l'agent (en mémoire seulement) |

Dans le panneau : `C` connexion, `i` demande, `y` oui, `a` toujours, `n` non, `d` diff, `c`
contexte suivant, `p` projet, `o` options de l'agent, `A` chercher les agents, `L`
connexion, `s` arrêter, `R` nouvelle session, `l` journal, `?` menu, `<CR>`
l'action d'une ligne (ou ouvrir son fichier), `q` fermer. Dans le diff : `y`,
`a`, `n`, et `q` pour plus tard.

Quand l'agent a changé un fichier sans demander, le diff vient à la fin de
la demande : le fichier avant à gauche, maintenant à droite. `y` garde le
changement, `n` l'annule (et la demande suivante le dit à l'agent), `a` garde
tout, `q` plus tard. Pour un fichier qui n'est pas ouvert dans Vim, le texte
d'avant vient du dernier commit Git quand l'agent écrit avant que Vim ne
l'apprenne (c'est le cas d'OpenCode) : voir `:help pilotlight-check`.

Aucune touche n'est prise. Pour en associer :

```vim
nmap <Leader>p <Plug>(pilotlight)
nmap <Leader>a <Plug>(pilotlight-ask)
xmap <Leader>a <Plug>(pilotlight-ask)
```

## Configuration

Les valeurs par défaut :

```vim
let g:pilotlight_agent = []        " la commande de l'agent : [] pour celui trouvé
let g:pilotlight_french = 0        " 1 : en français (par défaut : g:tuner_french)
let g:pilotlight_side = 'right'    " le côté du panneau : 'right' ou 'left'
let g:pilotlight_width = 60        " la largeur du panneau
let g:pilotlight_review = 1        " ouvrir le diff tout seul quand l'agent demande
let g:pilotlight_check = 1         " les changements faits sans demander : garder ou annuler
let g:pilotlight_input_height = 4  " la fenêtre où vous écrivez, sous le panneau
```

Le modèle et le mode sont des options que l'agent donne à chaque session :
`o` dans le panneau. Ses autres réglages (clés, fournisseurs, outils) sont
dans sa propre configuration.

**Sécurité** : l'agent tourne avec vos droits, là où sa commande tourne, et
travaille lui-même sur les fichiers du projet. Ce qu'il demande est montré
avant que vous répondiez, mais ce qu'il peut faire dépend de l'agent. Pour le
garder dans un endroit fermé, lancez-le dans un conteneur ou une VM, derrière
un script.

Les couleurs sont des liens vers des groupes standard (`Title`, `WarningMsg`,
`Comment`...) : votre thème décide. Tout est dans `:help pilotlight` (en
français : le fichier `doc/pilotlight.frx`).

## Limites

- Une session à la fois, pour un projet.
- Rien n'est suggéré pendant la frappe, et une session n'est pas gardée quand
  Vim quitte.
- Les images, les plans et les commandes d'un agent (`/...`) ne sont pas
  montrés.
- Neovim n'est pas pris en charge.

## Lancer les tests

```sh
test/run.sh                 # avec le vim de votre PATH
test/run.sh /chemin/vers/vim    # avec un autre Vim, par exemple un Vim 8.0.0000
```

Un faux agent (`test/fake_agent.py`, Python 3) parle ACP : pas de réseau, pas
de clé.

## Licence

MIT, voir [LICENSE](LICENSE).
