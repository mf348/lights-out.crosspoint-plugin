# Lights Out

Ten sleep screens for [CrossPoint](https://github.com/crosspoint-reader/crosspoint-reader) e-readers, drawn in pure black and white.

![Ten sleep screens: a black cat asleep on a bookshelf, the moon, a sailboat at night, a metro line ending at Good night, a library slip stamped tomorrow, misty mountains, a cassette, a newspaper headed Reader Asleep, a contour map and a Good Night poster](docs/hero.png)

## Install

**On the reader:** turn on **Settings > Connectivity > Plugins**, open Plugin Hub, and install **Lights Out** from Community Plugins. Open it from Plugins and fetch the images you like.

**By hand:** download the zip from [Releases](https://github.com/mf348/lights-out.crosspoint-plugin/releases) and copy the `.bmp` files into a folder named `.sleep` on the SD card. This way needs no plugins.

Then, under **Settings > Display**:

1. Set **Sleep Screen** to **Custom**, or **Cover + Custom** to keep the cover while you are reading.
2. Turn **Quick Resume on Auto-Sleep** off. While it is on, the images only show when you put the reader to sleep yourself.

CrossPoint picks one at random each time it sleeps. To drop one, delete its file.

## Which readers

The images are 480x800, which fits the BOOX Picco and Xteink X4. There they show pixel for pixel, checked in the Picco simulator. On the X3 (528x792) CrossPoint scales them, which roughens the lines a little and trims the top and bottom.

There are no grays, so the Sleep Screen Cover Filter's Contrast setting leaves them as they are.

## Change them

[`tools/draw.py`](tools/draw.py) draws all ten from code, so you can move the cat or rename the train stations. It needs Python with numpy, scipy and Pillow.

## Credits

Lettering is [Noto](https://fonts.google.com/noto) (SIL Open Font License). Made with [Claude Code](https://claude.com/claude-code).

Unofficial: not made or endorsed by the CrossPoint team. [MIT](LICENSE).

Its companion, [Found Objects](https://github.com/mf348/found-objects.crosspoint-plugin), has eleven home screens.
