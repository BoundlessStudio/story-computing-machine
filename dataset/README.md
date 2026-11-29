# The dataset of prompts

5,122 prompts from r/WritingPrompts, each with every story written to it, ranked by the votes readers gave. 43,897 stories in all.

## What is in it

```
dataset/
  index.tsv            one line per prompt: open this first
  table.jsonl.gz       every story's rank, votes, timing and measures, for scripts
  splits.tsv           which prompts are for study, for tuning and sealed (see judge/README.md)
  prompts/
    s0-040753/
      prompt.md        the prompt
      story-01.md      the story readers ranked first
      story-02.md ...  the others, in order of votes
      votes.tsv        each story's rank, votes, minutes after the first response, and length
  build.py             rebuilds the index, table and prompt folders
```

- **`index.tsv`** has a line for each prompt: its id, the prompt's own score, how many stories it drew, the votes for the top story and for the runner-up, the top story's length in words, and the prompt. It opens in a spreadsheet. The id is the folder name under `prompts/`.
- **`prompts/<id>/`** is laid out like a folder under `stories/`: `prompt.md` holds the prompt in the same form (`[WP] ...`). A story file holds the story and nothing else, so it can be read, or handed to a reader, without its votes showing. The votes are in `votes.tsv` beside it.
- **`table.jsonl.gz`** has one line of JSON per prompt with the title, original instructions from the post body, votes, timing and story measures. The table holds no story text. The index displays the title. The builder drops marked edits, removal markers and author reactions from the body.

A prompt gets, at the middle of the range, 6 stories; one in ten gets 17 or more, and the most is 86. The top story runs to 617 words at the median (280 to 1,188 for the middle eight in ten) and has 136 votes at the median.

## Where it came from

Reddit does not allow automated reading, so none of this was taken from Reddit directly. It was built from a published research collection of r/WritingPrompts posts from 2012 to 2022, `euclaise/WritingPrompts_preferences` on Hugging Face, which is offered there under an MIT licence. The collection comes in five parts. This is the first part: 53,035 posts, of which 5,122 passed the rules below. The other four should give about four times as many again (`python3 dataset/build.py --shards 0,1,2,3,4`).

A prompt was kept when it was tagged `[WP]`, scored 100 or more, drew at least three responses that are stories, and its top story has 20 votes or more with no tie for first. A response counts as a story at 150 words or more, unless it is a moderator's note, a removed post or verse. Thanks-for-the-gold edits and plugs for the writer's own page were cut off the ends, and nothing else was changed.

The stories are other people's writing, posted on Reddit by their authors.

## Two things to know about the votes

- A story posted early has longer to collect votes. `votes.tsv` gives the minutes after the first response so that this can be allowed for: a top story that was posted after the ones it beat won from behind.
- Votes are what the readers of one site liked on one day. They are the only record there is of what readers of prompts reward, and they are not a measure of quality.

## Rebuilding it

```bash
python3.11 -m pip install pyarrow==21.0.0 nltk==3.9.2
python3.11 -m nltk.downloader vader_lexicon
python3.11 dataset/build.py
```

The builder checks the source against the pinned revision and downloads the shard into `dataset/raw/` on its first run. Use `--out` to rebuild in a separate directory and `--no-text` to write only the table and index. Compare the decompressed JSONL across Python or gzip versions. The tracked table includes the VADER mood measures, calculated from its exact four-decimal compound scores. `--no-mood` builds a table without those measures. The existing `splits.tsv` fixes the historical evaluation split. [Pinned source](https://huggingface.co/datasets/euclaise/WritingPrompts_preferences/tree/44c826904b0852a6e3bc6b06c294122d230e92ff/default/train)

## What Git keeps

Git tracks the index, the table, the splits and the builder. It ignores `prompts/` (the story text, about 157 MB in 54,000 files) and `raw/`, so the stories are on this computer and are not committed.
