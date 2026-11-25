# Shelf

Put plain-text copies (`.txt` or `.md`) of fiction you admire in this folder. Git ignores everything here except this file, so the books are never committed.

Then run:

```
python3 tools/calibrate.py shelf --source "what these books are"
```

It cuts each file into pieces of about 2,000 words, runs every count in `tools/tells.py` over each piece, and writes the average and the spread of each count to `tools/norms.json`. From then on a scene is marked only where it falls outside what these books do. Only numbers are kept. No text from the books goes into any other file, and no writer is ever shown this folder.

Until you do this, `tools/norms.json` holds the same counts for 117 samples of published American fiction from 1961. `python3 tools/calibrate.py --show` prints whichever norms are in use.

Short stories and novels both work. A dozen stories, or one novel, is enough to start. The closer the books are to what you want written, the more the counts mean.
