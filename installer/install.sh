#!/usr/bin/env bash
# ReVim: installs the Vim plugins of @BASE@/
#
#   curl -fsSL @BASE@/install.sh | bash
#   curl -fsSL @BASE@/install.sh | bash -s -- vim-spacefind vim-tuner
#
# What it does:
#   1. looks for your plugin manager and your vimrc;
#   2. asks which manager to use, and what to keep;
#   3. downloads everything to a temporary folder; until that is done, nothing
#      of yours changes;
#   4. saves what it is about to change in ~/.vim-backup-DATE, then installs.
# It never deletes your files, and never needs sudo.
#
# Plain ASCII, Bash 3.2 or later.

revim_main() {
set -u
OWNER="@OWNER@"
ALL="@PLUGINS@"
SOURCE="${REVIM_SOURCE:-https://github.com/$OWNER}"    # for the tests
VIM_BIN="${REVIM_VIM:-vim}"
WANT="" MANAGER="" MODE="" YES=0
case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in fr*) FR=1 ;; *) FR=0 ;; esac

say() { if [ "$FR" = 1 ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }
tr2() { if [ "$FR" = 1 ]; then printf '%s' "$2"; else printf '%s' "$1"; fi; }
die() { say "Error: $1" "Erreur : $2" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --manager) MANAGER="${2:-}"; shift ;;
    --mode) MODE="${2:-}"; shift ;;
    --lang) case "${2:-}" in fr) FR=1 ;; *) FR=0 ;; esac; shift ;;
    -y|--yes) YES=1 ;;
    -h|--help)
      echo "install.sh [plugin...] [--manager pathogen|plug|vundle|minpac|dein|native]"
      echo "           [--mode keep|config|all] [--lang en|fr] [--yes]"
      exit 0 ;;
    -*) die "unknown option $1" "option inconnue $1" ;;
    *) case " $ALL " in *" $1 "*) WANT="$WANT $1" ;; *) die "no ReVim plugin is called $1" "aucun plugin ReVim ne s'appelle $1" ;; esac ;;
  esac
  shift
done
[ -n "$WANT" ] || WANT="$ALL"
case "$MANAGER" in ""|pathogen|plug|vundle|minpac|dein|native) ;; *) die "unknown manager $MANAGER" "gestionnaire inconnu $MANAGER" ;; esac
case "$MODE" in ""|keep|config|all) ;; *) die "unknown mode $MODE" "mode inconnu $MODE" ;; esac

# ---- the terminal --------------------------------------------------------------

ASK=0; if [ "$YES" = 0 ] && { : </dev/tty; } 2>/dev/null; then ASK=1; fi
SHOW=0; COLS=80
if [ -t 1 ] && [ "${TERM:-dumb}" != dumb ]; then
  COLS=$({ stty size </dev/tty | cut -d' ' -f2; } 2>/dev/null); COLS=${COLS:-80}
  [ "$COLS" -ge 64 ] && SHOW=1
fi
W="" G="" Y="" D="" N=""
if [ -t 1 ] && [ "${TERM:-dumb}" != dumb ] && [ -z "${NO_COLOR:-}" ]; then
  E=$(printf '\033'); W="${E}[1m" G="${E}[32m" Y="${E}[33m" D="${E}[2m" N="${E}[0m"
fi
nap() { sleep "$1" 2>/dev/null || sleep 1; }

STAGE=""
cleanup() {
  [ "$SHOW" = 1 ] && printf '\033[?25h'
  if [ -n "$STAGE" ]; then rm -rf "$STAGE"; fi
}
trap cleanup EXIT
trap 'echo; exit 130' INT TERM

