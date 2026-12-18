<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.png">
    <img src="docs/banner-light.png" alt="WikiThing: Offline Wikipedia for Spotify Car Thing" width="100%">
  </picture>
</p>

<table align="right" width="300">
  <tr><th colspan="2" align="center">WikiThing</th></tr>
  <tr><td colspan="2" align="center"><img src="docs/screens/reading-light.png" width="280" alt="WikiThing showing the Lighthouse article"><br><sub>Reading an article on the Car Thing</sub></td></tr>
  <tr><td><b>Developer</b></td><td>annikaras</td></tr>
  <tr><td><b>Initial release</b></td><td>v1.0, December 2026</td></tr>
  <tr><td><b>Platform</b></td><td><a href="https://en.wikipedia.org/wiki/Car_Thing">Spotify Car Thing</a> (community firmware with adb)</td></tr>
  <tr><td><b>Written in</b></td><td>JavaScript, Python</td></tr>
  <tr><td><b>Articles</b></td><td>49,167 (English Wikipedia's top articles)</td></tr>
  <tr><td><b>Size</b></td><td>about 720 MB on the device</td></tr>
  <tr><td><b>License</b></td><td>MIT</td></tr>
</table>
<img src="docs/spacer.png" align="right" width="28" height="470" alt="">

**WikiThing** is an offline, text-only Wikipedia reader for the [Spotify Car Thing](https://en.wikipedia.org/wiki/Car_Thing). Pressing the knob opens a random article, and turning it scrolls the page. It has no images, no ads and no network connection: tens of thousands of articles live on the device itself, laid out in Wikipedia's own style for the Car Thing's 4-inch, 800 × 480 screen.

Beyond reading, WikiThing includes **Race**, a Wikipedia speedrunning game in which the player gets from one article to another using only the links inside them; a knob-driven **search**; and three display modes, including a warm, dim **Night Shift** for reading in bed.

### Contents

1. [Features](#features)
2. [Controls](#controls)
3. [Requirements](#requirements)
4. [Installation](#installation)
5. [Boot screen (optional)](#boot-screen-optional)
6. [How it works](#how-it-works)
7. [Credits and licenses](#credits-and-licenses)

<br clear="right">

## Features

### Reading

WikiThing carries English Wikipedia's **top articles**: Kiwix's selection of the 50,000 most-read articles, of which 49,167 make it onto the device. The full English Wikipedia has nearly 7 million articles and wouldn't come close to fitting in the Car Thing's 4 GB of storage. The top articles fit in about 720 MB, and they're the ones people actually look up, from countries and scientists to films and sports teams. Because popular articles tend to link to each other, most links on a page lead to another article on the device, which is also what makes Race possible.

Tables, infoboxes, references, footnotes and hidden editor notes are stripped, leaving clean prose:

- **Tables and infoboxes** are built for wide screens. On an 800 × 480 display they would need sideways scrolling, and the knob only scrolls up and down.
- **References and footnotes** point to books, papers and websites that can't be opened offline, and they would take up a large share of the storage.
- **Hidden editor notes** are messages left in the source for Wikipedia's editors (for example, asking them not to change a spelling). Wikipedia never shows them to readers, so WikiThing doesn't either.

Blue links work the same as on Wikipedia: tap one to open that article, and links to articles you've already read turn purple. Where Wikipedia would show a red link to a missing page, WikiThing shows plain text instead, so a link that looks clickable always leads somewhere.

Button 4 jumps to the next section heading, and button 2 cycles through three text sizes.

### Display modes

Button 3 cycles **Light → Dark → Night Shift**, and the Car Thing remembers the choice after a restart.

**Night Shift** is dark mode made candle-coloured (about 1900 K): every colour has its blue channel removed, the background is near black, and text sits at roughly 4.5–6 : 1 contrast, readable but far less glaring than dark mode's 15 : 1. Research on phone night modes found that overall brightness matters more for sleep than colour alone, so Night Shift is also much darker overall. (It can't turn down the Car Thing's backlight itself.)

| Light | Dark | Night Shift |
| :---: | :---: | :---: |
| <img src="docs/screens/reading-light.png" alt="Light mode"> | <img src="docs/screens/reading-dark.png" alt="Dark mode"> | <img src="docs/screens/night-shift.png" alt="Night Shift"> |

### Race

Race (button 1) is a Wikipedia speedrunning game. Pick Easy, Medium or Hard and WikiThing draws a random start and target that are guaranteed to be connected, from about 3,000 puzzles checked when the articles are built. A bar at the top shows the target, a timer and your clicks.

- Tap links to move. Back undoes a step, but still counts as a click.
- **Score** = time + 5 seconds for every click beyond the shortest possible route. Lower is better.
- The recap shows your statistics, your full path with a split for every step, and the shortest route for comparison.
- Each difficulty has a top-5 leaderboard. A top-5 finish asks for three initials, arcade style.
- Search is switched off during a race.

| Start | Racing | Recap |
| :---: | :---: | :---: |
| <img src="docs/screens/race-start.png" alt="Race start page"> | <img src="docs/screens/race-playing.png" alt="Racing, with the target bar"> | <img src="docs/screens/race-recap.png" alt="Race recap"> |
| **Your path** | **Initials** | **Leaderboards** |
| <img src="docs/screens/race-recap-path.png" alt="Your path and the shortest route"> | <img src="docs/screens/initials.png" alt="Entering initials"> | <img src="docs/screens/leaderboard.png" alt="Leaderboards"> |

### Search

The fifth top button opens search. There's no keyboard: as with initials, you turn the knob to choose a letter and press to add it. The five best title matches update as you turn, including the letter you're hovering on. ⌫ and ✓ sit on the same wheel, just before A, to delete a letter or jump to the results. In the results, turn to pick and press to open; turning past the last result reaches **Keep typing**.

<p align="center"><img src="docs/screens/search.png" width="420" alt="Search, typing LIG"></p>

## Controls

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/buttons-dark.png">
  <img src="docs/buttons-light.png" alt="The Car Thing's controls: button 1 Race, button 2 text size, button 3 display mode, button 4 next heading, fifth button search, knob to scroll or open a random article, back button for the previous article, and the touchscreen for links" width="100%">
</picture>

| Control | Reading | Race |
| --- | --- | --- |
| Knob press | Random article | Start, choose, play again |
| Knob turn | Scroll | Scroll, or move between buttons |
| Tap a blue link | Open it | Move to it |
| Back (under the knob) | Previous article | Undo a step (counts as a click) |
| Button 1 | Open race mode | End the race |
| Button 2 | Text size | Text size |
| Button 3 | Light → Dark → Night Shift | Same |
| Button 4 | Next section heading | Same |
| Fifth top button | Search | (off during races) |

Everything except following links can be done without the touchscreen: menus, buttons, initials, leaderboards and search all work with the knob and buttons.

## Requirements

- A **Spotify Car Thing** running community firmware that gives **adb** access and shows a web app from `/usr/share/qt-superbird-app/webapp` (for example the Thing Labs / DeskThing image). WikiThing was built and tested on Thing Labs firmware.
- A computer with `adb` and Python 3 (instructions below are for a Mac with [Homebrew](https://brew.sh)).
- About 3 GB of free disk space on the computer while building, and about 1 GB free on the Car Thing.

## Installation

### 1. Download

```sh
git clone https://github.com/annikaras/wikithing.git
cd wikithing
brew install android-platform-tools
pip3 install libzim beautifulsoup4 lxml scipy numpy
```

Then download `wikipedia_en_top_nopic_<date>.zim` (about 2.6 GB) from [Kiwix](https://download.kiwix.org/zim/wikipedia/). It holds English Wikipedia's 50,000 most-read articles without images.

### 2. Build the articles

```sh
python3 tools/build_corpus.py ~/Downloads/wikipedia_en_top_nopic_2026-09.zim app/data --budget-mb 1600
```

This takes 30–60 minutes. It keeps headings, paragraphs, lists, quotes and links between included articles, drops everything else, compresses each article and prints the final size (about 720 MB for the top articles). `--budget-mb` caps the size; if everything doesn't fit, it keeps a random set that does.

### 3. Build the race puzzles

```sh
python3 tools/build_game.py app/data
```

This takes about a minute. It maps every link and writes `titles.js` and `puzzles.js` into `app/data`: about 1,000 verified puzzles each for Easy (2 clicks apart), Medium (3) and Hard (5–6).

### 4. Copy it to the Car Thing

Plug the Car Thing straight into the computer with a data cable, then check that there's room:

```sh
adb devices
adb shell df -h /var
```

`/var` is the large data partition (about 1.9 GB free on a fresh device). Don't use `/var/lib`: on this firmware it's a separate 240 MB partition.

```sh
adb pull /usr/share/qt-superbird-app/webapp ~/Desktop/carthing-webapp-backup
adb shell mkdir -p /var/wikithing
adb push app/. /var/wikithing/
adb shell mount -o remount,rw /
adb shell mv /usr/share/qt-superbird-app/webapp /usr/share/qt-superbird-app/webapp.original
adb shell ln -s /var/wikithing /usr/share/qt-superbird-app/webapp
adb shell 'rm -rf /var/cache/chrome_storage/Default/Cache /var/cache/chrome_storage/Default/"Code Cache"'
adb shell sync
adb reboot
```

The first command backs up the original web app. The push copies about 500 files and takes a couple of minutes.

### Updating

After pulling a new version, push only the app files and clear the browser cache:

```sh
adb push app/index.html app/game.js app/search.js /var/wikithing/
adb shell 'rm -rf /var/cache/chrome_storage/Default/Cache /var/cache/chrome_storage/Default/"Code Cache"'
adb reboot
```

### Uninstalling

```sh
adb shell mount -o remount,rw /
adb shell rm /usr/share/qt-superbird-app/webapp
adb shell mv /usr/share/qt-superbird-app/webapp.original /usr/share/qt-superbird-app/webapp
adb shell rm -rf /var/wikithing
adb reboot
```

## Boot screen (optional)

The Car Thing shows a picture at power-on, before WikiThing loads. `boot-logo/` can replace it with "WikiThing" in Linux Libertine, white on black.

> [!WARNING]
> This writes to the Car Thing's boot logo area. If the write is interrupted (by unplugging or the computer sleeping) the Car Thing may not start until it's reflashed. The installer checks everything before and after writing and puts the previous picture back on its own if the check fails. Keep your backup.

```sh
cd boot-logo
pip3 install pillow numpy fonttools brotli
adb shell 'dd if=/dev/logo of=/tmp/logo.img bs=1M' && adb pull /tmp/logo.img logo-original.img
python3 make_logo.py logo-original.img        # also writes logo-preview.png
sh install-logo.sh                            # then, after "OK: written and verified": adb reboot
```

`sh install-logo.sh restore` puts your original picture back. The logo images aren't part of this repository: they're built from your own device's backup, because the logo area also holds the manufacturer's other pictures.

## How it works

- **Articles.** [Kiwix](https://www.kiwix.org) packs Wikipedia into ZIM files. `build_corpus.py` reads one with `libzim`, cleans each article to minimal HTML, compresses it with raw deflate and stores it base64-encoded in small `.js` shard files of 100 articles. The Car Thing's browser is Chromium 69 loading pages from `file://`, which can't `fetch()` local files, so shards are loaded with `<script>` tags instead. [fflate](https://github.com/101arrowz/fflate) decompresses one article at a time.
- **Race.** `build_game.py` builds the link graph (about 3.6 million links), runs breadth-first searches with SciPy, and keeps puzzles with a known shortest route.
- **Search** scans all titles on every knob step, keeping only the shortest few matches per group so single letters stay fast.
- **Input.** The knob sends `wheel` events, the knob press `Enter`, the back button `Escape`, the top buttons `1`–`4` and the fifth top button `m`. In a desktop browser, the mouse wheel and keyboard do the same, so `app/index.html` can be tried on a computer with some built data.

## Credits and licenses

- WikiThing's code is released under the [MIT License](LICENSE).
- Article text comes from [Wikipedia](https://www.wikipedia.org) via [Kiwix](https://www.kiwix.org) and is available under the [Creative Commons Attribution-ShareAlike 4.0 License](https://creativecommons.org/licenses/by-sa/4.0/). No article data is included in this repository; you build it yourself.
- Linux Libertine by Philipp H. Poll and Lato by Łukasz Dziedzic, both under the [SIL Open Font License](app/fonts/). fflate by Arjun Barrett, [MIT](app/fflate-LICENSE.txt).

WikiThing is an independent project. It isn't affiliated with or endorsed by the Wikimedia Foundation or Spotify. Wikipedia is a trademark of the Wikimedia Foundation.
