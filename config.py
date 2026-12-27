"""The address of the site. Everything else follows from these two lines:
links, canonical addresses, sitemap, install commands and CNAME.

To use your own domain later, for example revim.example.com:
    DOMAIN = "revim.example.com"
then build and publish again.
"""
DOMAIN = ""                                  # empty: the address of GitHub Pages
GITHUB_PAGES = "https://alexiisgrd.github.io/revim"

BASE_URL = f"https://{DOMAIN}" if DOMAIN else GITHUB_PAGES
OWNER = "Alexiisgrd"
