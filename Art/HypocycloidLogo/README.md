# Hypocycloid Studio logo film

A 6-second intro, 1920 x 1080 at 60 frames a second, with sound. It starts and ends on black.

This folder is outside `Assets` on purpose: Unity does not import it. Copy into `Assets` only what a game plays or
shows.

| File | What it is |
| --- | --- |
| `HypocycloidStudio_Intro.mp4` | The film: H.264 High without B-frames, yuv420p, BT.709, AAC stereo 48 kHz |
| `HypocycloidStudio_Intro_Unity.mp4` | The same for a Unity game, with its sound 0.08 s ahead. See below |
| `HypocycloidStudio_Intro.wav` | Its sound alone, 24-bit, -16 LUFS |
| `HypocycloidStudio_EndFrame_4K.png` | The finished logo, 3840 x 2160 |
| `HypocycloidStudio_Mark_3D.png` | The mark alone on transparency, 2048 x 2048 |
| `Flat/*.svg` | Flat logos for dark and for light grounds; use `mark-small-*` under about 48 pixels |
| `Design/Design.md` | The design: the idea, the story, the look, the letters, the sound, and how to use the logo |
| `Design/*.svg`, `*.jpg` | Its sheets: figure, studies, code, storyboard, colours, letters, placing, earlier versions |
| `Design/Page/index.html` | The same design as a page to play with; open it in a browser |
| `Source/HypocycloidLogo.blend` | The Blender project: the whole set, built and keyed |
| `Source/*.py`, `lens.osl` | The scripts that build the set, the sound and the finish |

## The idea

In short; [Design.md](Design/Design.md) has all of it.

From the beginning of life to science beyond imagination, in one camera move.

It opens in warm, dim water among a few living cells, with one golden thread: two chains wound together. A light runs
along the thread; where it passes, the chains part, a pair lights between them, and gold turns to cold, exact blue.
The camera draws back to the whole strand, then swings round to look along it. The strand runs on to infinity, star
inside star, and folds flat into the mark while the name falls into line.

The figure is one piece of geometry. A wheel 2/5 the size of its ring rolls round the inside, and both ends of its
diameter draw the same five-cusped hypocycloid. Push the wheel forward as it rolls and the ends draw a double helix
with the diameters as its base pairs: DNA from the side, the mark down the axis. The 73 pairs are HYPOCYCLOID STUDIO
in ASCII, two bits a pair (A 00, C 01, G 10, T 11), and one white key.

## When things happen

| Seconds | |
| --- | --- |
| 0.00 | Up from black: one thread, a few soft cells, one of them dividing |
| 0.53 | The first pair lights and the chains begin to part |
| 2.1 - 2.3 | The strand from the side |
| 2.7 - 3.6 | Down the axis: star inside star, the letter tubes lighting, still scattered |
| 3.75 | Everything folds flat and lines up; the hit in the sound |
| 5.66 | The lights start to go out |
| 5.97 | Black |

## Making it again

Needs Blender 5.1 with an OptiX card, and a Python with numpy, scipy, opencv, torch, av and soundfile. From `Source/`:

```
blender -b --factory-startup -P shoot.py -- out=frames frames=0:360 w=1920 h=1080 spp=128 thr=0.015 skip=1
python score.py score.wav
python encode.py frames score.wav HypocycloidStudio_Intro.mp4 14
blender -b --factory-startup -P still.py -- out=end.exr frame=312
python develop.py end.exr HypocycloidStudio_EndFrame_4K.png
blender -b --factory-startup -P still.py -- out=mark.exr frame=312 w=2048 h=2048 cut=1
python cutout.py mark.exr HypocycloidStudio_Mark_3D.png
python marks.py ../Flat
python sheets.py ../Design ../HypocycloidStudio_Intro.mp4
```

All timing, the camera's path and the letters are in `film.py`; picture and sound both read it. `build.py` makes the
set, `cells.py` the life in the water, `lens.osl` is the camera's lens and `grade.py` the finish. `sheets.py` draws
the design sheets, all but `versions.jpg`, which needs the earlier films. `HypocycloidLogo.blend` is the same set, to
open and look round in; `shoot.py` writes it when given `save=HypocycloidLogo.blend`.

## In a Unity game

Use `HypocycloidStudio_Intro_Unity.mp4`. Unity is about 0.08 s late with a video's sound, and this copy makes up for
it: `python encode.py frames score.wav HypocycloidStudio_Intro_Unity.mp4 14 lead=0.08`.

Two things to know about Unity's `VideoPlayer` on Windows:

- Leave `skipOnDrop` off while the game runs at 60 frames a second or more. With it on, in a game at 120 or more, the
  player can drop every frame and stand still for seconds while the sound goes on (seen in 6000.3.14f1; it looks like
  Unity's UUM-146047, listed as mended in 6000.3.17f1). Turn it on only where the game is slower than the film, which
  would otherwise play in slow motion.
- `loopPointReached` does not always come. Take the last frame (`frameCount - 1`) as the end too.

The picture all but stands still from 3.9 s to 5.7 s: the place to let a scene load take the main thread for a moment.

## Origin

Made with Claude Code for Hypocycloid Studio. The picture, the sound and the letters are all computed by the scripts
here: no outside images, samples or fonts.
