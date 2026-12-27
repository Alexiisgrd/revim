# Tests of install.ps1, each in a home folder of its own.
#   pwsh tests/test_install.ps1       (or Windows PowerShell 5.1)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$code = [IO.File]::ReadAllText("$root/dist/install.ps1")
$plugins = [regex]::Match($code, '\$All = ''([^'']+)''').Groups[1].Value -split ' '
$bad = 0
$onWindows = $env:OS -eq 'Windows_NT'
$nl = if ($onWindows) { "`r`n" } else { "`n" }
function Check($c, $m) { if (-not $c) { throw $m } }
function Loads($h, $extra = @()) {      # starts Vim with this home: the plugins are loaded, nothing complains
  if (-not (Get-Command vim -ErrorAction SilentlyContinue)) { return }
  $rc = @("$h/_vimrc", "$h/vimfiles/vimrc") | Where-Object { Test-Path $_ } | Select-Object -First 1
  $q = (@($plugins) + $extra) | ForEach-Object { 'loaded_' + ($_ -replace '^vim-' -replace '-') }
  $s = "redir! > $h/check.txt`n" + (($q | ForEach-Object { "silent echo '$_' exists('g:$_')" }) -join "`n") + "`nsilent messages`nredir END`nqa!`n"
  [IO.File]::WriteAllText("$h/check.vim", $s.Replace('\', '/'))
  $rtp = if ($onWindows) { @() } else { @('--cmd', "set rtp^=$h/vimfiles packpath^=$h/vimfiles") }   # Vim on Unix does not read vimfiles
  $was = $env:HOME; $env:HOME = $h
  $ErrorActionPreference = 'Continue'; $null | & vim -N -u $rc @rtp -es -c "source $h/check.vim" 2>&1 | Out-Null; $ErrorActionPreference = 'Stop'
  $env:HOME = $was
  $t = [IO.File]::ReadAllText("$h/check.txt")
  foreach ($x in $q) { Check ($t -match "(?m)^$x 1\s*$") "$x is not loaded:`n$t" }
  Check ($t -notmatch '\bE\d+:') $t
}
function Test($name, [scriptblock]$body) {
  $h = Join-Path ([IO.Path]::GetTempPath()) ('revim test ' + [guid]::NewGuid().ToString('N').Substring(0, 8)).Replace(' ', '-')
  New-Item -ItemType Directory $h | Out-Null; $h = (Get-Item $h).FullName.Replace('\', '/'); $env:REVIM_HOME = $h; $t = Get-Date
  try { & $body $h; $r = 'ok' } catch { $script:bad++; $r = "FAILED $($_.Exception.Message)`n$($_.ScriptStackTrace)" }
  Write-Output ('{0,-18} {1,5:n1}s  {2}' -f $name, ((Get-Date) - $t).TotalSeconds, $r)
  Remove-Item $h -Recurse -Force -ErrorAction SilentlyContinue
}
$install = [scriptblock]::Create($code)
function Put($f, $t) { New-Item -ItemType Directory -Force (Split-Path $f) | Out-Null; [IO.File]::WriteAllText($f, $t) }

$managers = 'pathogen', 'plug', 'vundle', 'minpac', 'native'
$only = $args
foreach ($m in $managers) { if ($only -and $only -notcontains $m) { continue }
  Test "fresh $m" { param($h) & $install -Manager $m -Yes -Lang en 6>$null; Loads $h; Check (-not (Test-Path "$h/vim-backup*")) 'a backup of nothing' } }
if ($only -and $only -notcontains 'rest') { exit $bad }
Test 'one plugin' { param($h) & $install vim-tick-talk -Yes 6>$null; Check ((Get-ChildItem "$h/vimfiles/bundle").Count -eq 1) 'more than one' }
Test 'keep plug' { param($h)
  Put "$h/vimfiles/plugged/foo/plugin/foo.vim" "let g:loaded_foo = 1`n"
  Put "$h/_vimrc" "call plug#begin('~/vimfiles/plugged')${nl}Plug 'x/foo'${nl}call plug#end()${nl}`" caf$([char]0xe9)${nl}set tabstop=3${nl}"; $b = [IO.File]::ReadAllBytes("$h/_vimrc")
  Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim -OutFile (New-Item -Force "$h/vimfiles/autoload/plug.vim").FullName
  & $install -Yes 6>$null; Loads $h 'foo'; $t = [IO.File]::ReadAllText("$h/_vimrc")
  Check ($t.IndexOf('>>> revim') -gt $t.IndexOf('x/foo') -and $t.IndexOf('>>> revim') -lt $t.IndexOf('plug#end')) 'block misplaced'
  Check ($t -match "caf$([char]0xe9)" -and $t -match 'tabstop=3') 'vimrc damaged'
  Check (-not (Compare-Object $b ([IO.File]::ReadAllBytes((Get-Item "$h/vim-backup*/_vimrc").FullName)))) 'backup differs'
  & $install -Yes 6>$null; Check ([IO.File]::ReadAllText("$h/_vimrc") -ceq $t) 'changed by a second run'
  & $install -Yes -Mode config 6>$null; $t = [IO.File]::ReadAllText("$h/_vimrc"); Check ($t -match 'x/foo' -and $t -notmatch 'tabstop') 'config'; Loads $h 'foo' }
Test 'replace all' { param($h)
  Put "$h/vimfiles/bundle/foo/plugin/foo.vim" "let g:loaded_foo = 1`n"; Put "$h/_vimrc" "execute pathogen#infect()`n"
  & $install -Yes -Mode all 6>$null; Loads $h; Check (-not (Test-Path "$h/vimfiles/bundle/foo")) 'foo is still there'; Check (Test-Path "$h/vim-backup*/vimfiles/bundle/foo") 'foo is lost' }
Test 'copy, not rename' { param($h) $env:REVIM_COPY = '1'
  Put "$h/vimfiles/bundle/foo/.git/x" "x"; Put "$h/vimfiles/bundle/foo/plugin/foo.vim" "let g:loaded_foo = 1`n"; Put "$h/_vimrc" "execute pathogen#infect()`n"
  if ($onWindows) { $g = Get-Item -Force "$h/vimfiles/bundle/foo/.git"; $g.Attributes = 'Hidden, Directory'; (Get-Item "$h/vimfiles/bundle/foo/.git/x").IsReadOnly = $true }
  try { & $install -Yes -Mode all 6>$null } finally { $env:REVIM_COPY = '' }
  Loads $h; Check (Test-Path "$h/vim-backup*/vimfiles/bundle/foo/.git/x") 'foo is lost'; Check (-not (Test-Path "$h/vimfiles/bundle/foo")) 'foo is still there' }
if ($onWindows -and (Test-Path 'D:\')) {
  Test 'another drive' { param($h) $d = 'D:\revim-home'; New-Item -ItemType Directory $d | Out-Null; $env:REVIM_HOME = $d
    try { & $install -Yes 6>$null; Check ((Get-ChildItem "$d/vimfiles/bundle").Count -eq $plugins.Count) 'plugins missing'; Loads $d } finally { Remove-Item $d -Recurse -Force } }
}
Test 'failed download' { param($h)
  Put "$h/_vimrc" "set tabstop=3`n"; $was = $env:REVIM_SOURCE; $env:REVIM_SOURCE = 'http://localhost:9/nowhere'; $failed = $false
  try { & $install -Yes -Mode all 6>$null } catch { $failed = $true } finally { $env:REVIM_SOURCE = $was }
  Check $failed 'no error'; Check ((Get-ChildItem $h -Force).Count -eq 1 -and [IO.File]::ReadAllText("$h/_vimrc") -eq "set tabstop=3`n") 'something changed' }
Test 'without git' { param($h) $was = $env:REVIM_SOURCE; $env:REVIM_SOURCE = ''; $env:REVIM_NOGIT = '1'; try { & $install vim-tuner -Yes 6>$null } finally { $env:REVIM_NOGIT = ''; $env:REVIM_SOURCE = $was }
  Check (Test-Path "$h/vimfiles/bundle/vim-tuner/plugin") 'not there' }
Test 'unknown plugin' { param($h) $failed = $false; try { & $install vim-nope -Yes 6>$null } catch { $failed = $true }; Check $failed 'no error' }
Test 'piped to iex' { param($h) if ($onWindows) { & $install -Yes 6>$null } else { $code -replace '\} @args\s*$', '} -Yes' | Invoke-Expression 6>$null }; Check ((Get-ChildItem "$h/vimfiles/bundle").Count -eq $plugins.Count) 'plugins missing' }
if ($bad) { Write-Output "$bad failed" }; exit $bad
