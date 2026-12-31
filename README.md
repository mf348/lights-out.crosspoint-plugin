# Lights Out

Ten sleep screens for [CrossPoint](https://github.com/crosspoint-reader/crosspoint-reader) e-readers, drawn in pure black and white.

![Ten sleep screens: a black cat asleep on a bookshelf, the moon, a sailboat at night, a metro line ending at Good night, a library slip stamped tomorrow, misty mountains, a cassette, a newspaper headed Reader Asleep, a contour map and a Good Night poster](docs/hero.png)

## Install

**On the reader:** turn on **Settings > Connectivity > Plugins**, open Plugin Hub, and install **Lights Out** from Community Plugins. Open it from Plugins and fetch the images you like. On an X3, pick the ones marked **(X3)**, on the second page.

**By hand:** download the zip for your reader from [Releases](https://github.com/mf348/lights-out.crosspoint-plugin/releases) (`lights-out-x3` for the X3, `lights-out` for the rest) and copy the `.bmp` files into a folder named `.sleep` on the SD card. This way needs no plugins.

Then, under **Settings > Display**:

1. Set **Sleep Screen** to **Custom**, or **Cover + Custom** to keep the cover while you are reading.
2. Turn **Quick Resume on Auto-Sleep** off. While it is on, the images only show when you put the reader to sleep yourself.

CrossPoint picks one at random each time it sleeps. To drop one, delete its file.

## Which readers

Each picture comes in two sizes, drawn separately so nothing is stretched:

- **480x800** in [`images/`](images), for the BOOX Picco and Xteink X4.
- **528x792** in [`images-x3/`](images-x3), for the Xteink X3.

Both show pixel for pixel, checked in the Picco and X3 simulators. Other readers scale them, which roughens the lines a little.

If you put the first version on an X3, delete the old files from `.sleep` (the names without `-x3`), or the reader will keep picking those too.

There are no grays, so the Sleep Screen Cover Filter's Contrast setting leaves them as they are.

## Change them

[`tools/draw.py`](tools/draw.py) draws all ten from code (add `--x3` for the X3 size), so you can move the cat or rename the train stations. It needs Python with numpy, scipy and Pillow.

## Credits

Lettering is [Noto](https://fonts.google.com/noto) (SIL Open Font License). Made with [Claude Code](https://claude.com/claude-code).

Unofficial: not made or endorsed by the CrossPoint team. [MIT](LICENSE).

Its companion, [Found Objects](https://github.com/mf348/found-objects.crosspoint-plugin), has eleven home screens.
