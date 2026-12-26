# How it was made: Storage: nothing hidden

<!-- navigator -->

| ← [Wrong tags and reports](wrong-tags.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Form converter (experimental)](../form-converter.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Files it uses](#files-it-uses) · [History](#history) · [Memory and Backups](#memory-and-backups) · [Two panels](#two-panels) · [Total memory](#total-memory) · [Release space](#release-space) · [Crash log](#crash-log) · [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · **Storage: nothing hidden** (you are here) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** every part of the plugin has to report what it reads and writes, and you can see the list and clear it.

## The idea

A plugin that reads all your mods and saves things in several places should be able to show exactly what it does. "Trust me" isn't an answer.

## Files it uses

Each time the plugin reads, writes, moves or deletes something, the code that does it adds a line: when, what, which file, and why. The tab shows that list, and it's kept in a plain text file next to the history.

![Saving a file leaves three lines in the log](../images/making/storage-lines.png)

*Mock-up. A made-up file, with the lines shortened.*

![The Files it uses list](../images/storage.png)

Some things happen thousands of times in a scan, like reading file lists. Those get one line that sums them up, or the log would be too long to be useful.

## History

The same idea, in words for people: installs, choices you changed, patches that were found. It's a text file with the newest entry first, so you can read it without the plugin too.

A long list stops after 25 files with "… and 2 more", and a click shows the rest. A search opens the lists that have the word in them. At first there was nothing to click, and the other two weren't written down at all. A log has to have everything, so now every file is in it. Older entries that were cut off get their full list from the saved change.

![The History tab, one day per page](../images/history.png)

## Memory and Backups

This was the "What it remembers" tab on the Storage page. It's also where your backups are, and "Storage" didn't say that. So it has its own page now, right above Storage. It lists everything that's saved: your copies of config files, installer choices, tags, ignored options, backups and logs. Three rules made it useful:

1. **Say what you'd lose,** in plain words, before you clear anything.
2. **Files go to the Windows recycle bin.** If that fails, nothing is deleted.
3. **Your mods and downloads are never touched.** The only thing in a mod's folder it can clear is the plugin's own line in `meta.ini`.

![What it remembers, with what you would lose for each kind](../images/storage-remembers.png)

If several Mod Organizer instances share the plugin's folder, clearing something in one leaves the others alone.

## Two panels

At first it was one list, and all you could do with a backup was clear it. To use one, you had to know which page it belonged to. Now there are two panels:

- **Memory:** what the plugin remembers, such as tags, favourites, the installer index and logs.
- **Backups:** everything you can go back to, by type: mods, updates, config files, load orders and converted plugins. The last column says what you can do with each one, and the button under the list does it.

It uses the same undo as the other pages, with the same questions. What can't be undone is grey and says why: there was no backup, the mod was reinstalled after it, or a later change was made without a backup.

Each change to a mod is a line of its own now. Before, clearing took all changes to that mod at once.

## Total memory

The line above the list adds everything up. A click on it sets a limit: 500 MB at first, any other size, or never. Over that, the number turns red. Its tooltip says that pages can load slower, and what takes the most space. How much Release space can free is right next to it.

## Release space

Clearing everything can't be the only way to make it smaller. So **Release space** has two parts:

- **Pack it.** Each backup becomes one zip. Every file in it is read back and compared before the folder is deleted, and undoing a change unpacks it again. On the first PC it was tried on, 26 MB of backups became about 3 MB.
- **Let go of the oldest.** Backups and logs older than so many days, all but the newest versions of config files and load orders, and the index of downloads that are gone. All of these start unticked, and they go to the recycle bin.

The version of a config file that came with the mod always stays. So does the index of a download that one of your mods came from, because Swap needs it.

It can also do this by itself when everything together gets bigger than a size you pick. That's off until you tick it.

## Crash log

If the plugin runs into an error, it's saved with the last few things it did before that. Only errors from this plugin's own code are logged, and your Windows user name is left out of the paths, so you can share the file as it is.

## When it crashes Mod Organizer

A crash is different from an error: Mod Organizer closes at once, so there's no time to write anything in a log. That became clear when a new version of the top bar button [closed Mod Organizer](badges.md#being-a-good-guest) and the crash log stayed empty. So this is done in two halves:

1. **While Mod Organizer runs,** the plugin keeps one small file with your clicks in it. Python can write to that file at the very moment of a crash, and adds which code was running.
2. **At the next start,** the plugin reads that file. If it points at this plugin, you get a message:

![Mod Organizer crashed last time: probably from this plugin, your last click, and a Report it button](../images/crash-message.png)

*The message, from a test with the record of a made-up crash.*

**When does it point at this plugin?** If the code that was running is the plugin's own, or if Mod Organizer crashed within 5 seconds of a click in it. If another plugin's code was running, or Mod Organizer closed normally, nothing is said.

**What gets sent:** nothing, unless you press **Report it…** and submit the issue on GitHub. Mod Organizer's own crash file is never opened or sent, because it can hold private things.

It was tested by really crashing a program in seven ways, and closing it normally once. One of the crashes was the top bar button again: this time it pointed straight at it.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Files it uses](#files-it-uses) | [`Activity`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2353-L2434)<br><sub>engine.py</sub> | The list of every file the plugin touches. Things that happen thousands of times become one line. |
|  | [`act`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2442-L2446)<br><sub>engine.py</sub> | Everything that reads or writes a file calls this, so the list in the Storage tab is complete. |
| [History](#history) | [`PatchWatchDialog._fill_history`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3620-L3681)<br><sub>\_\_init\_\_.py</sub> | Every file is in the history. A long list stops with "… and 2 more", and a click shows the rest. |
|  | [`History`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2288-L2316)<br><sub>engine.py</sub> | The history is a plain text file, newest entry first, so you can read it without the plugin. |
|  | [`whole`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/histview.py#L33-L43)<br><sub>histview.py</sub> | Until this was added, a list stopped after 25 files. The change itself was saved with all of them, so an old entry gets the full list from there: the change with the same mod, and the same first files. |
| [Memory and Backups](#memory-and-backups) | [`trash`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memory.py#L99-L106)<br><sub>memory.py</sub> | Clearing means the recycle bin. If that fails, nothing is deleted. |
|  | [`items`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memory.py#L150-L355)<br><sub>memory.py</sub> | Lists everything the plugin has saved, with what you'd lose if you clear it. |
| [Two panels](#two-panels) | [`MemoryPage`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memorypage.py#L128-L534)<br><sub>memorypage.py</sub> | Two lists, two jobs. What's on the right can be used right here, with the same undo as on the other pages. |
| [Total memory](#total-memory) | [`MemoryPage._say_total`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memorypage.py#L480-L491)<br><sub>memorypage.py</sub> | The total turns red over the size you picked. The tooltip says why, and what takes the most space. |
| [Release space](#release-space) | [`pack`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/patcher.py#L277-L316)<br><sub>patcher.py</sub> | A backup becomes one zip. The folder is only deleted after every file in the zip has been read back and is the same. |
|  | [`scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/release.py#L83-L121)<br><sub>release.py</sub> | What there is, and how much of it could go. Nothing is changed here, and it runs beside Mod Organizer. |
|  | [`by_itself`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/release.py#L285-L298)<br><sub>release.py</sub> | Only if you ticked it: when everything together is over your limit, your last choices are done once more. |
| [Crash log](#crash-log) | [`clean_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L26-L27)<br><sub>crashlog.py</sub> | Takes your Windows user name out, so you can share the text. |
|  | [`log`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L48-L75)<br><sub>crashlog.py</sub> | Writes an error down, with the last things the plugin did before it. |
|  | [`_ours`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L87-L92)<br><sub>crashlog.py</sub> | Only errors from this plugin's own code are logged. |
| [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) | [`step`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L45-L53)<br><sub>crashcatch.py</sub> | Writes each click down at once. After a crash it would be too late. |
|  | [`start`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L83-L98)<br><sub>crashcatch.py</sub> | Lets Python itself write down what was running, at the very moment of a crash. |
|  | [`judge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L133-L159)<br><sub>crashcatch.py</sub> | Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it. |
|  | [`last_crash`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L168-L183)<br><sub>crashcatch.py</sub> | At the next start: reads what was written down, and says something only if it points here. |

<!-- /code -->

<!-- timeline -->

## Timeline

12 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | The Storage tab and the activity log | A plugin that touches your mods should show what it does |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | History and activity log get a page for each day, and a search | The list got long within a day |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Its own crash log | "It gave an error" isn't enough to find one |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | What it remembers, with clean-up | If it saves something, you should be able to clear it |
| [Dec&nbsp;23,&nbsp;13:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/68d0737?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Plain steps, and a box that says what you'd lose | Clearing something shouldn't be a gamble |
| [Dec&nbsp;23,&nbsp;13:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/18145b9) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Tags fold up by mod and group | Long lists were hard to read |
| [Dec&nbsp;23,&nbsp;22:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f5ccd34?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | If the plugin crashes Mod Organizer, it says so at the next start and helps you report it | A crash leaves nothing in a normal log |
| [Dec&nbsp;25,&nbsp;00:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9922872?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | "What it remembers" is its own page now: Memory and Backups | Nobody looks for their backups under Storage |
| [Dec&nbsp;25,&nbsp;01:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/ba94197?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The history has every file now, and long lists open with a click | It stopped after 25 files with "… and 2 more" |
| [Dec&nbsp;25,&nbsp;01:20](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a7f43d8?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Release space: packs backups, and lets go of the oldest | Clearing everything was the only way to make it smaller |
| [Dec&nbsp;25,&nbsp;01:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/43c74b8?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Total memory: turns red over a size you pick, and says what to do | So you see it before it gets too big |
| [Dec&nbsp;25,&nbsp;01:50](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/908d091?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Memory and Backups are two panels, and a backup can be used right there | All you could do with a backup was clear it |

<!-- /timeline -->

## What isn't certain

- The list shows what this plugin does. It can't see what Mod Organizer or your tools do to the same files.
- Reading many files at once is one line, not one line for each file.
- The crash message says "probably" because it can be wrong. Mod Organizer can crash by itself right after you click something in this plugin. A crash long after a click, in code that isn't the plugin's, can be missed.

**What it's meant to do:** Let you see and clear everything the plugin does and keeps.

**What to expect:** You can look up what was written and when, and clear it without touching a mod. Cleared files go to the recycle bin. Single entries, like a tag or an installer choice, are removed for good, and the window says so.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (1 part)</summary>

**`PatchWatchDialog._fill_history`**: Every file is in the history. A long list stops with "… and 2 more", and a click shows the rest. [Lines 3620 to 3681](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3620-L3681)

<details><summary>Show all 62 lines</summary>

```python
def _fill_history(self, *_, keep=False):
    words = self.hsearch.text().lower().split()
    days = [(d, [e for e in es if all(w in f'{d} {e[0]} {e[1]}'.lower() for w in words)])
            for d, es in self._hist_days()]
    self.hday.set_days([(d, len(es)) for d, es in days if es or not words or d == self.hday.day()],
                       *((lambda n: tr('{n} match{es}', n=n, es='es' * (n != 1)),) if words else ()))
    day = self.hday.day()
    show = [(d, es) for d, es in days if es and day in ('all', d)]
    total, out, left = sum(len(es) for _d, es in show), [], 400
    self._hist_now = {}

    def is_open(k, found):                          # found = it has a word you search for
        self._hist_now[k] = self._hist_open.get(k, found)
        return self._hist_now[k]
    for d, es in show:
        if left <= 0:
            break
        out.append(f'# {engine.day_name(d)}\n')
        for t, body in es[:left]:
            # a heading that ends in a folder ("...Distributor\\") would otherwise swallow its closing **
            body = histview.entry(d, t, body, is_open, words)
            out.append(f'### {t}\n' + re.sub(r'\\(\*\*)$', r'\\\\\1', body, flags=re.M) + '\n')
        left -= len(es)
    if left < 0:
        out.append(tr('*Showing the newest 400 of {total}. Pick a day or search to see the rest.*', total=total))
    text = '\n'.join(out) or (tr('*Nothing found.*') if words else tr('*No history yet.*'))
    if text != getattr(self, '_hist_text', None):
        self._hist_text = text
        bar = self.hist.verticalScrollBar()
        at = bar.value()
        self.hist.setMarkdown(text)
        b = self.hist.document().begin()            # Qt's own link color is dark blue, also on a dark theme
        while b.isValid():
            l = b.textList()
            if l is not None and l.format().style() == QTextListFormat.Style.ListCircle:
                f = l.format()                      # a very long list is made of several: all with the same dot
                f.setStyle(QTextListFormat.Style.ListDisc)
                l.setFormat(f)
            if '… ' in b.text() and histview.FOLD in text:
                c = QTextCursor(b)
                c.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, b.text().index('… '))
                c.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
                f = QTextCharFormat()
                f.setForeground(QColor('#6cb6ff'))
                f.setFontUnderline(False)
                c.mergeCharFormat(f)
            b = b.next()
        if keep:
            bar.setValue(at)
    marks = []
    for w in words:
        c = self.hist.document().find(w)
        while not c.isNull() and len(marks) < 500:
            m = QTextBrowser.ExtraSelection()
            m.cursor = c
            m.format.setBackground(QColor('#d4a017'))
            m.format.setForeground(QColor('#000000'))
            marks.append(m)
            c = self.hist.document().find(w, c)
    self.hist.setExtraSelections(marks)
    self.h_note.setText(f'{total} {"match" if total == 1 else "matches"}' if words else
                        tr('{n} entr{y}', n=total, y='y' if total == 1 else 'ies'))
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py)

</details>

<details><summary><code>crashcatch.py</code> (4 parts)</summary>

**`step`**: Writes each click down at once. After a crash it would be too late. [Lines 45 to 53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L45-L53)

```python
def step(text):
    """Remember what was just clicked. Written straight away, so a crash can't lose it."""
    _write(f'{STEP}{time.time():.1f} {" ".join(lang.english(str(text)).split())[:200]}')
    try:
        if _state['mine'] and os.fstat(_state['fd']).st_size > BIG:
            faulthandler.disable()                  # something keeps writing to it: enough
            _state['mine'] = False
    except OSError:
        pass
```

**`start`**: Lets Python itself write down what was running, at the very moment of a crash. [Lines 83 to 98](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L83-L98)

```python
def start(folder, inst):
    """Begin a new record. The old one is gone after this, so read it with last_crash() first."""
    stop()
    _state['path'] = os.path.join(folder, f'crash record - {inst}.txt')
    try:
        os.makedirs(folder, exist_ok=True)
        _state['fd'] = os.open(_state['path'], os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_APPEND | getattr(os, 'O_BINARY', 0))
        _write(f'# started {time.time():.1f}\n# If MO2 crashes, this shows what it was doing. Read at the next start, then started over.')
        if not faulthandler.is_enabled():           # another plugin may be using it already: leave that alone
            faulthandler.enable(_state['fd'], all_threads=False)
            _state['mine'] = True
        if not _state['quit'] and QCoreApplication.instance() is not None:
            QCoreApplication.instance().aboutToQuit.connect(_closed)
            _state['quit'] = True
    except (OSError, ValueError, RuntimeError):
        stop()
```

**`judge`**: Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it. [Lines 133 to 159](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L133-L159)

```python
def judge(text, written, dump):
    """What a record says: None if MO2 didn't crash or it doesn't point at this plugin. text = the record,
    written = when it was last changed, dump = (time, path) of MO2's crash file or None."""
    heads = [m for m in HEAD.finditer(text) if not HARMLESS.match(m[1])]
    tail = text[heads[-1].start():] if heads else ''
    if STEP in tail:                                # you went on clicking after it, so that wasn't the crash
        tail = ''
    if not dump and (not tail or CLOSED in text):
        return None
    when = dump[0] if dump else written
    steps = [(float(m[1]), m[2]) for m in re.finditer(r'(?m)^' + re.escape(STEP) + r'([\d.]+) (.*)$', text)]
    recent = [s for s in steps if s[0] <= when + 1][-6:]
    # the code that was running, newest first. Python's and Qt's own files say nothing about whose code it was
    m = re.search(r'(?ms)^(?:Current thread|Stack) .*?$(.*?)(?=^\S|\Z)', tail)
    frames = re.findall(r'File "([^"]+)", line (\d+) in (.+)', m[1]) if m else []
    plugins = [f for f in frames if re.search(r'[\\/]plugins[\\/](?!plugin_python[\\/])', f[0], re.I) or _ours(f[0])]
    if plugins:
        if not _ours(plugins[0][0]):
            return None                             # another plugin's code
        file, line, func = plugins[0]
        at = f'{re.split(PART, file)[-1]}, line {line} ({func.strip()})'
    elif recent and 0 <= when - recent[-1][0] + 1 <= SOON + 1:
        at = ''
    else:
        return None
    return {'when': when, 'kind': heads[-1][1].strip() if tail else 'unknown', 'at': at, 'steps': recent,
            'record': tail.strip(), 'dump': dump[1] if dump else ''}
```

**`last_crash`**: At the next start: reads what was written down, and says something only if it points here. [Lines 168 to 183](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py#L168-L183)

```python
def last_crash(folder, inst, dumps):
    """Did MO2 crash last time because of this plugin? Then what's known about it, else None."""
    if _state['fd'] is not None:
        return None                                 # MO2 restarted itself without closing
    p = os.path.join(folder, f'crash record - {inst}.txt')
    try:
        written = os.path.getmtime(p)
        with open(p, encoding='utf-8', errors='replace') as f:
            text = f.read(BIG * 4)
        began = float(re.search(r'^# started ([\d.]+)', text)[1])
    except (OSError, TypeError, ValueError):
        return None
    got = judge(text, written, _newest_dump(dumps, began))
    if got:
        crashlog.log('MO2 crashed, probably because of this plugin', details(got), just_now=False, before=[])
    return got
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashcatch.py)

</details>

<details><summary><code>crashlog.py</code> (3 parts)</summary>

**`clean_paths`**: Takes your Windows user name out, so you can share the text. [Lines 26 to 27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L26-L27)

```python
def clean_paths(text):
    return re.sub(r'(?i)([a-z]:[\\/]+users[\\/]+)[^\\/\n"\']+', r'\1(you)', str(text))
```

**`log`**: Writes an error down, with the last things the plugin did before it. [Lines 48 to 75](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L48-L75)

```python
def log(what, text, just_now=True, before=None):
    """Add an error to the crash log. Never raises: it's called while something else is already going wrong.
    just_now=False: it's from an earlier start, so later reports aren't about it. before: use these lines for "Just before that"."""
    try:
        text = clean_paths(text).strip()
        if just_now:
            engine.LAST_ERROR = {'t': time.time(), 'what': what, 'text': text}
        if not path():
            return
        with _lock:
            if _state['last'][0] == text and time.time() - _state['last'][1] < 60:
                return                                      # the same error over and over: once is enough
            _state['last'] = (text, time.time())
            ver = '.'.join(map(str, getattr(sys.modules.get(__package__), 'VERSION', ('?',))))
            entry = [datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') + f'   {what}',
                     f'Plugin {ver} · Python {sys.version.split()[0]}', '', text]
            before = list(RECENT) if before is None else before
            if before:
                entry += ['', 'Just before that:'] + ['  ' + clean_paths(x) for x in before]
            os.makedirs(_state['dir'], exist_ok=True)
            tmp = path() + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write('Fomod & Config Manager crash log. Newest first.\n')
                for e in ['\n'.join(entry)] + _entries()[:KEEP - 1]:
                    f.write(_LINE + '\n' + e + '\n\n')
            os.replace(tmp, path())
    except Exception:
        pass
```

**`_ours`**: Only errors from this plugin's own code are logged. [Lines 87 to 92](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py#L87-L92)

```python
def _ours(tb):
    while tb is not None:
        if os.path.normcase(os.path.abspath(tb.tb_frame.f_code.co_filename)).startswith(HERE + os.sep):
            return True
        tb = tb.tb_next
    return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/crashlog.py)

</details>

<details><summary><code>engine.py</code> (3 parts)</summary>

**`History`**: The history is a plain text file, newest entry first, so you can read it without the plugin. [Lines 2288 to 2316](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2288-L2316)

```python
class History:
    def __init__(self, path, title):
        self.path = path
        self.title = title

    def add(self, heading, lines):
        if ON_ERROR and re.search(r'\berror\b|could not', heading):
            ON_ERROR(heading, lines)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        block = f'## {stamp}\n**{heading}**\n' + ''.join(f'- {l}\n' for l in lines) + '\n'
        old = ''
        if os.path.exists(self.path):
            with open(self.path, encoding='utf-8') as f:
                old = f.read()
        head = f'# Fomod & Config Manager History — {self.title}\n\nNewest first.\n\n'
        body = old.split('\n\n', 2)[2] if old.startswith(('# Fomod & Config Manager History', '# FOMOD Manager History', '# Patch Watch History')) \
            and old.count('\n\n') >= 2 else old
        tmp = self.path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(head + block + body)
        os.replace(tmp, self.path)
        io_seen('write', self.path)

    def read(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                return f.read()
        except Exception:
            return tr('*No history yet.*')
```

**`Activity`**: The list of every file the plugin touches. Things that happen thousands of times become one line. [Lines 2353 to 2434](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2353-L2434)

<details><summary>Show all 82 lines</summary>

```python
class Activity:
    """Every file Fomod & Config Manager reads or writes: kept in memory for the Storage tab and appended to a
    Markdown log file. `log` writes a line; `seen` only updates last-read/last-write times."""

    def __init__(self, path, title):
        self.path = path
        self.title = title
        self.lock = _threading.Lock()
        self.entries = []          # this session, oldest first: (time, action, target, detail)
        self.unsaved = []          # not in the file yet
        self.stats = {}            # target -> {'read': time, 'write': time}

    @staticmethod
    def _now(full=False):
        return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S' if full else '%H:%M:%S')

    def seen(self, action, target):
        t = self._now()
        with self.lock:
            st = self.stats.setdefault(os.path.normcase(os.path.normpath(target)), {})
            st['write' if action in ('write', 'move', 'backup', 'delete', 'restore', 'save') else 'read'] = t

    def log(self, action, target, detail=''):
        self.seen(action, target)
        t = self._now(True)
        e = (t, action, target, detail)
        with self.lock:
            self.entries.append(e)
            self.unsaved.append(e)
            if len(self.entries) > 5000:
                del self.entries[:1000]
        from . import saving
        saving.later('activity', self.save)

    def save(self):
        with self.lock:
            es, self.unsaved = self.unsaved, []
            if not es:
                return
            try:
                new = not os.path.exists(self.path)
                with open(self.path, 'a', encoding='utf-8') as f:
                    if new:
                        f.write(f'# Fomod & Config Manager Activity — {self.title}\n\nEvery file Fomod & Config Manager read or '
                                f'wrote (oldest first).\n\n| Time | Action | Target | Detail |\n|---|---|---|---|\n')
                    f.write(''.join('| ' + ' | '.join(str(x).replace('|', '/').replace('\n', ' ') for x in e) + ' |\n' for e in es))
            except Exception:
                pass

    def last(self, location):
        """Latest read/write time for a file or anything inside a folder."""
        loc = os.path.normcase(os.path.normpath(location))
        r = w = ''
        with self.lock:
            for k, st in self.stats.items():
                if k == loc or k.startswith(loc + os.sep):
                    r = max(r, st.get('read', ''))
                    w = max(w, st.get('write', ''))
        return r, w

    def by_day(self):
        """Every entry in the log file (all sessions) by day, newest day first: [(day, entries oldest first)]."""
        self.save()
        try:
            st = os.stat(self.path)
            key = (st.st_mtime_ns, st.st_size)
        except OSError:
            return []
        if getattr(self, '_days_key', None) == key:
            return self._days
        days = {}
        try:
            with open(self.path, encoding='utf-8') as f:
                for l in f:
                    if l.startswith('| 20'):
                        parts = [p.strip() for p in l.strip().strip('|').split(' | ')]
                        if len(parts) >= 4:
                            days.setdefault(parts[0][:10], []).append(tuple(parts[:3] + [' | '.join(parts[3:])]))
        except Exception:
            return []
        self._days_key, self._days = key, sorted(days.items(), reverse=True)
        return self._days
```

</details>

**`act`**: Everything that reads or writes a file calls this, so the list in the Storage tab is complete. [Lines 2442 to 2446](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L2442-L2446)

```python
def act(action, target, detail=''):
    if ON_ACT:
        ON_ACT(action, target, detail)
    if ACTIVITY is not None:
        ACTIVITY.log(action, target, detail)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py)

</details>

<details><summary><code>histview.py</code> (1 part)</summary>

**`whole`**: Until this was added, a list stopped after 25 files. The change itself was saved with all of them, so an old entry gets the full list from there: the change with the same mod, and the same first files. [Lines 33 to 43](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/histview.py#L33-L43)

```python
def whole(sign, lines, body, changes):
    """The full list for one that was cut off, or None if the change isn't saved any more."""
    names = [l[len(sign) + 1:] for l in lines if not CUT.match(l)]
    head = body.split('\n', 1)[0]
    for mod in changes.mods():
        if mod in head:
            for c in changes.list(mod):
                full = c.get(KINDS[sign]) or []
                if len(full) > len(names) and full[:len(names)] == names:
                    return [f'{sign} {x}' for x in full]
    return None
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/histview.py)

</details>

<details><summary><code>memory.py</code> (2 parts)</summary>

**`trash`**: Clearing means the recycle bin. If that fails, nothing is deleted. [Lines 99 to 106](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memory.py#L99-L106)

```python
def trash(path):
    """To the recycle bin. Raises if that fails: nothing is ever deleted for good instead."""
    if not os.path.exists(path):
        return
    r = QFile.moveToTrash(path)
    if not (r[0] if isinstance(r, tuple) else r):
        raise OSError(tr('Windows couldn\'t move it to the recycle bin'))
    engine.act('delete', path, 'You cleared it (moved to the recycle bin)')
```

**`items`**: Lists everything the plugin has saved, with what you'd lose if you clear it. [Lines 150 to 355](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memory.py#L150-L355)

<details><summary>Show all 206 lines</summary>

```python
def items(tool, ui_state, ui_save):
    """[{'kind', 'name', 'detail', 'when', 'size', 'path', 'remove'}]"""
    saving.now()                                        # so that clearing something doesn't bring it back later
    out, data, store = [], tool._data_dir, tool._store

    def add(kind, name, detail, remove, path='', when='', size=None, under=(), tag='', **more):
        """under: names of the fold-outs this line sits in, inside its group."""
        out.append(dict(kind=kind, about=(name, detail), name=tr(name) if kind in ('window', 'index', 'logs') else name, detail=tr(detail), remove=remove, path=path, when=when, size=size, under=under, tag=tag, id=(kind, name, detail, when, path, *under), **more))

    def rewrite(path, value):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(value, f, indent=1, ensure_ascii=False)
        engine.act('write', path, 'You cleared an entry')

    known = {(r['mod'].lower(), r['rel'].replace('\\', '/').lower()): r['path'] for r in tool._config_rows}

    def where(c, m, f):
        """Which file it is, and if your copy is the one in use."""
        info = c.bk.master() or {}
        mod, rel = info.get('mod') or m, (info.get('rel') or f.replace('__', '/')).replace('\\', '/')
        path = known.get((mod.lower(), rel.lower())) or os.path.join(tool._org.modsPath(), mod, *rel.split('/'))
        try:
            state = c.bk.master_state(path)
        except OSError:
            state = 'none'
        return {'mod': mod, 'rel': rel, 'file': path, 'state': state}

    base = os.path.join(data, editor.FOLDER)
    for m in sorted(os.listdir(base), key=str.lower) if os.path.isdir(base) else []:
        for f in sorted(os.listdir(os.path.join(base, m))) if os.path.isdir(os.path.join(base, m)) else []:
            p = os.path.join(base, m, f)
            try:
                c = _Copies(p)
            except OSError:
                continue
            if c.copy or c.versions:
                n = len(c.versions)
                add('copies', m, f.replace('__', '/').rsplit('/', 1)[-1] + ': ' + ' + '.join(
                    ([tr('your copy')] if c.copy else []) + ([tr('{n} older version{s}', n=n, s="s" * (n != 1))] if n else [])),
                    c.remove, p, _when(p), _size(p), **where(c, m, f))

    def forget_choice(mod):
        m = tool._org.modList().getMod(mod)
        if m is not None:
            m.setPluginSetting(engine.KEY, 'choices', '')
            engine.act('write', os.path.join(tool._org.modsPath(), mod, 'meta.ini'), 'You cleared the saved choices')
        SHARED['records'].pop(mod, None)
    for mod, rec in sorted(SHARED['records'].items(), key=lambda x: x[0].lower()):
        n = sum(len(g.get('selected') or []) for s in rec.get('steps', []) for g in s.get('groups', []))
        add('choices', mod, tr('{n} option{s} picked', n=n, s="s" * (n != 1)), lambda mod=mod: forget_choice(mod),
            os.path.join(tool._org.modsPath(), mod))

    for mod in tool._changes.mods():
        them, mdir = tool._changes.list(mod), os.path.join(tool._org.modsPath(), mod)
        for i, c in enumerate(them):
            if c.get('kind') != 'patch' or c.get('released'):
                continue                                # a full reinstall or a moved file: nothing to go back to
            p, size, _packed = patcher.backup_of(tool._changes, mod, c)
            m = c.get('meta') or {}
            what = c.get('label', '')
            if m:
                what += f': {_short(m.get("version"))} → {_short(m.get("to"))}'
            elif what in (tr('Swap'), tr('Merge'), 'Swap', 'Merge'):
                n = sum(len(c.get(k) or []) for k in ('added', 'replaced', 'removed'))
                what += ': ' + tr('{n} file{s}', n=n, s='s' * (n != 1))
            add('updates' if m else 'changes', mod, what, lambda mod=mod, c=c: drop_change(tool, mod, [c]), p or tool._changes.dir(mod), c.get('time', ''), size or None,
                mod=mod, change=c, cant=patcher.why_not(tool._changes, mod, them, i, mdir), newer=any(x.get('kind') == 'patch' and not x.get('reverted') for x in them[i + 1:]))

    def forget_tag(k):
        store.overrides().pop(k, None)
        rewrite(store.overrides_path, store.overrides())
    # the tags are saved in lower case: take the names as they're written from the installers and the reports
    real = {}
    try:
        with open(store.reports_path, encoding='utf-8') as f:
            seen = [(r['mod'], r['group'], r['option']) for r in json.load(f)]
    except Exception:
        seen = []
    seen += [(r['installer'], r['group'], r['option']) for r in tool._rows]
    for names in seen:
        for i, n in enumerate(names):
            real[(i, n.strip().lower())] = n.strip()
    for k, v in sorted(store.overrides().items()):
        mod, group, option = (real.get((i, n.strip()), n.strip()) for i, n in enumerate((k.split('|', 2) + ['', ''])[:3]))
        add('tags', option, tr('You set: {get}', get=engine.TAG_NAMES.get(v, tr("Needs patch") if v == "patch" else v)),
            lambda k=k: forget_tag(k), store.overrides_path, under=(mod, group or tr('Options')), tag=v)

    def forget_ignored(line):
        with open(store.ignore_path, encoding='utf-8') as f:
            lines = f.readlines()
        if line in lines:
            lines.remove(line)
        with open(store.ignore_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        engine.act('write', store.ignore_path, 'You cleared an entry')
    try:
        with open(store.ignore_path, encoding='utf-8') as f:
            for line in f:
                parts = [x.strip() for x in line.split('|')]
                if len(parts) >= 2 and not line.lstrip().startswith('#'):
                    add('ignored', f'{parts[0]} → {tr("every option") if parts[1] == "*" else parts[1]}',
                        parts[2] if len(parts) > 2 else '', lambda line=line: forget_ignored(line), store.ignore_path)
    except OSError:
        pass

    for mod, files in sorted(store.cache.get('__expected__', {}).items()):
        for f in files:
            add('expected', f'{mod}: {f}', '', lambda mod=mod, f=f: tool._scanner.flag_expected(mod, f, False),
                store.cache_path)

    def forget_form(x):
        trash(tool.form_log.folder(x))
        tool.form_log.forget(x)

    def form_cant(x):
        if x.get('nobackup'):
            return 'none'
        if not os.path.isdir(os.path.join(tool._org.modsPath(), x['mod'])):
            return 'other'
        if not os.path.isfile(tool.form_log.original(x)):
            return 'gone'
        return '' if forms.state(os.path.join(tool._org.modsPath(), x['mod'], x['name']), x) in ('converted', 'changed') else 'done'
    for x in tool.form_log.items:
        p = tool.form_log.folder(x)
        add('forms', x['name'], x['mod'] + ' · ' + tr('form {v_from} → {to}', v_from=x["from"], to=x["to"]), lambda x=x: forget_form(x), p, x['time'],
            _size(p) if os.path.isdir(p) else 0, item=x, file=os.path.join(tool._org.modsPath(), x['mod'], x['name']), cant=form_cant(x))

    edits = tool.edits
    for k, v in sorted(edits.not_mine.items()):
        add('notmine', f'{v["mod"]}: {v["rel"]}', tr('not your edit'),
            lambda k=k: (edits.not_mine.pop(k, None), edits.seen.pop(k, None), edits.save()), edits.path, v.get('time', ''))

    try:
        with open(store.reports_path, encoding='utf-8') as f:
            reports = json.load(f)
    except Exception:
        reports = []

    def forget_report(r):
        with open(store.reports_path, encoding='utf-8') as f:
            rewrite(store.reports_path, [x for x in json.load(f) if x != r])
    for r in reports:
        add('reports', f'{r["mod"]} → {r["option"]}', tr('already reported') if r.get('reported') else tr('waiting to be reported'),
            lambda r=r: forget_report(r), store.reports_path, r.get('time', ''))

    from . import catpage
    ch = catpage.Changes(data, tool._paths()[2])

    def forget_cat(k):
        now = catpage.Changes(data, tool._paths()[2])
        if now.items.pop(k, None):
            now.save()
        d = getattr(tool, '_dialog', None)
        if d is not None:
            d._c_done = None
            d._cats_changed()
    for k, x in sorted(ch.items.items()):
        add('cats', x['mod'], tr('before: {name}', name=', '.join(x['was']) or tr('none')), lambda k=k: forget_cat(k), ch.path, x['time'])

    def forget_ui(fn):
        fn()
        if ui_save[0]:
            ui_save[0]()
    if ui_state.get('columns') or ui_state.get('hidden'):
        add('window', 'Column widths', tr('and hidden columns, in {n} tables (seen after a restart)', n=len(set(ui_state["columns"]) | set(ui_state.get("hidden", {})))),
            lambda: forget_ui(lambda: (ui_state['columns'].clear(), ui_state.get('hidden', {}).clear())), tool._ui_path)
    if ui_state.get('page'):
        d = getattr(tool, '_dialog', None)
        add('window', 'Last page', re.sub(r'\s*[(·].*', '', d.tabs.tabText(d.last_page())) if d is not None else '', lambda: forget_ui(lambda: ui_state.pop('page', None)), tool._ui_path)
    for m in sorted(ui_state.get('favorites', []), key=str.lower):
        add('window', f'★ {m}', 'favourite', lambda m=m: forget_ui(lambda: ui_state['favorites'].remove(m)), tool._ui_path)

    profile = tool.profile_name()
    for x in list(tool.orders.items):
        add('orders', tr(x['label']), tr('{n} plugins, profile {profile}', n=len(x["order"]), profile=x["profile"]),
            lambda x=x: (tool.orders.items.remove(x), tool.orders.save()), tool.orders.path, x['time'], order=x,
            cant='' if x['profile'] == profile else 'profile')

    def forget_index():
        kept = {k: v for k, v in store.cache.items() if k == '__expected__'}
        store.cache.clear()
        store.cache.update(kept)
        store.save_cache()
    n = len([k for k in store.cache if not k.startswith('__')])
    if n:
        add('index', 'Installer index', tr('{n} downloads read', n=n), forget_index, store.cache_path, _when(store.cache_path),
            _size(store.cache_path) if os.path.exists(store.cache_path) else 0)
    if edits.seen:
        add('index', 'Edited files check', tr('{n} files compared', n=len(edits.seen)), lambda: (edits.seen.clear(), edits.save()),
            edits.path, _when(edits.path), _size(edits.path) if os.path.exists(edits.path) else 0)
    from . import nexuskey
    if nexuskey.offered() and nexuskey.load():
        add('index', 'Your Nexus key', tr('in Windows\' Credential Manager, not in a file'), lambda: nexuskey.save(''))
    ans = getattr(tool, 'answers', None)
    if ans is not None and (ans.items or ans.skips):
        add('index', 'What Nexus said', tr('{n} answers', n=len(ans.items)), lambda: (ans.items.clear(), ans.skips.clear(), ans.save()),
            ans.path, _when(ans.path), _size(ans.path) if os.path.exists(ans.path) else 0)
    for name, p, kind, detail in (
            ('Last scan results', tool._results_path, 'index', tr('so the window opens straight away')),
            ('History', tool._history.path, 'logs', tr('installs, changes and fixes')),
            ('Activity log', tool._activity.path, 'logs', tr('every file the plugin read or wrote')),
            ('Crash log', crashlog.path(), 'logs', tr('errors in the plugin'))):
        if p and os.path.exists(p):
            add(kind, name, detail, lambda p=p: trash(p), p, _when(p), _size(p))
    order = list(KINDS)
    return sorted(out, key=lambda x: order.index(x['kind']))
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memory.py)

</details>

<details><summary><code>memorypage.py</code> (2 parts)</summary>

**`MemoryPage`**: Two lists, two jobs. What's on the right can be used right here, with the same undo as on the other pages. [Lines 128 to 534](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memorypage.py#L128-L534)

<details><summary>Show all 407 lines</summary>

```python
class MemoryPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.p, self._scan, self._total, self._big = win, win.p, None, 0, {}
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        self.setStyleSheet('QFrame#panel { border: 1px solid #55585d; border-radius: 6px; }')
        title = look.style(QLabel(tr('Memory and Backups')), 'title')
        title.setToolTip(tr('This is everything the plugin has saved.\n\nRelease space makes it smaller without clearing it.\n\nTo clear something, tick a line, or a group to pick '
                            'everything in it, and press Clear ticked. You see what you\'d lose, and it asks before it does anything.\n\nYour mods and downloads are never '
                            'deleted. Cleared files go to the recycle bin, so you can get them back. Single entries (choices, tags, ignored options, favourites) are removed for good.'))
        lay.addWidget(title)
        self._typing = QTimer(self)
        self._typing.setSingleShot(True)
        self._typing.timeout.connect(self.fill)
        self.search = win._search(lambda: self._typing.start(30), tr('mod, file or option…'))
        self.search.setFixedWidth(230)
        self.search.setToolTip(tr('Only shows lines with this in them, in both lists'))
        self.b_release = look.style(QPushButton(tr('Release space…')), 'main')
        self.b_release.setToolTip(tr('Packs what can be packed, and lets go of the oldest if you want. You see how much it frees first'))
        self.b_release.clicked.connect(self.release)
        self.total = QLabel()
        self.total.setCursor(Qt.CursorShape.PointingHandCursor)
        self.total.mouseReleaseEvent = lambda _e: self.set_limit()
        self.free = QLabel()
        self.free.setToolTip(tr('About this much can be released without losing anything'))
        self.left = Panel(self, tr('Memory'), tr('What the plugin remembers'),
                          [tr('What'), tr('Last changed'), tr('Size')], (0,), 'mem_left', {1: 130, 2: 65})
        self.right = Panel(self, tr('Backups'), tr('Everything you can go back to'),
                           [tr('What'), tr('What happened'), tr('When'), tr('Size'), tr('You can')], (0, 1), 'bk_list', {2: 130, 3: 65, 4: 115})
        r = self.right
        r.list.currentItemChanged.connect(lambda _a, _b: self._about())
        r.list.itemDoubleClicked.connect(lambda _i, _c: self.b_use.isEnabled() and self.use())
        r.about.linkActivated.connect(lambda _l: self.show_files())
        r.about.show()
        self.b_use = look.style(QPushButton(tr('Undo')), 'main')
        self.b_use.clicked.connect(self.use)
        self.b_versions = look.style(QPushButton(tr('Pick a version…')), 'quiet')
        self.b_versions.setToolTip(tr('Opens the file in the editor, with every version that\'s kept in the list on the left'))
        self.b_versions.clicked.connect(self.versions)
        r.foot.insertWidget(0, self.b_use)
        r.foot.insertWidget(1, self.b_versions)
        self.split = QSplitter(Qt.Orientation.Horizontal)
        self.split.setChildrenCollapsible(False)
        self.split.setHandleWidth(12)
        self.split.addWidget(self._half(self.left, self.total, self.free, None, self.b_release))
        self.split.addWidget(self._half(self.right, None, self.search))
        self.split.setStretchFactor(0, 1)
        self.split.setStretchFactor(1, 2)
        self.split.setSizes([390, 630])
        lay.addWidget(self.split, 1)

    @staticmethod
    def _half(panel, *above):
        """A panel with a row above it that's as wide as the panel. None = room in between."""
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        row = QHBoxLayout()
        row.setSpacing(10)
        for x in above:
            row.addWidget(x) if x is not None else row.addStretch(1)
        top = QWidget()
        top.setFixedHeight(36)                          # the same on both sides, so the panels line up
        row.setContentsMargins(0, 0, 0, 0)
        top.setLayout(row)
        lay.addWidget(top)
        lay.addWidget(panel, 1)
        return w

    # ---- filling both lists
    def opened(self):
        """The page is opened: measure again."""
        self._scan = None
        self.b_release.setMinimumWidth(self.b_release.sizeHint().width())        # never narrower than its text
        self.fill()

    def fill(self):
        from . import UI_SAVE, UI_STATE, bulk
        q = self.search.text().strip().lower()
        got = memory.items(self.p, UI_STATE, UI_SAVE)
        self._total, self._big = sum(x['size'] or 0 for x in got), {}
        for x in got:
            self._big[x['kind']] = self._big.get(x['kind'], 0) + (x['size'] or 0)
        for panel, fill in ((self.left, self._fill_left), (self.right, self._fill_right)):
            t = panel.list
            if not getattr(self, '_q', ''):             # not the ones a search opened
                panel.opened = {it.data(0, ROLE) for it in panel.all() if it.isExpanded() and isinstance(it.data(0, ROLE), str)}
            keep = panel.opened
            cur = panel.current()
            self._open = []
            t.blockSignals(True)
            with bulk(t):
                t.clear()
                fill([x for x in got if (x['kind'] in TYPES) == (panel is self.right)], q, keep if t.property('filled') else None)
                t.setProperty('filled', True)
            pick = next((it for it in panel.all() if isinstance(it.data(0, ROLE), dict) and cur and it.data(0, ROLE)['id'] == cur['id']), None)
            for it, on in self._open:
                it.setExpanded(on)
                it.setFirstColumnSpanned(True)          # a long name has the whole line
            if pick is not None:
                t.setCurrentItem(pick)
            t.blockSignals(False)
            panel.ticked()
        self._q = q
        self.left.size.setText(size_text(sum(n for k, n in self._big.items() if k not in TYPES)))
        self.right.size.setText(size_text(sum(n for k, n in self._big.items() if k in TYPES)))
        self._about()
        self._say_free()
        if self._scan is None:                          # how small it could get is measured beside MO2
            self._scan = {}
            tool = self.p

            def then(s):
                self._scan = s or {}
                self._say_free()
            tool.run_bg(lambda: release.scan(tool), then)

    @staticmethod
    def _match(q, title, x):
        return not q or q in ' '.join((title, *x['under'], x['name'], x['detail'])).lower()

    def _fill_left(self, got, q, keep):
        t = self.left.list
        for kind, (title, effect, _own) in memory.KINDS.items():
            mine = [x for x in got if x['kind'] == kind and self._match(q, title, x)]
            if not mine:
                continue
            top = self.left.group(f'{title} ({len(mine)})', kind, sum(x['size'] or 0 for x in mine))
            about = memory.MEANS.get(kind, '')
            top.setToolTip(0, tr('If you clear it: {effect}{effect2}', effect=effect[0].lower(), effect2=effect[1:]) + (tr('\n\nWhat it is: {about}', about=about) if about else ''))
            folds, count = {}, {}
            for x in mine:
                for k in range(len(x['under'])):
                    count[x['under'][:k + 1]] = count.get(x['under'][:k + 1], 0) + 1
            for x in mine:
                home = top
                for k in range(len(x['under'])):        # fold-outs inside the group: mod, then its group
                    key = x['under'][:k + 1]
                    if key not in folds:
                        fo = folds[key] = QTreeWidgetItem([f'{key[-1]} ({count[key]})'])
                        fo.setFlags(fo.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
                        fo.setData(0, ROLE, '|'.join((kind,) + key))
                        what = (tr('The mod whose installer these options are in'), tr('The group in the installer'))[min(k, 1)]
                        fo.setToolTip(0, f'{key[-1]}\n' + tr('{what}. Tick it to pick everything under it.', what=what))
                        home.addChild(fo)
                    home = folds[key]
                it = QTreeWidgetItem([x['name'], x['when'], size_text(x['size'])])
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(0, Qt.CheckState.Unchecked)
                it.setData(0, ROLE, x)
                it.setToolTip(0, '\n\n'.join(s for s in ('\n'.join(s for s in (x['name'], x['detail']) if s), memory.meaning(x), x['path']) if s))
                home.addChild(it)
            t.addTopLevelItem(top)
            self._open.append((top, bool(q) or bool(keep) and kind in keep))
            self._open += [(fo, bool(q) or bool(keep) and fo.data(0, ROLE) in keep) for fo in folds.values()]

    def _fill_right(self, got, q, keep):
        t = self.right.list
        for kind, title in TYPES.items():
            mine = [x for x in got if x['kind'] == kind and self._match(q, title, x)]
            if kind != 'orders':                        # those are newest first already
                mine.reverse()
            mine.sort(key=lambda x: x['when'], reverse=True)
            if not mine:
                continue
            top = self.right.group(f'{title} ({len(mine)})', kind, sum(x['size'] or 0 for x in mine))
            effect = memory.KINDS[kind][1]
            top.setToolTip(0, tr('If you clear it: {effect}{effect2}', effect=effect[0].lower(), effect2=effect[1:]))
            for x in mine:
                word, ok = self.can(x)
                it = QTreeWidgetItem([x['name'], x['detail'], x['when'][:16], size_text(x['size']), word])
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(0, Qt.CheckState.Unchecked)
                it.setData(0, ROLE, x)
                it.setForeground(4, QBrush(QColor(GREEN if ok else GREY)))
                it.setToolTip(0, x['name'])
                it.setToolTip(1, x['detail'] + (f'\n{x["rel"]}' if 'rel' in x else ''))
                it.setToolTip(4, WHY[x['cant']][1] if x.get('cant') else tr('Select it and press the button below, or double-click it. It asks first'))
                top.addChild(it)
            t.addTopLevelItem(top)
            self._open.append((top, keep is None or bool(q) or kind in keep))

    # ---- using a backup
    def can(self, x):
        """(what the last column says, is there something to do)"""
        if x.get('cant'):
            return WHY[x['cant']][0], False
        return {'orders': tr('Go back'), 'forms': tr('Put back'), 'copies': tr('Put back') if x.get('state') in ('changed', 'missing') else tr('Pick a version')}.get(x['kind'], tr('Undo')), True

    def _about(self):
        x, e = self.right.current(), html.escape
        self.b_use.setVisible(x is not None)
        self.b_versions.setVisible(bool(x and x['kind'] == 'copies' and x.get('state') in ('changed', 'missing')))
        self.right.note.setText('')
        if x is None:
            self.right.about.setText(f'<span style="color:{GREY}">' + tr('Select a line to see what it can bring back.') + '</span>')
            return
        _word, ok = self.can(x)
        self.b_use.setEnabled(ok)
        k, text = x['kind'], ''
        if k in ('changes', 'updates'):
            c = x['change']
            parts = [t for n, t in ((len(c.get('replaced') or []), tr('{n} replaced', n=len(c.get('replaced') or []))), (len(c.get('added') or []), tr('{n} added', n=len(c.get('added') or []))),
                                    (len(c.get('removed') or []), tr('{n} removed', n=len(c.get('removed') or [])))) if n]
            text = tr('Files: {parts}.', parts=', '.join(parts)) + ' '
            text += WHY[x['cant']][1] if x.get('cant') else tr('Undoing puts the mod back to how it was before this.')
            if x.get('newer') and not x.get('cant'):
                text += ' ' + tr('Newer changes to this mod are undone first, and it asks.')
            self.b_use.setText(tr('Undo this update') if k == 'updates' else tr('Undo this change'))
            self.b_use.setToolTip(tr('Puts the old files back, and takes out the ones that were added. It asks first'))
        elif k == 'orders':
            text = WHY[x['cant']][1] if x.get('cant') else tr('Your load order from then. The one you have now is saved first.')
            self.b_use.setText(tr('Go back to this order'))
            self.b_use.setToolTip(tr('Shows how many plugins would move, and asks first'))
        elif k == 'forms':
            text = WHY[x['cant']][1] if x.get('cant') else tr('The plugin from before it was converted. Putting it back replaces the converted one.')
            self.b_use.setText(tr('Put the original back'))
            self.b_use.setToolTip(tr('Replaces the converted plugin with the exact file you had before. It asks first'))
        else:
            text = {'same': tr('Your copy is in use. The older versions are here if you want to go back.'), 'changed': tr('Something else changed this file. Putting your copy back replaces it, and that file is kept too.'),
                    'missing': tr('This file isn\'t in the mod any more. You can put your copy back.')}.get(x.get('state'), tr('Older versions of this file.'))
            put = x.get('state') in ('changed', 'missing')
            self.b_use.setText(tr('Put my copy back') if put else tr('Pick a version…'))
            self.b_use.setToolTip(tr('Puts your copy of this file into the mod. The file that\'s there now is backed up first') if put else self.b_versions.toolTip())
        more = f' <a style="color:#6cb6ff" href="files">{tr("Show the files")}</a>' if k in ('changes', 'updates') else ''
        self.right.about.setText(f'<b>{e(x["name"])}</b>: {e(text)}{more}')

    def use(self):
        x = self.right.current()
        if not x or not self.can(x)[1]:
            return
        k = x['kind']
        if k in ('changes', 'updates'):
            self.p.revert_change(x['mod'], x['change'])
        elif k == 'orders':
            self.win._load_back(x['order'])
        elif k == 'forms':
            self.win._form_back({'item': x['item'], 'path': x['file'], 'name': x['item']['name'], 'mod': x['item']['mod'], 'state': forms.state(x['file'], x['item'])})
        elif x.get('state') in ('changed', 'missing'):
            return self._put_copy(x)
        else:
            return self.versions()
        self.opened()

    def _put_copy(self, x):
        if QMessageBox.question(self, tr('Put my copy back'), tr('Put your copy of {file} back into {mod}?\n\nThe file that\'s there now is backed up first.', file=x['rel'], mod=x['mod'])) != QMessageBox.StandardButton.Yes:
            return
        try:
            editor.Backups.at(x['path']).put_back(x['file'])
        except OSError as e:
            QMessageBox.warning(self, tr('Put my copy back'), tr('Couldn\'t replace:\n\n') + f'{x["rel"]} ({e.strerror or e})')
            return
        self.p._history.add(tr('Put your copy of a config file back'), [f'{x["mod"]}: {x["rel"]}'])
        self.p.refresh_edited([x['mod']])
        self.opened()

    def versions(self):
        x = self.right.current()
        if x and x['kind'] == 'copies':
            if not os.path.isfile(x['file']):
                QMessageBox.information(self, tr('Pick a version'), tr('This file isn\'t in the mod any more, so the editor can\'t open it. Put your copy back first.'))
                return
            self.win.open_editor(x['file'], x['mod'], x['rel'])
            self.opened()

    def show_files(self):
        x = self.right.current()
        if not x or 'change' not in x:
            return
        d = QDialog(self)
        d.setWindowTitle(tr('Files: {mod}', mod=x['mod']))
        lay = QVBoxLayout(d)
        lay.addWidget(QLabel(f'<b>{html.escape(x["mod"])}</b> · {html.escape(x["detail"])} · {x["when"]}'))
        t = QPlainTextEdit()
        t.setReadOnly(True)
        t.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        out = []
        for k, head in (('replaced', tr('Replaced')), ('added', tr('Added')), ('removed', tr('Removed'))):
            files = sorted((f.replace('\\', '/') for f in x['change'].get(k) or []), key=str.lower)
            if files:
                out.append(f'{head} ({len(files)})\n' + '\n'.join('  ' + f for f in files))
        t.setPlainText('\n\n'.join(out))
        lay.addWidget(t, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        b = QPushButton(tr('Close'))
        b.setToolTip(tr('Close this list'))
        b.clicked.connect(d.accept)
        row.addWidget(b)
        lay.addLayout(row)
        d.resize(720, 460)
        d.exec()

    # ---- clearing
    def clear(self, panel):
        got = panel.picked()
        if not got:
            return
        if self.p.scanning():
            QMessageBox.information(self, tr('Clear'), tr('A scan is still running. Try again when it\'s done.'))
            return
        lines, own = [], False
        for kind, (title, effect, mine) in memory.KINDS.items():
            n = sum(1 for x in got if x['kind'] == kind)
            if n:
                lines.append(f'<li><b>{title}: {n}</b><br>{effect}</li>')
                own = own or mine
        box = QMessageBox(self)
        box.setWindowTitle(tr('Clear'))
        box.setIcon(QMessageBox.Icon.Warning if own else QMessageBox.Icon.Question)
        box.setText(tr('<b>Clear these?</b><ul>') + ''.join(lines) + tr('</ul>Your mods and downloads are not deleted. '
                       'Cleared files go to the recycle bin. Single entries (choices, tags, ignored options, favourites) are '
                       'removed for good.'))
        yes = box.addButton(tr('Clear {n}', n=len(got)), QMessageBox.ButtonRole.DestructiveRole)
        no = box.addButton(tr('Cancel'), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(no)
        box.exec()
        if box.clickedButton() is not yes:
            return
        bad, done = [], {}
        for x in got:
            try:
                x['remove']()
                done[x['kind']] = done.get(x['kind'], 0) + 1
            except Exception as e:
                bad.append(f'{x["name"]}: {e}')
        if done:
            self.p._history.add(tr('You cleared things the plugin remembered'), [f'{memory.KINDS[k][0]}: {n}' for k, n in done.items()])
        w = self.win
        w._stale |= {w.TAB_FOMODS, w.TAB_ALL, w.TAB_PREFS, w.TAB_CONFIGS, w.TAB_UPDATES}
        self.opened()
        if 'copies' in done:
            c = getattr(self.p, '_content', None)
            self.p.refresh_edited(sorted(c._edited) if c is not None else [])
        panel.note.setText(tr('Done: cleared {n}.', n=sum(done.values())))
        if {'tags', 'ignored', 'choices', 'index'} & set(done):
            w._overrides_done = False
            self.p._rescan_async(lambda todo: setattr(self.p, '_known_todo', todo), full='index' in done)
        if bad:
            QMessageBox.warning(self, tr('Clear'), tr('Couldn\'t clear these, so they\'re still there:\n\n') + '\n'.join(bad[:15]))

    # ---- the line on top
    def _say_free(self):
        s = self._scan or {}
        n = sum(x['size'] - x['after'] for x in s.get('changes', []) if not x['packed'])
        self._say_total()
        self.free.setText(tr('<span style="color:#7ddc8a">≈ {size} can go</span>', size=size_text(n)) if n >= 1024 else '')

    # NOTE: The total turns red over the size you picked. The tooltip says why, and what takes the most space.
    # More: docs/how-it-was-made/storage.md#total-memory
    def _say_total(self):
        from . import UI_STATE
        at, size = UI_STATE.get('warn_at', release.WARN_AT), self._total
        over = bool(at) and size > at * release.MB
        self.total.setText(tr('Total memory:') + (f' <b style="color:#ff6b6b">⚠ {size_text(size)}</b>' if over else f' <b>{size_text(size)}</b>'))
        big = [tr('{what}: {size}', what=memory.KINDS[k][0], size=size_text(n)) for k, n in sorted(self._big.items(), key=lambda x: -x[1])[:3] if n]
        out = [tr('You have exceeded {limit} of memory. This can run the chance of pages loading slower.', limit=release.limit_text(at)) if over else
               tr('Everything the plugin has saved on your disk.')]
        if big:
            out.append(tr('What takes the most space:') + '\n' + '\n'.join('• ' + x for x in big))
        out.append(tr('Click to set the limit.'))
        self.total.setToolTip('\n\n'.join(out))

    def set_limit(self):
        """A click on the total: over which size it turns red."""
        from . import UI_SAVE, UI_STATE
        at, m = UI_STATE.get('warn_at', release.WARN_AT), QMenu(self)
        head = m.addAction(tr('Turn red over:'))
        head.setEnabled(False)
        acts = {}
        for n in sorted(set(release.WARN) | {at}, key=lambda n: n or 10 ** 9):
            a = m.addAction(release.limit_text(n))
            a.setCheckable(True)
            a.setChecked(n == at)
            acts[a] = n
        m.addSeparator()
        other = m.addAction(tr('Another size…'))
        a = m.exec(self.total.mapToGlobal(self.total.rect().bottomLeft()))
        if a is None or a is not other and a not in acts:
            return
        if a is other:
            n, ok = QInputDialog.getInt(self, tr('Total memory'), tr('Turn red over how many MB?'), at or release.WARN_AT, 1, 1000000)
            if not ok:
                return
        else:
            n = acts[a]
        UI_STATE['warn_at'] = n
        if UI_SAVE[0]:
            UI_SAVE[0]()
        self._say_total()

    def release(self):
        from . import UI_SAVE, UI_STATE

        def save():
            if UI_SAVE[0]:
                UI_SAVE[0]()
        dlg = release.ReleaseDialog(self, self.p, UI_STATE, save)
        if dlg.exec():
            before, after, bad = dlg.result
            self.win._stale |= {self.win.TAB_FOMODS, self.win.TAB_UPDATES}
            self.opened()
            self.left.note.setText(tr('✓ Released: {before} → {after}', before=release.size_text(before), after=release.size_text(after)))
            if bad:
                QMessageBox.warning(self, tr('Release space'), tr('Couldn\'t release these, so they\'re still as they were:\n\n') + '\n'.join(bad[:15]))
```

</details>

**`MemoryPage._say_total`**: The total turns red over the size you picked. The tooltip says why, and what takes the most space. [Lines 480 to 491](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memorypage.py#L480-L491)

```python
def _say_total(self):
    from . import UI_STATE
    at, size = UI_STATE.get('warn_at', release.WARN_AT), self._total
    over = bool(at) and size > at * release.MB
    self.total.setText(tr('Total memory:') + (f' <b style="color:#ff6b6b">⚠ {size_text(size)}</b>' if over else f' <b>{size_text(size)}</b>'))
    big = [tr('{what}: {size}', what=memory.KINDS[k][0], size=size_text(n)) for k, n in sorted(self._big.items(), key=lambda x: -x[1])[:3] if n]
    out = [tr('You have exceeded {limit} of memory. This can run the chance of pages loading slower.', limit=release.limit_text(at)) if over else
           tr('Everything the plugin has saved on your disk.')]
    if big:
        out.append(tr('What takes the most space:') + '\n' + '\n'.join('• ' + x for x in big))
    out.append(tr('Click to set the limit.'))
    self.total.setToolTip('\n\n'.join(out))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/memorypage.py)

</details>

<details><summary><code>patcher.py</code> (1 part)</summary>

**`pack`**: A backup becomes one zip. The folder is only deleted after every file in the zip has been read back and is the same. [Lines 277 to 316](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/patcher.py#L277-L316)

```python
def pack(changes, mod, change):
    """Returns how many bytes that freed. Raises if anything is off, and then the folder is still there."""
    with LOCK:
        folder, size, done = backup_of(changes, mod, change)
        if done or not folder:
            return 0
        to, times = folder + '.zip', {}
        try:
            with zipfile.ZipFile(to + '.tmp', 'w', zipfile.ZIP_DEFLATED, compresslevel=6, strict_timestamps=False) as z:
                for r, _ds, fs in os.walk(folder):
                    for f in fs:
                        p = os.path.join(r, f)
                        rel = os.path.relpath(p, folder).replace(os.sep, '/')
                        z.write(p, rel)
                        times[rel] = os.stat(p).st_mtime
                z.writestr(TIMES, json.dumps(times))
            with zipfile.ZipFile(to + '.tmp') as z:
                for rel in times:
                    with z.open(rel) as a, open(os.path.join(folder, *rel.split('/')), 'rb') as b:
                        while True:
                            x, y = a.read(1 << 20), b.read(1 << 20)
                            if x != y:
                                raise RuntimeError(f'{rel}: not the same in the zip')
                            if not x:
                                break
            left = os.path.getsize(to + '.tmp')
            if left >= size:                            # already as small as it gets
                os.remove(to + '.tmp')
                return 0
            os.replace(to + '.tmp', to)
        except BaseException:
            try:
                os.remove(to + '.tmp')
            except OSError:
                pass
            raise
        shutil.rmtree(folder, ignore_errors=True)
        _sizes.pop(folder, None)
        engine.act('write', to, f'Packed a backup of {mod} ({len(times)} files, {size} -> {left} bytes)')
        return size - left
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/patcher.py)

</details>

<details><summary><code>release.py</code> (2 parts)</summary>

**`scan`**: What there is, and how much of it could go. Nothing is changed here, and it runs beside Mod Organizer. [Lines 83 to 121](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/release.py#L83-L121)

```python
def scan(tool, keep_names=(), guesses=True):
    """keep_names: downloads that installed mods came from. Their index is needed for Swap, also when the download is gone."""
    saving.now()
    s = {'changes': [], 'versions': [], 'orders': [], 'logs': [], 'gone': [], 'total': 0}
    for mod in tool._changes.mods():
        for c in tool._changes.list(mod):
            if c.get('kind') != 'patch':
                continue
            path, n, done = patcher.backup_of(tool._changes, mod, c)
            if path:
                s['changes'].append({'mod': mod, 'change': c, 'path': path, 'size': n, 'packed': done, 'time': c.get('time', ''),
                                     'after': n if done or not guesses else guess(path, n)})
                s['total'] += n
    base = os.path.join(tool._data_dir, editor.FOLDER)
    for m in os.listdir(base) if os.path.isdir(base) else []:
        for f in os.listdir(os.path.join(base, m)) if os.path.isdir(os.path.join(base, m)) else []:
            d = os.path.join(base, m, f)
            try:
                bk = editor.Backups.at(d)
                mine, sizes = bk.mine(), {}
                for n in os.listdir(d):
                    sizes[n] = os.path.getsize(os.path.join(d, n))
            except OSError:
                continue
            s['total'] += sum(sizes.values())
            s['versions'].append((d, [(e['file'], sizes.get(e['file'], 0)) for e in mine]))
    s['orders'] = [(x, len(json.dumps(x, ensure_ascii=False))) for x in tool.orders.items]
    for p, history in ((tool._history.path, True), (tool._activity.path, False)):
        s['logs'].append((p, history, _log_days(p, history)))
    here = {n.lower() for n in _names(tool)} | {n.lower() for n in keep_names if n}
    cache = tool._store.cache
    s['gone'] = [(k, cache.size(k)) for k in cache if not k.startswith('__') and k.rsplit('|', 1)[0].lower() not in here]
    for p in (tool._store.cache_path, tool._results_path, tool.edits.path, tool.answers.path, tool.orders.path, tool._history.path, tool._activity.path, crashlog.path()):
        try:
            s['total'] += os.path.getsize(p)
        except (OSError, TypeError):
            pass
    s['total'] += patcher._bytes(tool.form_log.root)
    return s
```

**`by_itself`**: Only if you ticked it: when everything together is over your limit, your last choices are done once more. [Lines 285 to 298](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/release.py#L285-L298)

```python
def by_itself(tool, ui):
    o = options(ui)
    if not o['auto'][0]:
        return
    names = came_from(tool)

    def found(s):
        if not s or s['total'] < o['auto'][1] * MB:
            return
        got = picked(s, o)
        if freed(got, o) < MB:
            return                                      # nothing worth doing
        Job(tool, got, o, lambda *_a: None, lambda bad: tool.run_bg(lambda: scan(tool, names, False)['total'], lambda t: log(tool, s['total'], t or 0, bad, True)))
    tool.run_bg(lambda: scan(tool, names), found)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/release.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