# The picture: a column, ivy that climbs it, a butterfly.
#   scene ROWS_BUILT PERCENT TICK TEXT...    one text for each row, from the 2nd
H=10
scene() {
  local built=$1 pct=$2 tick=$3 row vine left right fx fy wing
  shift 3
  vine=$(( pct * 6 / 100 )); [ "$pct" -gt 0 ] && [ "$vine" = 0 ] && vine=1
  fx=$(( tick % 52 )); [ "$fx" -gt 26 ] && fx=$(( 52 - fx ))
  case $(( tick % 3 )) in 0) wing='}i{' ;; 1) wing=')i(' ;; *) wing=' i ' ;; esac
  fy=$(( (tick / 4) % 2 ))
  row=0
  while [ "$row" -lt "$H" ]; do
    right=""
    if [ "$row" -lt $(( H - built )) ]; then left='                '
    else case "$row" in
      0) left=" ${W}.============.${N} " ;;
      1) left=" ${W}(@)________(@)${N} " ;;
      8) left="   ${W}[________]${N}   " ;;
      9) left=" ${W}[____________]${N} " ;;
      *) if [ $(( 8 - row )) -le "$vine" ]; then
           case "$row" in
             7) left=" ${G}&%~${N}${W}|:|:|:||${N}    " ;;
             6) left="    ${W}|:${N}${G}~%&${N}${W}:||${N}    " ;;
             5) left="    ${W}|:|:|${N}${G}~%&${N}    " ;;
             4) left="    ${W}|:|:${N}${G}&%~${N}${W}|${N}    " ;;
             3) left="   ${G}&%~${N}${W}|:|:||${N}    " ;;
             2) left="    ${W}|:${N}${G}~%&${N}${W}:||${N}    " ;;
           esac
         else left="    ${W}|:|:|:||${N}    "; fi ;;
      esac; fi
    if [ "$row" = "$fy" ] && [ "$built" = "$H" ]; then right=$(printf "%${fx}s%s" '' "$Y$wing$N")
    elif [ "$row" -ge 2 ] && [ $# -gt 0 ]; then right=$1; shift; fi
    printf '\r%s   %s\033[K\n' "$left" "$right"
    row=$(( row + 1 ))
  done
}
up() { printf '\033[%dA' "$H"; }
bar() {
  local n=$(( $1 * 30 / 100 )) a b
  a=$(printf "%${n}s" '' | tr ' ' '#'); b=$(printf "%$(( 30 - n ))s" '' | tr ' ' '-')
  printf '[%s%s%s%s] %3d%%' "$G" "$a" "$N" "$b" "$1"
}

T1="${W}R e V i m${N}"
T2=$(tr2 "New life for Vim, even old versions" "Un second souffle pour Vim, meme ancien")
echo
if [ "$SHOW" = 1 ]; then
  printf '\033[?25l'
  i=1; while [ "$i" -le "$H" ]; do scene "$i" 0 0 "" "$T1" "$T2"; up; nap 0.04; i=$(( i + 1 )); done
  i=0; while [ "$i" -lt 14 ]; do scene "$H" 0 "$i" "" "$T1" "$T2"; up; nap 0.06; i=$(( i + 1 )); done
  scene "$H" 0 14 "" "$T1" "$T2"
  printf '\033[?25h'
else
  echo "ReVim - $T2"
fi
echo

# ---- what is there ---------------------------------------------------------------

[ -n "${HOME:-}" ] && [ -d "$HOME" ] || die "no home folder" "pas de dossier personnel"
command -v "$VIM_BIN" >/dev/null 2>&1 || die "Vim is not installed" "Vim n'est pas installe"
V=$("$VIM_BIN" --version 2>/dev/null </dev/null)
case "$V" in *+eval*) ;; *) die "this Vim is a small build without +eval, which plugins need. Install the full one (the package is often called vim or vim-nox)." "ce Vim est une version reduite, sans +eval, dont les plugins ont besoin. Installez la version complete (le paquet s'appelle souvent vim ou vim-nox)." ;; esac
VER=$(printf '%s\n' "$V" | sed -n '1s/^VIM - Vi IMproved \([0-9]*\)\.\([0-9]*\).*/\1 \2/p')
VER=$(set -- ${VER:-0 0}; echo $(( $1 * 100 + $2 )))
PATCH=$(printf '%s\n' "$V" | sed -n 's/^Included patches: .*[-, ]\([0-9][0-9]*\).*$/\1/p' | head -1)
[ "$VER" -ge 800 ] || die "ReVim needs Vim 8.0 or later" "ReVim demande Vim 8.0 ou plus"

