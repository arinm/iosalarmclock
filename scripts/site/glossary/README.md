# Translating punctualalarm.com

Source: `strings/en.json`. Write `strings/<lang>.json` with the same keys in the same order.

1. Write as a native copywriter would, not word for word. A visitor must not notice it is a translation. Keep the dry,
   friendly humour where it works in the language; replace an idiom that does not carry over with a natural one.
2. Facts stay exactly the same: nothing added, nothing dropped, nothing promised that English does not say. "No alarm app
   can guarantee a ring" stays that clear.
3. App words and Apple Clock words come from `glossary/<lang>.md`, exactly as written there. For Focus, Silent mode, Lock
   Screen, Voice Memos, Files and iOS Settings use Apple's own names in the language (the App Store listing has most of them).
4. Every HTML tag of the English string must be there once, unchanged (`<b>`, `<br>`, `<a href="@guide">`, `<span ...>`);
   you may move it to where the sentence needs it. `@guide`, `@support`, `@privacy`, `@home` stay as they are.
   `&rarr;`, `&#10003;` and `&amp;` stay; `&nbsp;` is up to you.
5. Numbers stay the same number, in digits, in the language's own format (1,99 / 1.99). Exceptions where the format may
   change freely: home.top.chip, home.skip.span2 ("Aug 12"), home.features.p2 ("7h 42m"), guide.s1.p3 ("6:30").
6. Quotation marks, spaces and dashes as the language uses them (« », „ “, 「 」 ...). No straight double quotes in visible
   text. No em dash; the English " - " becomes whatever is natural there: a colon, a comma, a new sentence.
7. Search: `*.meta.title1` at most 65 characters (ja, ko, zh-hant: 38), `*.meta.description1` at most 165 (ja, ko,
   zh-hant: 90). home.meta.title1, guide.title and the FAQ questions should use the words people in that country type when
   they look for this; the listing's keywords and subtitle show them.
8. Buttons, menu items and table cells are short: home.header.*, common.*, home.compare.*, home.skip.span* and
   home.pro.h3* have about the room of the English text plus 30 %.
9. common.getapp is a button about the width of "Get the app". common.download follows Apple's App Store badge in the language.
10. suggest.* is one quiet line shown to somebody who reads another language version: "This page is also available in <this
    language>" / "Read in <this language>" / "Close", all in your language about your language.
