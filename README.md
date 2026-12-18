<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.png">
    <img src="docs/banner-light.png" alt="WikiThing: Offline Wikipedia for Spotify Car Thing" width="100%">
  </picture>
</p>

<table align="right" width="300">
  <tr><th colspan="2" align="center">WikiThing</th></tr>
  <tr><td colspan="2" align="center"><img src="docs/screens/reading-light.png" width="280" alt="WikiThing showing the Lighthouse article"><br><sub>Reading an article on the Car Thing</sub></td></tr>
  <tr><td><b>Articles</b></td><td>49,167</td></tr>
  <tr><td><b>Last updated</b></td><td>December 2026 (v1.0)</td></tr>
  <tr><td><b>Platform</b></td><td><a href="https://en.wikipedia.org/wiki/Car_Thing">Spotify Car Thing</a></td></tr>
</table>
<img src="docs/spacer.png" align="right" width="14" alt="">

**WikiThing** is an offline [Wikipedia](https://en.wikipedia.org/wiki/Wikipedia) reader for the [Spotify Car Thing](https://en.wikipedia.org/wiki/Car_Thing). Pressing the knob opens a random article and turning it scrolls the page. The articles are stored on the device, so it works without a network connection. Pages are text only and styled like Wikipedia.

WikiThing also has a speedrunning game called **Race**, a **search** that works with the knob, and a dark **Night Shift** mode for reading at night.

<table data-toc>
<tr><td>
<p align="center"><b>Contents</b></p>
1&nbsp;&nbsp;<a href="#features">Features</a><br>
2&nbsp;&nbsp;<a href="#controls">Controls</a><br>
3&nbsp;&nbsp;<a href="#installation">Installation</a><br>
4&nbsp;&nbsp;<a href="#how-it-works">How it works</a><br>
5&nbsp;&nbsp;<a href="#credits-and-licenses">Credits and licenses</a>
</td></tr>
</table>

## Features

### Reading

WikiThing uses [Kiwix](https://www.kiwix.org)'s **top articles** collection of English Wikipedia, which has the 50,000 most-read articles. 49,167 of them end up on the device. The full English Wikipedia has almost 7 million articles and is far too big for the Car Thing's 4 GB of storage, while the top articles take up about 720 MB. Popular articles link to each other a lot, so most links on a page go to another article that's on the device. Race depends on this.

<details>
<summary>Tables, infoboxes, references, footnotes and hidden editor notes are stripped.</summary>

- **Tables and infoboxes** are too wide for the 800 × 480 screen and would need sideways scrolling, which the knob can't do.
- **References and footnotes** point to sources you can't open offline, and they take up a lot of space.
- **Hidden editor notes** are comments in the article source meant for Wikipedia editors, such as a request not to change a spelling. Wikipedia doesn't show them to readers.

</details>

Blue links work the same as on Wikipedia. Tap one to open the article. Links to articles you've already read turn purple.

Press the knob to open a random article and turn it to scroll. The back button takes you to the previous article.

[Button 2](#controls) cycles through three text sizes, and [button 4](#controls) jumps to the next section heading.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/keys/reading-dark.png"><img src="docs/keys/reading-light.png" width="640" alt="Reading controls: knob press opens a random article, knob turn scrolls, back goes to the previous article, button 2 changes text size, button 4 jumps to the next heading"></picture></p>

### Display modes

[Button 3](#controls) switches between **Light**, **Dark** and **Night Shift**. The setting is kept after a restart.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/keys/display-dark.png"><img src="docs/keys/display-light.png" width="420" alt="Button 3 highlighted on the Car Thing"></picture></p>

**Night Shift** is a dimmer, warmer version of dark mode, meant for reading in bed. Its colours are around 1900 K, like candlelight, with no blue and lower contrast than dark mode.

| Light | Dark | Night Shift |
| :---: | :---: | :---: |
| <img src="docs/screens/reading-light.png" alt="Light mode"> | <img src="docs/screens/reading-dark.png" alt="Dark mode"> | <img src="docs/screens/night-shift.png" alt="Night Shift"> |

### Race

**Race** ([button 1](#controls)) is a [Wikipedia speedrunning game](https://en.wikipedia.org/wiki/Wikiracing). You get a start article and a target article, and try to reach the target by following links. After you pick a difficulty, WikiThing chooses a random puzzle from about 3,000 that were checked when the articles were built, so every one can be solved. A bar at the top of the screen shows the target, the time and your click count.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/keys/race-dark.png"><img src="docs/keys/race-light.png" width="420" alt="Button 1 highlighted on the Car Thing"></picture></p>

The difficulty sets how many clicks the shortest route takes.

| Difficulty | Shortest route |
| --- | --- |
| **Easy** | 2 clicks |
| **Medium** | 3 clicks |
| **Hard** | 5–6 clicks |

Start articles always have plenty of links, and target articles always have several articles linking to them. Each difficulty has its own leaderboard.

#### How to play

- Tap links to move. Back takes you to the previous article but still counts as a click.
- Your score is your time plus 5 seconds for each click over the shortest route. Lower is better.
- After the race, a recap shows your stats, the path you took with the time for each step, and the shortest route.
- Make the top 5 and you get to enter your initials.
- Search doesn't work during a race.

| Start | Racing | Recap |
| :---: | :---: | :---: |
| <img src="docs/screens/race-start.png" alt="Race start page"> | <img src="docs/screens/race-playing.png" alt="Racing, with the target bar"> | <img src="docs/screens/race-recap.png" alt="Race recap"> |
| **Your path** | **Initials** | **Leaderboards** |
| <img src="docs/screens/race-recap-path.png" alt="Your path and the shortest route"> | <img src="docs/screens/initials.png" alt="Entering initials"> | <img src="docs/screens/leaderboard.png" alt="Leaderboards"> |

### Search

[Button 5](#controls) opens **search**. There's no keyboard. You turn the knob to choose a letter and press it to add the letter, the same way you enter initials in Race. The top five matching titles are shown and update as you turn. Choose ⌫ to delete a letter or ✓ to go to the results, then turn to pick an article and press to open it.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/keys/search-dark.png"><img src="docs/keys/search-light.png" width="420" alt="Button 5 highlighted on the Car Thing"></picture></p>

## Controls

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/buttons-dark.png">
  <img src="docs/buttons-light.png" alt="The Car Thing's controls: button 1 Race, button 2 text size, button 3 display mode, button 4 next heading, button 5 search, knob to scroll or open a random article, back button for the previous article, and the touchscreen for links" width="100%">
</picture>

| Control | Reading | Race |
| --- | --- | --- |
| **Knob press** | Random article | Start, choose, play again |
| **Knob turn** | Scroll | Scroll, or move between buttons |
| **Tap a blue link** | Open it | Move to it |
| **Back (under the knob)** | Previous article | Undo a step (counts as a click) |
| **Button 1** | Open race mode | End the race |
| **Button 2** | Text size | Text size |
| **Button 3** | Light → Dark → Night Shift | Same |
| **Button 4** | Next section heading | Same |
| **Button 5** | Search | (off during races) |

Apart from tapping links, everything can be done with the knob and buttons.

## Installation

These instructions are for a Mac with [Homebrew](https://brew.sh). On Linux, install `adb` and Python 3 with your package manager and follow the rest as written.

### Requirements

- A Spotify Car Thing running community firmware that gives adb access and shows a web app from `/usr/share/qt-superbird-app/webapp` (for example the Thing Labs / DeskThing image). WikiThing was built and tested on [Thing Labs firmware](https://thingify.tools). The [Thing Labs wiki](https://github.com/thinglabsoss/wiki/wiki) explains how to flash it.
- A computer with `adb` and Python 3.
- About 3 GB of free disk space on the computer while building, and about 1 GB free on the Car Thing.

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

This takes 30 to 60 minutes and prints the final size at the end, about 720 MB for the top articles. `--budget-mb` sets a size limit. If the articles don't all fit, it keeps a random selection that does.

### 3. Build the race puzzles

```sh
python3 tools/build_game.py app/data
```

This takes about a minute and writes `titles.js` and `puzzles.js` to `app/data`, with about 1,000 puzzles for each difficulty.

### 4. Copy it to the Car Thing

Plug the Car Thing straight into the computer with a data cable, then check that there's room:

```sh
adb devices
adb shell df -h /var
```

`/var` is the large data partition, with about 1.9 GB free on a fresh device. Don't use `/var/lib`, which is a separate 240 MB partition on this firmware.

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

The first command backs up the original app to your desktop. Copying takes a couple of minutes.

### Boot screen (optional)

The Car Thing shows a picture at power-on, before WikiThing loads. `boot-logo/` can replace it with "WikiThing", white on black.

> [!WARNING]
> This writes to the Car Thing's boot logo area. If the write is interrupted, for example by unplugging the cable, the Car Thing may not start until it's reflashed. The installer checks the data before and after writing and restores the old picture if anything doesn't match. Keep your backup.

```sh
cd boot-logo
pip3 install pillow numpy fonttools brotli
adb shell 'dd if=/dev/logo of=/tmp/logo.img bs=1M' && adb pull /tmp/logo.img logo-original.img
python3 make_logo.py logo-original.img        # also writes logo-preview.png
sh install-logo.sh                            # then, after "OK: written and verified": adb reboot
```

`sh install-logo.sh restore` puts your original picture back. The logo images aren't in this repository because the logo area also holds the manufacturer's own pictures, so they're made from your device's backup.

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

## How it works

- **Articles.** [Kiwix](https://www.kiwix.org) packs Wikipedia into ZIM files. `build_corpus.py` reads one with `libzim`, cuts each article down to simple HTML, compresses it and saves it in `.js` files of 100 articles each. The Car Thing's browser is Chromium 69 opening pages from `file://`, where `fetch()` can't read local files, so the article files are loaded with `<script>` tags. [fflate](https://github.com/101arrowz/fflate) decompresses each article when you open it.
- **Race.** `build_game.py` builds a map of every link (about 3.6 million) and uses SciPy to find the shortest route between articles. Only puzzles with a known shortest route are kept.
- **Input.** On the device, the knob sends `wheel` events, pressing it sends `Enter`, the back button sends `Escape`, buttons 1 to 4 send `1` to `4` and button 5 sends `m`. A computer's mouse wheel and keyboard do the same, so `app/index.html` also runs in a desktop browser once the data is built.

## Credits and licenses

- WikiThing's code is released under the [MIT License](LICENSE).
- Article text comes from [Wikipedia](https://www.wikipedia.org) via [Kiwix](https://www.kiwix.org) and is available under the [Creative Commons Attribution-ShareAlike 4.0 License](https://creativecommons.org/licenses/by-sa/4.0/). Article data isn't included in this repository.
- Linux Libertine by Philipp H. Poll and Lato by Łukasz Dziedzic, both under the [SIL Open Font License](app/fonts/). fflate by Arjun Barrett, [MIT](app/fflate-LICENSE.txt).

WikiThing is an independent project. It isn't affiliated with or endorsed by the Wikimedia Foundation or Spotify. Wikipedia is a trademark of the Wikimedia Foundation.