VIMDIR="$HOME/.vim"; VIMRC="$HOME/.vimrc"
XDG="${XDG_CONFIG_HOME:-$HOME/.config}/vim"
if [ ! -e "$VIMRC" ]; then
  if [ -e "$VIMDIR/vimrc" ]; then VIMRC="$VIMDIR/vimrc"
  elif [ -e "$XDG/vimrc" ] && [ ! -e "$VIMDIR" ]; then VIMDIR="$XDG"; VIMRC="$XDG/vimrc"; fi
fi
tilde() { case "$1" in "$HOME"/*) printf '~%s' "${1#"$HOME"}" ;; *) printf '%s' "$1" ;; esac; }

# The vimrc without its comments.
lines() { [ -f "$1" ] && grep -v '^[[:space:]]*"' "$1"; }
has() { lines "$1" | grep -Eq "$2"; }

FOUND=""
if has "$VIMRC" 'plug#begin'; then FOUND=plug
elif has "$VIMRC" 'vundle#(begin|rc)'; then FOUND=vundle
elif has "$VIMRC" 'minpac#init'; then FOUND=minpac
elif has "$VIMRC" 'dein#begin'; then FOUND=dein
elif has "$VIMRC" 'pathogen#'; then FOUND=pathogen
elif [ -f "$VIMDIR/autoload/plug.vim" ]; then FOUND=plug
elif [ -f "$VIMDIR/autoload/pathogen.vim" ]; then FOUND=pathogen
elif ls -d "$VIMDIR"/pack/*/start/*/ >/dev/null 2>&1; then FOUND=native; fi

title() {
  case "$1" in
    pathogen) printf Pathogen ;; plug) printf vim-plug ;; vundle) printf Vundle ;;
    minpac) printf minpac ;; dein) printf dein.vim ;;
    native) tr2 "Vim packages, without a manager" "Paquets de Vim, sans gestionnaire" ;;
  esac
}

# choose DEFAULT_NUMBER COUNT: reads a number, in $REPLY
choose() {
  while :; do
    printf '%s [%s] ' "$(tr2 "Your choice" "Votre choix")" "$1"
    read -r REPLY </dev/tty || REPLY=""
    REPLY=${REPLY:-$1}
    case "$REPLY" in *[!0-9]*) ;; *) [ "$REPLY" -ge 1 ] && [ "$REPLY" -le "$2" ] && return ;; esac
  done
}

LIST=""
for m in "$FOUND" pathogen plug vundle minpac dein native; do
  [ -n "$m" ] || continue
  case " $LIST " in *" $m "*) continue ;; esac
  if [ "$m" != "$FOUND" ]; then      # these two do not work on the oldest Vim
    [ "$m" = minpac ] && [ "$VER" = 800 ] && [ "${PATCH:-0}" -lt 50 ] && continue
    [ "$m" = dein ] && [ "$VER" -lt 900 ] && continue
  fi
  LIST="$LIST $m"
done
if [ -n "$FOUND" ]; then say "Plugin manager found: $(title "$FOUND")" "Gestionnaire de plugins detecte : $(title "$FOUND")"
else say "No plugin manager found." "Aucun gestionnaire de plugins detecte."; fi
if [ -z "$MANAGER" ]; then
  if [ "$ASK" = 1 ]; then
    echo; say "${W}Which one should ReVim use?${N}" "${W}Lequel ReVim doit-il utiliser ?${N}"
    i=0
    for m in $LIST; do
      i=$(( i + 1 )); x=""
      if [ "$m" = "$FOUND" ]; then x=" $(tr2 "(found)" "(detecte)")"
      elif [ -z "$FOUND" ] && [ "$i" = 1 ]; then x=" $(tr2 "(suggested)" "(conseille)")"; fi
      echo "  $i) $(title "$m")$x"
    done
    choose 1 "$i"
    MANAGER=$(set -- $LIST; shift $(( REPLY - 1 )); echo "$1")
  else MANAGER=$(set -- $LIST; echo "$1"); fi
fi

SOMETHING=0
[ -e "$VIMRC" ] && SOMETHING=1
[ -d "$VIMDIR" ] && [ -n "$(ls -A "$VIMDIR" 2>/dev/null)" ] && SOMETHING=1
if [ -z "$MODE" ]; then
  MODE=keep
  if [ "$ASK" = 1 ] && [ "$SOMETHING" = 1 ]; then
    echo; say "${W}What about what you have now?${N}" "${W}Que faire de ce que vous avez deja ?${N}"
    say "  1) Keep my plugins and my vimrc, only add ReVim" "  1) Garder mes plugins et mon vimrc, seulement ajouter ReVim"
    say "  2) Keep my plugins, replace my vimrc" "  2) Garder mes plugins, remplacer mon vimrc"
    say "  3) Replace my plugins and my vimrc" "  3) Remplacer mes plugins et mon vimrc"
    say "${D}  What is replaced goes to a backup folder, nothing is deleted.${N}" "${D}  Ce qui est remplace va dans un dossier de sauvegarde, rien n'est supprime.${N}"
    choose 1 3
    case "$REPLY" in 2) MODE=config ;; 3) MODE=all ;; esac
  fi
fi

# ---- where plugins go ------------------------------------------------------------

# folder REGEX DEFAULT: the folder given to a function of the vimrc
folder() {
  local d
  d=$(lines "$VIMRC" | grep -E "$1" | head -1 | sed -n "s/^[^'\"]*['\"]\([~\$/][^'\"]*\)['\"].*/\1/p")
  # shellcheck disable=SC2088,SC2016
  case "$d" in
    '~/'*) d="$HOME/${d#\~/}" ;;
    '$HOME/'*) d="$HOME/${d#\$HOME/}" ;;
    *\$*) d="" ;;
  esac
  printf '%s' "${d:-$2}"
}
KNOWN=0; [ "$MANAGER" = "$FOUND" ] && [ "$MODE" != all ] && KNOWN=1
case "$MANAGER" in
  pathogen) DEST="$VIMDIR/bundle" ;;
  plug) DEST="$VIMDIR/plugged"; [ $KNOWN = 1 ] && DEST=$(folder 'plug#begin' "$DEST") ;;
  vundle) DEST="$VIMDIR/bundle"; [ $KNOWN = 1 ] && DEST=$(folder 'vundle#(begin|rc)' "$DEST") ;;
  minpac) DEST="$VIMDIR/pack/minpac/start" ;;
  dein) DEINDIR="$HOME/.cache/dein"; [ $KNOWN = 1 ] && DEINDIR=$(folder 'dein#begin' "$DEINDIR"); DEST="$DEINDIR/repos/github.com/$OWNER" ;;
  native) DEST="$VIMDIR/pack/revim/start" ;;
