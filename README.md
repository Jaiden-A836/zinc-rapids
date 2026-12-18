# Zinc Rapids

Zinc Rapids is a dodging game with Frog Hop movement, Falling Rocks as hazards and Distance Ramp rules. It gets harder as you play, keeps your best score and has sound synthesized in code. Python, native desktop window (tkinter); covered by tests, no extra dependencies.

**Works on:** Linux only. **Edition:** Python, native desktop window (tkinter).

## How it plays

| Part | Choice | What it does |
| --- | --- | --- |
| Movement | Frog Hop | One hop in any direction |
| Rules | Distance Ramp | Survive as long as you can while it speeds up |
| Hazards | Falling Rocks | Rocks that rain down faster over time |
| Look | Cartoon | Round, friendly shapes with bold outlines |
| Theme | Crimson Grid | Accent colour #FF426E |

Dodge everything and last as long as you can. It keeps getting faster. The field is 15 by 16 cells. The game gets faster with every
level, your best score is saved, and a game ends when you lose or after at most 682 ticks.
Games are deterministic: the same `--seed` always plays out the same way.
All sounds and the music are synthesized by the program; no audio files are shipped.

## Play

You need [Python](https://www.python.org/downloads/) 3.9 or newer with tkinter, which is included in the
standard installers for Windows and macOS. On Linux install it with `sudo apt install python3-tk`.
Nothing else is needed. In this folder:

```bash
python3 main.py
```

A window opens. Arrow keys or W A S D to move. Hold a key to keep moving. Press `Space` to pause and `M` to mute.
Options: `--seed N` replays a game, `--no-sound` plays silently, `--smoke` runs a quick self check.

## Development

```bash
python3 -m unittest discover -s tests
python3 main.py --smoke
```

## License

MIT, see [LICENSE](LICENSE).
