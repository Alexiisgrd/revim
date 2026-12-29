# ReVim

The site of [ReVim](https://alexiisgrd.github.io/revim/): 19 Vim plugins that work
from Vim 8.0, and the script that installs them.

```sh
curl -fsSL https://alexiisgrd.github.io/revim/install.sh | bash
```

On Windows, in PowerShell:

```powershell
irm https://alexiisgrd.github.io/revim/install.ps1 | iex
```

## Build

Python 3.8 or later, nothing to install:

```sh
python3 build.py --serve    # http://localhost:8000/revim/
```

| Path | |
| --- | --- |
| `config.py` | the address of the site; the place to set another domain |
| `content/plugins.py` | what the site says of each plugin, in English and French |
| `content/text.py` | the other words of the site |
| `content/scenes.py` | the small ASCII screens of the home page |
| `static/js/motion.js` | the animations, with anime.js; the pages work without it |
| `content/readme/` | a copy of the README of each plugin |
| `content/overrides/` | pictures redone for the site |
| `installer/` | the install scripts |
| `static/` | styles, script, font, logo, pictures |
| `tools/sync.py` | copies the READMEs and pictures again after a change in a plugin |
| `tools/images.py`, `tools/logo.py` | draw the sharing pictures and the logo |

## Tests

```sh
python3 tests/check_site.py --web    # links, titles, sitemap
python3 tests/test_install.py        # install.sh, in throwaway home folders
pwsh tests/test_install.ps1          # install.ps1
```

They run on Linux, macOS and Windows before each publication
(`.github/workflows/site.yml`).

## License

MIT, see [LICENSE](LICENSE). The font is Marcellus (SIL Open Font License,
`static/fonts/marcellus-OFL.txt`), the motion library
[anime.js](https://animejs.com/) (MIT, `static/js/anime-LICENSE.md`).