esac
DEST=${DEST%/}

# Another copy of a plugin, outside DEST.
elsewhere() {
  local d
  [ "$MODE" = all ] && return 1
  for d in "$VIMDIR"/bundle "$VIMDIR"/plugged "$VIMDIR"/pack/*/start "$VIMDIR"/pack/*/opt "$HOME/.cache/dein/repos/github.com/$OWNER"; do
    [ "$d" != "$DEST" ] && [ -d "$d/$1" ] && return 0
  done
  return 1
}

GET="" USE="" SKIP=""
for p in $WANT; do
  if elsewhere "$p"; then SKIP="$SKIP $p"; continue; fi
  USE="$USE $p"
  # with "all", what is in ~/.vim goes away; another folder stays
  if [ -d "$DEST/$p" ]; then case "$MODE:$DEST" in "all:$VIMDIR"/*) GET="$GET $p" ;; *) SKIP="$SKIP $p" ;; esac
  else GET="$GET $p"; fi
done

# The manager itself, when it is missing: NAME ADDRESS PLACE
BOOT="" BOOTURL="" BOOTDIR=""
need() { [ "$MODE" = all ] || [ ! -e "$1" ]; }
case "$MANAGER" in
  pathogen) f="$VIMDIR/autoload/pathogen.vim"
    if need "$f" && ! { [ $KNOWN = 1 ] && [ "$MODE" = keep ]; }; then BOOT=file BOOTURL=https://raw.githubusercontent.com/tpope/vim-pathogen/master/autoload/pathogen.vim BOOTDIR="$f"; fi ;;
  plug) f="$VIMDIR/autoload/plug.vim"
    if need "$f" && ! { [ $KNOWN = 1 ] && [ "$MODE" = keep ]; }; then BOOT=file BOOTURL=https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim BOOTDIR="$f"; fi ;;
  vundle) if [ $KNOWN = 0 ] && need "$DEST/Vundle.vim"; then BOOT=repo BOOTURL=https://github.com/VundleVim/Vundle.vim BOOTDIR="$DEST/Vundle.vim"; fi ;;
  minpac) if [ $KNOWN = 0 ] && need "$VIMDIR/pack/minpac/opt/minpac"; then BOOT=repo BOOTURL=https://github.com/k-takata/minpac BOOTDIR="$VIMDIR/pack/minpac/opt/minpac"; fi ;;
  dein) f="$DEINDIR/repos/github.com/Shougo/dein.vim"; if [ $KNOWN = 0 ] && [ ! -e "$f" ]; then BOOT=repo BOOTURL=https://github.com/Shougo/dein.vim BOOTDIR="$f"; fi ;;
esac

# ---- download, away from your files ------------------------------------------------

STAGE=$(mktemp -d "${TMPDIR:-/tmp}/revim.XXXXXX") || die "no temporary folder" "pas de dossier temporaire"
mkdir "$STAGE/get" "$STAGE/done"
GIT=0
if command -v git >/dev/null 2>&1; then
  GIT=1    # on a Mac without the developer tools, git only opens a window
  if [ "$(uname -s)" = Darwin ] && [ "$(command -v git)" = /usr/bin/git ] && ! xcode-select -p >/dev/null 2>&1; then GIT=0; fi
fi
fetch() {   # fetch ADDRESS FILE
  if command -v curl >/dev/null 2>&1; then curl -fsSL --retry 3 --retry 2 -o "$2" "$1"; else wget -qO "$2" "$1"; fi
}
repo() {    # repo ADDRESS FOLDER
  if [ $GIT = 1 ] && GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND='ssh -oBatchMode=yes' git clone -q --depth 1 "$1" "$2" </dev/null 2>"$2.log"; then return 0; fi
  rm -rf "$2"; mkdir -p "$2" && fetch "$1/archive/HEAD.tar.gz" "$2.tgz" 2>>"$2.log" && tar xzf "$2.tgz" -C "$2" --strip-components 1
}
job() {     # job NAME COMMAND...
  local n=$1; shift
  if "$@" >/dev/null 2>&1; then echo ok >"$STAGE/$n.tmp"; else echo no >"$STAGE/$n.tmp"; fi
  mv "$STAGE/$n.tmp" "$STAGE/done/$n"
}

TODO="$GET"; [ -n "$BOOT" ] && TODO="manager $TODO"
TOTAL=$(set -- $TODO; echo $#)
echo
if [ "$TOTAL" -gt 0 ]; then
  say "Downloading to a temporary folder. Nothing of yours has changed yet." "Telechargement dans un dossier temporaire. Rien n'a encore change chez vous."
  echo
  set -- $TODO; STARTED=0; COUNT=0; TICK=0; LAST1="" LAST2="" LAST3=""; SEEN=" "
  [ "$SHOW" = 1 ] && printf '\033[?25l'
  while :; do
    while [ $# -gt 0 ] && [ $(( STARTED - COUNT )) -lt 6 ]; do
      if [ "$1" = manager ]; then
        if [ $BOOT = file ]; then job manager fetch "$BOOTURL" "$STAGE/get/manager" & else job manager repo "$BOOTURL" "$STAGE/get/manager" & fi
      else job "$1" repo "$SOURCE/$1" "$STAGE/get/$1" & fi
      STARTED=$(( STARTED + 1 )); shift
    done
    for f in "$STAGE"/done/*; do
      [ -e "$f" ] || continue
      n=${f##*/}; case "$SEEN" in *" $n "*) continue ;; esac
      SEEN="$SEEN$n "; COUNT=$(( COUNT + 1 ))
      [ "$n" = manager ] && n=$(title "$MANAGER")
      LAST3=$LAST2; LAST2=$LAST1; LAST1="${G}$(cat "$f")${N}  $n"
      [ "$SHOW" = 1 ] || echo "  $(cat "$f")  $n"
    done
    if [ "$SHOW" = 1 ]; then
      scene "$H" $(( COUNT * 100 / TOTAL )) "$TICK" "$(bar $(( COUNT * 100 / TOTAL )))  $COUNT/$TOTAL" "" "$LAST1" "$D$LAST2$N" "$D$LAST3$N"
    fi
    [ "$COUNT" -ge "$TOTAL" ] && break
    [ "$SHOW" = 1 ] && up
    TICK=$(( TICK + 1 )); nap 0.08
  done
  [ "$SHOW" = 1 ] && printf '\033[?25h'
  wait
  if grep -q no "$STAGE"/done/*; then
    echo
    for f in "$STAGE"/done/*; do
      [ "$(cat "$f")" = no ] && { echo "  ${f##*/}"; tail -2 "$STAGE/get/${f##*/}.log" 2>/dev/null | sed 's/^/    /'; }
    done
    die "these downloads failed. Nothing of yours has changed: check the network and start again." "ces telechargements ont echoue. Rien n'a change chez vous : verifiez le reseau et recommencez."
  fi
  echo
fi

# ---- the new vimrc -----------------------------------------------------------------

OPEN='" >>> revim >>> plugins added by the ReVim installer'
CLOSE='" <<< revim <<<'
NEW="$STAGE/vimrc"
FRESH=0; { [ "$MODE" != keep ] || [ ! -e "$VIMRC" ]; } && FRESH=1

# With "config", the part that lists your plugins is kept: without it, vim-plug,
# Vundle, minpac and dein would not load them any more.
PART="$STAGE/part"; : >"$PART"
if [ "$MODE" = config ] && [ -f "$VIMRC" ]; then
  case "$FOUND" in
    plug) RE='plug#|plug\\.vim|^[[:space:]]*Plug[[:space:]]' ;;
    vundle) RE='[Vv]undle' ;; minpac) RE='minpac' ;; dein) RE='dein' ;; *) RE='' ;;
  esac
  [ -n "$RE" ] && awk -v re="$RE" '
    { l[NR] = $0 }
    # a line inside a function or an :if brings the whole block
    { d = open($0); if (deep == 0 && d > 0) top = NR; deep += d; if (deep < 0) deep = 0 }
    $0 !~ /^[ \t]*"/ && $0 ~ re { if (!a) a = (deep > 0) ? top : NR; b = NR }
    END {
      if (!a) exit
      while (l[b+1] ~ /^[ \t]*\\/) b++
      for (i = a; i <= b; i++) { print l[i]; n += open(l[i]) }
      for (i = b + 1; n > 0 && i <= NR; i++) { print l[i]; n += open(l[i]) }
    }
    function open(s) {
      if (s ~ /^[ \t]*(if|function!?|augroup[ \t]+[^eE])[ \t(]/ || s ~ /^[ \t]*if!/) return (s ~ /\|[ \t]*endif/) ? 0 : 1
      if (s ~ /^[ \t]*(endif|endfunction|augroup[ \t]+(END|end))/) return -1
      return 0
    }' "$VIMRC" >"$PART"
fi

BODY="$STAGE/body"
if [ $FRESH = 1 ]; then cp "$PART" "$BODY"; else cat "$VIMRC" >"$BODY"; fi

# The lines for the manager, for the plugins the vimrc does not have yet.
ADD="$STAGE/add"; : >"$ADD"
for p in $USE; do
  has "$BODY" "$OWNER/${p}['\"/.]" && continue
  case "$MANAGER" in
    plug) echo "Plug '$OWNER/$p'" ;; vundle) echo "Plugin '$OWNER/$p'" ;;
    minpac) echo "call minpac#add('$OWNER/$p')" ;; dein) echo "call dein#add('$OWNER/$p')" ;;
  esac >>"$ADD"
