# WibeChat developer docs

The site at https://developer.wibechat.com.

## Editing

All the documentation is in **one file: `src/index.html`**. Edit that file, then build:

```
python3 build.py
```

The build writes the site into `docs/`: a home page and one page per `<section id="...">`
(`docs/authentication/index.html`, `docs/chat/index.html`, ...), plus the shared styles and
script in `docs/assets/`. Commit `src/` and `docs/` together.

**Never edit the generated files in `docs/` by hand**: the next build overwrites them.
`docs/llms.txt` is the one exception; it is written by hand.

The "build a chat and calling app" prompt on the Integrate with AI page is the JSON block
`#aibData` in `src/index.html`. The page script and `build.py` both read it; the build writes
it into `docs/ai/index.md`, `docs/ai/full-app-prompt.md` and `docs/llms-full.txt`.

## Preview

```
python3 -m http.server 8811 -d docs
```

Then open http://localhost:8811. (Opening the files directly does not work: pages load
`/assets/...` from the site root.)

## Publishing

A merge to `main` publishes `docs/` to the live site.

## Links

In `src/index.html`, link to another section with `href="#section-id"` and to a heading or
endpoint with `href="#its-id"`, as on a single page. The build turns these into links between
pages and stops with an error if the target does not exist. Old single-page links such as
`/#authentication` still work: the home page forwards them.
