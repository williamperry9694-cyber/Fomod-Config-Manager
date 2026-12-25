# Translating the plugin

> On GitHub now, and on Nexus with the next upload. If you want to start, ask first, so you get the newest texts.

A translation is **one text file**. You don't change any code, and you don't need to know any.

## Start

1. Go to the plugin's `lang` folder: `plugins/fomod_config_manager/lang`.
2. Copy `_template.json` and name the copy after your language: `ru.json`, `de.json`, `pt_BR.json`. It's the code Mod Organizer uses.
3. At the top, fill in the name of the language (as its own speakers write it) and your name. Both are shown in the Settings tab.
4. Fill in the translations: the English is on the left, yours goes between the empty quotes on the right.

```json
"Close": "Закрыть",
"Reinstall mod": "",
```

**You don't have to do everything at once.** What's empty is shown in English, so you can send it in parts. The file is in parts too, with the most-seen ones first: the installer, then the main window.

To see it, restart Mod Organizer. The plugin follows Mod Organizer's language, or pick one under **Settings → Language**.

## Three rules

**1. Keep what's in {braces} as it is.** The plugin fills it in. You can move it, because every language has its own word order.

```json
"In {mod}, not in {where}": "Не в {where}, а в {mod}"
```

**2. Keep the `<tags>`, and the spaces and `\n` at the start and end.** `<b>` is bold, and `\n` is a new line. Some texts are glued to the one before, which is what a space at the start is for.

**3. Leave out bits of English grammar.** `{s}`, `{es}`, `{y}` and `{end}` are only English word endings: "file" + "s". Drop them.

## Numbers

Many languages have more than two forms. Give them by name, and the plugin picks the right one for the number:

```json
"{n} file{s}": {"one": "{n} файл", "few": "{n} файла", "many": "{n} файлов"}
```

| Name | Russian, Ukrainian | German, Spanish… | Chinese, Japanese, Korean |
|---|---|---|---|
| `one` | 1, 21, 31 | 1 | |
| `few` | 2, 3, 4, 22 | | |
| `many` | 0, 5, 11, 12 | | |
| `other` | | everything else | every number |

It goes by the first whole number in the text. If there are two and it should be the other one, add its name: `"by": "total"`.

## Check it

With Python installed, in the project's folder:

```
python3 tools/languages/check_language.py ru
```

It lists every text with a missing `{value}`, a broken tag or a lost space. A mistake can't break the plugin: that text is shown in English.

## When the plugin changes

`python3 tools/languages/make_template.py ru` adds the new texts to your file, empty. Your translations stay. Texts that aren't used any more move to `old` at the end.

## What stays English

- **Reports to GitHub**, so they can be read. They're turned back into English by themselves.
- **The activity log** (Storage tab) and the crash log, for the same reason.
- **The names of mods and their options**: those come from the mods.
- **"Contains FOMOD" and "Contains File Edited"** in Mod Organizer's filter list.

## In the code

| Part | What it does |
|---|---|
| `lang.py` | Finds the language, reads the file, and gives the text: `tr('Close')` |
| `lang/_template.json` | Every text of the plugin. Made from the code, so don't edit it by hand |
| `tools/languages/make_template.py` | Makes the template, and brings a translation up to date |
| `tools/languages/check_language.py` | Looks for mistakes in a translation |
| `tools/languages/make_test_language.py` | Makes a "language" of accented English. What still looks like plain English can't be translated yet |
| `tools/languages/wrap_text.py` | After new code: puts `tr()` around the text it finds |