done
BLOCK="$STAGE/block"; : >"$BLOCK"; WHERE=""
case "$MANAGER" in
  plug) has "$BODY" 'plug#end' && WHERE='plug#end' ;;
  vundle) has "$BODY" 'vundle#end' && WHERE='vundle#end' ;;
  dein) has "$BODY" 'dein#end' && WHERE='dein#end' ;;
  minpac) has "$BODY" 'minpac#init' && WHERE='minpac#init' ;;
  pathogen) has "$BODY" 'pathogen#' && WHERE=none ;;
  native) WHERE=none ;;
esac
if [ "$WHERE" != none ] && { [ -s "$ADD" ] || [ "$MANAGER" = pathogen ]; }; then
  {
    echo "$OPEN"
    if [ -n "$WHERE" ]; then cat "$ADD"; else
      case "$MANAGER" in
        pathogen) echo "execute pathogen#infect()" ;;
        plug) echo "call plug#begin('$(tilde "$DEST")')"; cat "$ADD"; echo "call plug#end()" ;;
        vundle) echo "filetype off"; echo "set runtimepath+=$(tilde "$DEST")/Vundle.vim"; echo "call vundle#begin()"; echo "Plugin 'VundleVim/Vundle.vim'"; cat "$ADD"; echo "call vundle#end()"; echo "filetype plugin indent on" ;;
        minpac) echo "packadd minpac"; echo "call minpac#init()"; echo "call minpac#add('k-takata/minpac', {'type': 'opt'})"; cat "$ADD" ;;
        dein) echo "set runtimepath+=$(tilde "$DEINDIR")/repos/github.com/Shougo/dein.vim"; echo "call dein#begin('$(tilde "$DEINDIR")')"; echo "call dein#add('Shougo/dein.vim')"; cat "$ADD"; echo "call dein#end()" ;;
      esac
    fi
    echo "$CLOSE"
  } >"$BLOCK"
