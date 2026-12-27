# ReVim: installs the Vim plugins of @BASE@/ on Windows
#
#   irm @BASE@/install.ps1 | iex
#   & ([scriptblock]::Create((irm @BASE@/install.ps1))) vim-spacefind vim-tuner
#
# What it does:
#   1. looks for your plugin manager and your vimrc;
#   2. asks which manager to use, and what to keep;
#   3. downloads everything to a temporary folder; until that is done, nothing
#      of yours changes;
#   4. saves what it is about to change in vim-backup-DATE, then installs.
# It never deletes your files, and does not need administrator rights.
#
# Plain ASCII, Windows PowerShell 5.1 or later.

& {
[CmdletBinding(PositionalBinding = $false)]
param(
  [Parameter(Position = 0, ValueFromRemainingArguments = $true)][string[]]$Plugin,
  [ValidateSet('', 'pathogen', 'plug', 'vundle', 'minpac', 'dein', 'native')][string]$Manager = '',
  [ValidateSet('', 'keep', 'config', 'all')][string]$Mode = '',
  [ValidateSet('', 'en', 'fr')][string]$Lang = '',
  [switch]$Yes
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$Owner = '@OWNER@'
$All = '@PLUGINS@' -split ' '
$Source = if ($env:REVIM_SOURCE) { $env:REVIM_SOURCE } else { "https://github.com/$Owner" }   # for the tests
if (-not $Lang) { $Lang = if ((Get-UICulture).Name -like 'fr*') { 'fr' } else { 'en' } }
function T($en, $fr) { if ($Lang -eq 'fr') { $fr } else { $en } }
function Say($en, $fr) { Write-Host (T $en $fr) }
function Fail($en, $fr) { throw ('ReVim: ' + (T $en $fr)) }

$Want = @($Plugin | Where-Object { $_ })
foreach ($p in $Want) { if ($All -notcontains $p) { Fail "no ReVim plugin is called $p" "aucun plugin ReVim ne s'appelle $p" } }
if (-not $Want) { $Want = $All }

# ---- the picture: a column, ivy that climbs it, a butterfly --------------------

$H = 10
$Show = $false
if (-not [Console]::IsOutputRedirected) { try { $Show = [Console]::WindowWidth -ge 64 -and [Console]::WindowHeight -ge 14 } catch { } }
function Scene([int]$Built, [int]$Pct, [int]$Tick, [string[]]$Text) {
  $vine = [math]::Floor($Pct * 6 / 100); if ($Pct -gt 0 -and $vine -eq 0) { $vine = 1 }
  $fx = $Tick % 52; if ($fx -gt 26) { $fx = 52 - $fx }
  $wing = @('}i{', ')i(', ' i ')[$Tick % 3]; $fy = [math]::Floor($Tick / 4) % 2
  $ivy = @{ 7 = '&%~', 1; 6 = '~%&', 6; 5 = '~%&', 9; 4 = '&%~', 8; 3 = '&%~', 3; 2 = '~%&', 6 }
  for ($r = 0; $r -lt $H; $r++) {
    $stone = switch ($r) { 0 { ' .============. ' } 1 { ' (@)________(@) ' } 8 { '   [________]   ' } 9 { ' [____________] ' } default { '    |:|:|:||    ' } }
    if ($r -lt $H - $Built) { $stone = ' ' * 16 }
    if ($r -ge 2 -and $r -le 7 -and (8 - $r) -le $vine -and $Built -eq $H) {
      $leaf, $at = $ivy[$r]
      Write-Host $stone.Substring(0, $at) -NoNewline -ForegroundColor White
      Write-Host $leaf -NoNewline -ForegroundColor Green
      Write-Host $stone.Substring($at + 3) -NoNewline -ForegroundColor White
    } else { Write-Host $stone -NoNewline -ForegroundColor White }
    if ($r -eq $fy -and $Built -eq $H) { Write-Host ((' ' * (3 + $fx) + $wing).PadRight(44)) -ForegroundColor Yellow }
    else { $x = if ($r -ge 2 -and $r - 2 -lt $Text.Count) { $Text[$r - 2] } else { '' }; Write-Host ('   ' + $x).PadRight(44) }
  }
}
function Up { [Console]::SetCursorPosition(0, [math]::Max(0, [Console]::CursorTop - $H)) }
$Title = '', 'R e V i m', (T 'New life for Vim, even old versions' 'Un second souffle pour Vim, meme ancien')
Write-Host ''
if ($Show) {
  for ($i = 1; $i -le $H; $i++) { Scene $i 0 0 $Title; Up; Start-Sleep -Milliseconds 40 }
  for ($i = 0; $i -lt 14; $i++) { Scene $H 0 $i $Title; Up; Start-Sleep -Milliseconds 60 }
  Scene $H 0 14 $Title
} else { Write-Host ('ReVim - ' + $Title[2]) }
Write-Host ''

# ---- what is there ---------------------------------------------------------------

$Home_ = if ($env:REVIM_HOME) { $env:REVIM_HOME } elseif ($env:HOME) { $env:HOME } else { $env:USERPROFILE }
if (-not $Home_ -or -not (Test-Path -LiteralPath $Home_)) { Fail 'no home folder' 'pas de dossier personnel' }
function In([string]$p) { Join-Path $Home_ $p }

$Vim = (Get-Command vim -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $Vim) {
  $places = @("$env:ProgramFiles\Vim", "${env:ProgramFiles(x86)}\Vim", "$env:LOCALAPPDATA\Programs\Vim") | Where-Object { $_ -notlike '\*' -and (Test-Path $_) }
  $Vim = $places | ForEach-Object { Get-ChildItem $_ -Recurse -Filter vim.exe -ErrorAction SilentlyContinue } | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
$Ver = 900
if ($Vim) {
  $v = (& $Vim --version | Out-String)
  if ($v -match 'IMproved (\d+)\.(\d+)') { $Ver = [int]$Matches[1] * 100 + [int]$Matches[2] }
  if ($Ver -lt 800) { Fail 'ReVim needs Vim 8.0 or later' 'ReVim demande Vim 8.0 ou plus' }
} else { Say 'Vim was not found: the plugins will be there when you install it (8.0 or later).' "Vim est introuvable : les plugins seront prets quand vous l'installerez (8.0 ou plus)." }

$VimDir = In 'vimfiles'
if (-not (Test-Path -LiteralPath $VimDir) -and (Test-Path -LiteralPath (In '.vim'))) {
  # Vim on Windows reads vimfiles, not .vim, unless the vimrc says so.
  Say 'You have a .vim folder: Vim on Windows reads vimfiles, which ReVim will use.' "Vous avez un dossier .vim : sous Windows, Vim lit vimfiles, que ReVim utilisera."
}
$VimRc = @((In '_vimrc'), (In '.vimrc'), (Join-Path $VimDir 'vimrc')) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
$HadRc = [bool]$VimRc
if (-not $VimRc) { $VimRc = In '_vimrc' }
# Latin-1 keeps every byte of the vimrc as it is, whatever its encoding.
$Raw = [Text.Encoding]::GetEncoding(28591)
$Old = @(); $Eol = "`n"    # understood by every Vim, on Windows too
if ($HadRc) {
  $t = [IO.File]::ReadAllText($VimRc, $Raw); if ($t -match "`r`n") { $Eol = "`r`n" }
  $Old = @(($t -replace "`r`n", "`n").TrimEnd("`n") -split "`n")
}
function Code($lines) { @($lines | Where-Object { $_ -notmatch '^\s*"' }) }
function Has($lines, [string]$re) { [bool](@(Code $lines) -match $re) }

$Found = ''
if (Has $Old 'plug#begin') { $Found = 'plug' } elseif (Has $Old 'vundle#(begin|rc)') { $Found = 'vundle' }
elseif (Has $Old 'minpac#init') { $Found = 'minpac' } elseif (Has $Old 'dein#begin') { $Found = 'dein' }
elseif (Has $Old 'pathogen#') { $Found = 'pathogen' }
elseif (Test-Path (Join-Path $VimDir 'autoload/plug.vim')) { $Found = 'plug' }
elseif (Test-Path (Join-Path $VimDir 'autoload/pathogen.vim')) { $Found = 'pathogen' }
elseif (Test-Path (Join-Path $VimDir 'pack/*/start/*')) { $Found = 'native' }
$Names = @{ pathogen = 'Pathogen'; plug = 'vim-plug'; vundle = 'Vundle'; minpac = 'minpac'; dein = 'dein.vim'; native = (T 'Vim packages, without a manager' 'Paquets de Vim, sans gestionnaire') }

function Choose([int]$max) {
  while ($true) {
    $a = Read-Host ((T 'Your choice' 'Votre choix') + ' [1]')
    if (-not $a) { return 1 }
    if ($a -match '^\d+$' -and [int]$a -ge 1 -and [int]$a -le $max) { return [int]$a }
  }
}
$List = @(@($Found, 'pathogen', 'plug', 'vundle', 'minpac', 'dein', 'native') | Where-Object { $_ } | Select-Object -Unique |
  Where-Object { $_ -eq $Found -or -not ($_ -eq 'dein' -and $Ver -lt 900) })
if ($Found) { Say "Plugin manager found: $($Names[$Found])" "Gestionnaire de plugins detecte : $($Names[$Found])" }
else { Say 'No plugin manager found.' 'Aucun gestionnaire de plugins detecte.' }
if (-not $Manager) {
  $n = 1
  if (-not $Yes) {
    Write-Host ''; Say 'Which one should ReVim use?' 'Lequel ReVim doit-il utiliser ?'
    for ($i = 0; $i -lt $List.Count; $i++) {
      $x = ''
      if ($List[$i] -eq $Found) { $x = T ' (found)' ' (detecte)' } elseif (-not $Found -and $i -eq 0) { $x = T ' (suggested)' ' (conseille)' }
      Write-Host "  $($i + 1)) $($Names[$List[$i]])$x"
    }
    $n = Choose $List.Count
  }
  $Manager = $List[$n - 1]
}
if (-not $Mode) {
  $Mode = 'keep'
  if (-not $Yes -and ($HadRc -or (Test-Path (Join-Path $VimDir '*')))) {
    Write-Host ''; Say 'What about what you have now?' 'Que faire de ce que vous avez deja ?'
    Say '  1) Keep my plugins and my vimrc, only add ReVim' '  1) Garder mes plugins et mon vimrc, seulement ajouter ReVim'
    Say '  2) Keep my plugins, replace my vimrc' '  2) Garder mes plugins, remplacer mon vimrc'
    Say '  3) Replace my plugins and my vimrc' '  3) Remplacer mes plugins et mon vimrc'
    Say '  What is replaced goes to a backup folder, nothing is deleted.' "  Ce qui est remplace va dans un dossier de sauvegarde, rien n'est supprime."
    $Mode = @('keep', 'config', 'all')[(Choose 3) - 1]
  }
}

# ---- where plugins go ------------------------------------------------------------

$Known = $Manager -eq $Found -and $Mode -ne 'all'
function Folder([string]$re, [string]$default) {
  if ($Known) {
    $l = @(Code $Old) -match $re | Select-Object -First 1
    if ($l -match "['""]((?:~|\`$HOME|[A-Za-z]:)[\\/][^'""]*)['""]") { return ($Matches[1] -replace '^(~|\$HOME)', $Home_.Replace('$', '$$')).TrimEnd('/', '\') }
  }
  $default
}
$Dein = In '.cache/dein'
$Dest = switch ($Manager) {
  'pathogen' { Join-Path $VimDir 'bundle' }
  'plug' { Folder 'plug#begin' (Join-Path $VimDir 'plugged') }
  'vundle' { Folder 'vundle#(begin|rc)' (Join-Path $VimDir 'bundle') }
  'minpac' { Join-Path $VimDir 'pack/minpac/start' }
  'dein' { $Dein = Folder 'dein#begin' $Dein; Join-Path $Dein "repos/github.com/$Owner" }
  'native' { Join-Path $VimDir 'pack/revim/start' }
}
function Slash([string]$p) { $q = $p.Replace('\', '/'); $h = $Home_.Replace('\', '/').TrimEnd('/'); if ($q.StartsWith("$h/")) { '~' + $q.Substring($h.Length) } else { $q } }
function Elsewhere([string]$p) {
  if ($Mode -eq 'all') { return $false }
  foreach ($d in 'bundle', 'plugged', 'pack/*/start', 'pack/*/opt') {
    foreach ($x in @(Get-Item (Join-Path $VimDir "$d/$p") -ErrorAction SilentlyContinue)) {
      if ($x.Parent.FullName -ne [IO.Path]::GetFullPath($Dest)) { return $true }
    }
  }
  $false
}
$inside = [IO.Path]::GetFullPath($Dest).StartsWith([IO.Path]::GetFullPath($VimDir))
$Get = @(); $Use = @(); $Skip = @()
foreach ($p in $Want) {
  if (Elsewhere $p) { $Skip += $p; continue }
  $Use += $p
  if ((Test-Path -LiteralPath (Join-Path $Dest $p)) -and -not ($Mode -eq 'all' -and $inside)) { $Skip += $p } else { $Get += $p }
}

# The manager itself, when it is missing.
$Boot = $null
function Missing([string]$p) { $Mode -eq 'all' -or -not (Test-Path -LiteralPath $p) }
switch ($Manager) {
  'pathogen' { $f = Join-Path $VimDir 'autoload/pathogen.vim'; if ((Missing $f) -and -not ($Known -and $Mode -eq 'keep')) { $Boot = @{ File = $true; Url = 'https://raw.githubusercontent.com/tpope/vim-pathogen/master/autoload/pathogen.vim'; To = $f } } }
  'plug' { $f = Join-Path $VimDir 'autoload/plug.vim'; if ((Missing $f) -and -not ($Known -and $Mode -eq 'keep')) { $Boot = @{ File = $true; Url = 'https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim'; To = $f } } }
  'vundle' { $f = Join-Path $Dest 'Vundle.vim'; if (-not $Known -and (Missing $f)) { $Boot = @{ Url = 'https://github.com/VundleVim/Vundle.vim'; To = $f } } }
  'minpac' { $f = Join-Path $VimDir 'pack/minpac/opt/minpac'; if (-not $Known -and (Missing $f)) { $Boot = @{ Url = 'https://github.com/k-takata/minpac'; To = $f } } }
  'dein' { $f = Join-Path $Dein 'repos/github.com/Shougo/dein.vim'; if (-not $Known -and -not (Test-Path -LiteralPath $f)) { $Boot = @{ Url = 'https://github.com/Shougo/dein.vim'; To = $f } } }
}

# Move-Item stops half way with hidden or read-only files (.git) when a folder
# cannot simply be renamed, for example from one drive to another.
function Move-Safely([string]$from, [string]$to) {
  if (Test-Path -LiteralPath $from -PathType Leaf) { Move-Item -LiteralPath $from -Destination $to -Force; return }
  if (-not $env:REVIM_COPY) { try { [IO.Directory]::Move($from, $to); return } catch { } }
  Copy-Item -LiteralPath $from -Destination $to -Recurse -Force
  Remove-Item -LiteralPath $from -Recurse -Force
}

# ---- download, away from your files ------------------------------------------------

$Stage = Join-Path ([IO.Path]::GetTempPath()) ('revim-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $Stage | Out-Null
try {
  $Git = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($env:REVIM_NOGIT) { $Git = $null }
  function Repo([string]$url, [string]$to) {
    if ($Git) {
      $env:GIT_TERMINAL_PROMPT = '0'
      # git writes on its error stream even when all is well
      $ErrorActionPreference = 'Continue'
      & $Git.Source clone -q --depth 1 $url $to 2>&1 | Out-Null
      $ErrorActionPreference = 'Stop'
      if ($LASTEXITCODE -eq 0) { return }
      if (Test-Path -LiteralPath $to) { Remove-Item -LiteralPath $to -Recurse -Force }
    }
    Invoke-WebRequest -UseBasicParsing "$url/archive/HEAD.zip" -OutFile "$to.zip"
    Expand-Archive -LiteralPath "$to.zip" -DestinationPath "$to.d"
    Move-Item -LiteralPath (Get-ChildItem -LiteralPath "$to.d" | Select-Object -First 1).FullName -Destination $to
  }
  $todo = @(); if ($Boot) { $todo += 'manager' }; $todo += $Get
  Write-Host ''
  if ($todo.Count) {
    Say 'Downloading to a temporary folder. Nothing of yours has changed yet.' "Telechargement dans un dossier temporaire. Rien n'a encore change chez vous."
    Write-Host ''
    $done = 0; $last = @()
    foreach ($p in $todo) {
      $name = if ($p -eq 'manager') { $Names[$Manager] } else { $p }
      if ($Show) {
        $pct = [math]::Floor($done * 100 / $todo.Count); $k = [math]::Floor($pct * 24 / 100)
        Scene $H $pct ($done * 3 + 1) (@(('[' + '#' * $k + '-' * (24 - $k) + "] $pct%  $done/$($todo.Count)"), "..  $name") + @($last | Select-Object -Last 3)); Up
      }
      try {
        if ($p -ne 'manager') { Repo "$Source/$p" (Join-Path $Stage $p) }
        elseif ($Boot.File) { Invoke-WebRequest -UseBasicParsing $Boot.Url -OutFile (Join-Path $Stage 'manager') }
        else { Repo $Boot.Url (Join-Path $Stage 'manager') }
      } catch {
        if ($Show) { Scene $H $pct 0 @() }
        Fail "$name could not be downloaded. Nothing of yours has changed: check the network and start again. ($($_.Exception.Message))" "le telechargement de $name a echoue. Rien n'a change chez vous : verifiez le reseau et recommencez. ($($_.Exception.Message))"
      }
      $done++; $last += "ok  $name"
      if (-not $Show) { Write-Host "  ok  $name" }
    }
    if ($Show) { Scene $H 100 0 (@(('[' + '#' * 24 + "] 100%  $done/$done"), '') + @($last | Select-Object -Last 3)) }
    Write-Host ''
  }

  # ---- the new vimrc ---------------------------------------------------------------

  $Fresh = $Mode -ne 'keep' -or -not $HadRc
  # With "config", the part that lists your plugins is kept: without it, vim-plug,
  # Vundle, minpac and dein would not load them any more.
  function Open([string]$s) {
    if ($s -match '^\s*(if!?|function!?|augroup\s+(?!END\b))[\s(]') { if ($s -match '\|\s*endif') { return 0 }; return 1 }
    if ($s -match '^\s*(endif|endfunction|augroup\s+END)') { return -1 }
    0
  }
  $Body = @()
  if (-not $Fresh) { $Body = $Old }
  elseif ($Mode -eq 'config') {
    $re = @{ plug = 'plug#|plug\.vim|^\s*Plug\s'; vundle = 'vundle'; minpac = 'minpac'; dein = 'dein' }[$Found]
    if ($re) {
      $a = -1; $b = -1; $deep = 0; $top = 0
      for ($i = 0; $i -lt $Old.Count; $i++) {
        $d = Open $Old[$i]; if ($deep -eq 0 -and $d -gt 0) { $top = $i }; $deep = [math]::Max(0, $deep + $d)
        if ($Old[$i] -notmatch '^\s*"' -and $Old[$i] -cmatch $re.Replace('vundle', '[Vv]undle')) { if ($a -lt 0) { $a = if ($deep) { $top } else { $i } }; $b = $i }
      }
      if ($a -ge 0) {
        while ($b + 1 -lt $Old.Count -and $Old[$b + 1] -match '^\s*\\') { $b++ }
        $n = 0; for ($i = $a; $i -le $b; $i++) { $Body += $Old[$i]; $n += Open $Old[$i] }
        for ($i = $b + 1; $n -gt 0 -and $i -lt $Old.Count; $i++) { $Body += $Old[$i]; $n += Open $Old[$i] }
      }
    }
  }
  $Add = @(foreach ($p in $Use) {
    if (Has $Body ("$Owner/$p" + '[''"/.]')) { continue }
    switch ($Manager) { 'plug' { "Plug '$Owner/$p'" } 'vundle' { "Plugin '$Owner/$p'" } 'minpac' { "call minpac#add('$Owner/$p')" } 'dein' { "call dein#add('$Owner/$p')" } }
  })
  $mark = @{ plug = 'plug#end'; vundle = 'vundle#end'; dein = 'dein#end'; minpac = 'minpac#init' }[$Manager]
  $there = $mark -and (Has $Body $mark)
  $Block = @()
  if ($there) { $Block = $Add }
  elseif ($Manager -eq 'pathogen') { if (-not (Has $Body 'pathogen#')) { $Block = @('execute pathogen#infect()') } }
  elseif ($Add) {
    $d = Slash $Dest; $e = Slash $Dein
    $Block = switch ($Manager) {
      'plug' { @("call plug#begin('$d')") + $Add + 'call plug#end()' }
      'vundle' { @('filetype off', "set runtimepath+=$d/Vundle.vim", "call vundle#begin('$d')", "Plugin 'VundleVim/Vundle.vim'") + $Add + 'call vundle#end()' + 'filetype plugin indent on' }
      'minpac' { @('packadd minpac', 'call minpac#init()', "call minpac#add('k-takata/minpac', {'type': 'opt'})") + $Add }
      'dein' { @("set runtimepath+=$e/repos/github.com/Shougo/dein.vim", "call dein#begin('$e')", "call dein#add('Shougo/dein.vim')") + $Add + 'call dein#end()' }
    }
  }
  $New = $Body
  if ($Block) {
    $Block = @('" >>> revim >>> plugins added by the ReVim installer') + $Block + '" <<< revim <<<'
    if ($there) {
      $at = 0; while ($Body[$at] -match '^\s*"' -or $Body[$at] -notmatch $mark) { $at++ }
      if ($Manager -eq 'minpac') { $at++; while ($at -lt $Body.Count -and $Body[$at] -match '^\s*\\') { $at++ } }
      $New = @($Body | Select-Object -First $at) + $Block + @($Body | Select-Object -Skip $at)
    } elseif ($Body) { $New = $Block + '' + $Body } else { $New = $Block }
  }
  if ($Fresh) {
    $New = @('" Set up by ReVim: @BASE@/', '" Change the options in a menu with :Tuner, the theme with :Coolor.', 'set nocompatible', '') + $New + @('',
      'filetype plugin indent on', 'syntax enable', 'set number autoindent background=dark', 'set backspace=indent,eol,start', 'set ttimeout ttimeoutlen=50')
    if (($Use + $Skip) -contains 'vim-coolor') {
      $New += ''; if ($Manager -in 'native', 'minpac') { $New += 'packloadall' }
      $New += "let g:coolor_theme = 'tokyonight-storm'", 'silent! colorscheme coolor'
    }
  }
  $Change = $Fresh -or [bool]$Block

  # ---- backup, then install ----------------------------------------------------------

  $script:Backup = ''
  function Save([string]$p, [switch]$Copy) {
    if (-not $script:Backup) {
      $b = In ('vim-backup-' + (Get-Date -Format 'yyyy-MM-dd')); if (Test-Path -LiteralPath $b) { $b += Get-Date -Format '-HHmmss' }
      New-Item -ItemType Directory -Path $b | Out-Null; $script:Backup = $b
    }
    if ($Copy) { Copy-Item -LiteralPath $p -Destination $script:Backup } else { Move-Safely $p (Join-Path $script:Backup (Split-Path $p -Leaf)) }
  }
  if ($Mode -eq 'all') {
    if ($HadRc -and (Split-Path $VimRc) -ne $VimDir) { Save $VimRc }
    if (Test-Path -LiteralPath $VimDir) { Save $VimDir }
  } elseif ($HadRc -and $Change) { if ($Mode -eq 'config') { Save $VimRc } else { Save $VimRc -Copy } }

  New-Item -ItemType Directory -Force -Path $Dest | Out-Null
  if ($Boot) { New-Item -ItemType Directory -Force -Path (Split-Path $Boot.To) | Out-Null; Move-Safely (Join-Path $Stage 'manager') $Boot.To }
  foreach ($p in $Get) { Move-Safely (Join-Path $Stage $p) (Join-Path $Dest $p) }
  if ($Change) {
    New-Item -ItemType Directory -Force -Path (Split-Path $VimRc) | Out-Null
    [IO.File]::WriteAllText($VimRc, (($New -join $Eol) + $Eol), $Raw)
  }
  if ($Vim) {
    $ErrorActionPreference = 'Continue'
    foreach ($p in $Get) { $null | & $Vim -u NONE -N -es -c ('helptags ' + (Join-Path $Dest "$p/doc").Replace(' ', '\ ')) -c 'qa!' 2>&1 | Out-Null }
    if ($Manager -eq 'dein' -and $Get) { $null | & $Vim -N -u $VimRc -es -c 'call dein#recache_runtimepath()' -c 'qa!' 2>&1 | Out-Null }
    $ErrorActionPreference = 'Stop'
  }

  # ---- the end -------------------------------------------------------------------------

  if ($Get) { Say "Done. $($Get.Count) plugins installed in $(Slash $Dest)" "Termine. $($Get.Count) plugins installes dans $(Slash $Dest)" }
  else { Say 'Done. You already had them all.' 'Termine. Vous les aviez deja tous.' }
  if ($Skip) { Say "Already there, left alone: $Skip" "Deja presents, laisses tels quels : $Skip" }
  if ($Change) { Say "Your vimrc: $(Slash $VimRc)" "Votre vimrc : $(Slash $VimRc)" }
  if ($script:Backup) { Say "What was there before: $(Slash $script:Backup)" "Ce qu'il y avait avant : $(Slash $script:Backup)" }
  Write-Host ''
  if (($Use + $Skip) -contains 'vim-tuner') { Say 'Open Vim and type :Tuner for the options.' 'Ouvrez Vim et tapez :Tuner pour les options.' }
  else { foreach ($p in $Get) { Write-Host ('  :help ' + ($p -replace '^vim-' -replace '-')) } }
  Say 'Guides: @BASE@/' 'Guides : @BASE@/fr/'
} finally {
  if (Test-Path -LiteralPath $Stage) { Remove-Item -LiteralPath $Stage -Recurse -Force -ErrorAction SilentlyContinue }
}
} @args