fi
place() {   # the body with the block at its place
  if [ ! -s "$BLOCK" ]; then cat "$BODY"
  elif [ -z "$WHERE" ]; then cat "$BLOCK"; [ -s "$BODY" ] && { echo; cat "$BODY"; }
  else awk -v re="$WHERE" -v block="$BLOCK" '
    function put(  s) { while ((getline s < block) > 0) print s; done = 1 }
    { hit = ($0 !~ /^[ \t]*"/ && $0 ~ re) }
    re == "minpac#init" { if (wait && $0 !~ /^[ \t]*\\/) { put(); wait = 0 } print; if (hit && !done) wait = 1; next }
    hit && !done { put() }
    { print }
    END { if (wait) put() }' "$BODY"; fi
}
if [ $FRESH = 1 ]; then
  {
    echo '" Set up by ReVim: @BASE@/'
    echo '" Change the options in a menu with :Tuner, the theme with :Coolor.'
    echo 'set nocompatible'
    echo; place; echo
    echo 'filetype plugin indent on'
    echo 'syntax enable'
    echo 'set number autoindent background=dark'
    echo 'set backspace=indent,eol,start'
    echo 'set ttimeout ttimeoutlen=50'
    if case " $USE $SKIP " in *" vim-coolor "*) true ;; *) false ;; esac; then
      echo
      case "$MANAGER" in native|minpac) echo 'packloadall' ;; esac
      echo "let g:coolor_theme = 'tokyonight-storm'"
      echo 'silent! colorscheme coolor'
    fi
  } >"$NEW"
else place >"$NEW"; fi

# ---- backup, then install --------------------------------------------------------------

BACKUP=""
backup() {   # backup mv|cp FILE
  if [ -z "$BACKUP" ]; then
    BACKUP="$HOME/.vim-backup-$(date +%Y-%m-%d)"
    [ -e "$BACKUP" ] && BACKUP="$BACKUP-$(date +%H%M%S)"
    mkdir "$BACKUP" || die "cannot write in $HOME" "impossible d'ecrire dans $HOME"
  fi
  if [ "$1" = mv ]; then mv "$2" "$BACKUP/"; else cp -pL "$2" "$BACKUP/"; fi || die "the backup of $2 failed, nothing was installed" "la sauvegarde de $2 a echoue, rien n'a ete installe"
}
CHANGE=1; [ $FRESH = 0 ] && cmp -s "$NEW" "$VIMRC" && CHANGE=0
if [ "$MODE" = all ]; then
  case "$VIMRC" in "$VIMDIR"/*) ;; *) [ -e "$VIMRC" ] && backup mv "$VIMRC" ;; esac
  [ -e "$VIMDIR" ] && backup mv "$VIMDIR"
elif [ -e "$VIMRC" ] && [ $CHANGE = 1 ]; then
  if [ "$MODE" = config ]; then backup mv "$VIMRC"; else backup cp "$VIMRC"; fi
fi

stop() { die "cannot write $1" "impossible d'ecrire $1"; }
mkdir -p "$DEST" || stop "$DEST"
if [ -n "$BOOT" ]; then mkdir -p "$(dirname "$BOOTDIR")" && mv "$STAGE/get/manager" "$BOOTDIR" || stop "$BOOTDIR"; fi
for p in $GET; do mv "$STAGE/get/$p" "$DEST/$p" || stop "$DEST/$p"; done
if [ $CHANGE = 1 ]; then mkdir -p "$(dirname "$VIMRC")"; cat "$NEW" >"$VIMRC" || stop "$VIMRC"; fi

# The help, so that :help works at once.
for p in $GET; do
  "$VIM_BIN" -u NONE -N -es -c "helptags $(printf '%s' "$DEST/$p/doc" | sed 's/ /\\ /g')" -c 'qa!' </dev/null >/dev/null 2>&1
done

# dein.vim loads its plugins from a cache, to be made again.
if [ "$MANAGER" = dein ] && [ -n "$GET" ]; then
  "$VIM_BIN" -N -u "$VIMRC" -es -c 'call dein#recache_runtimepath()' -c 'qa!' </dev/null >/dev/null 2>&1
fi

# ---- the end ------------------------------------------------------------------------------

NGET=$(set -- $GET; echo $#); NSKIP=$(set -- $SKIP; echo $#)
if [ "$NGET" -gt 0 ]; then say "${G}Done.${N} $NGET plugins installed in $(tilde "$DEST")" "${G}Termine.${N} $NGET plugins installes dans $(tilde "$DEST")"
else say "${G}Done.${N} You already had them all." "${G}Termine.${N} Vous les aviez deja tous."; fi
[ "$NSKIP" -gt 0 ] && say "Already there, left alone:$SKIP" "Deja presents, laisses tels quels :$SKIP"
[ $CHANGE = 1 ] && say "Your vimrc: $(tilde "$VIMRC")" "Votre vimrc : $(tilde "$VIMRC")"
[ -n "$BACKUP" ] && say "What was there before: $(tilde "$BACKUP")" "Ce qu'il y avait avant : $(tilde "$BACKUP")"
echo
both=0; for p in $USE $SKIP; do case "$p" in vim-tuner|vim-coolor) both=$(( both + 1 )) ;; esac; done
if [ $both = 2 ]; then say "Open Vim and type ${W}:Tuner${N} for the options, ${W}:Coolor${N} for the themes." "Ouvrez Vim et tapez ${W}:Tuner${N} pour les options, ${W}:Coolor${N} pour les themes."
else for p in $GET; do echo "  :help $(echo "${p#vim-}" | tr -d '-')"; done; fi
say "Guides: @BASE@/" "Guides : @BASE@/fr/"
echo
}

revim_main "$@"
