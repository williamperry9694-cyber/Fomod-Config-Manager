# How it was made: Storage: nothing hidden

<!-- navigator -->

| ← [Wrong tags and reports](wrong-tags.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Form converter (experimental)](../form-converter.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Files it uses](#files-it-uses) · [History](#history) · [Memory and Backups](#memory-and-backups) · [Two panels](#two-panels) · [Total memory](#total-memory) · [Release space](#release-space) · [Crash log](#crash-log) · [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · **Storage: nothing hidden** (you are here) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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

> **Coming with the next update.**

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
| [Files it uses](#files-it-uses) | [`Activity`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2065-L2135)<br><sub>engine.py</sub> | The list of every file the plugin touches. Things that happen thousands of times become one line. |
|  | [`act`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2143-L2147)<br><sub>engine.py</sub> | Everything that reads or writes a file calls this, so the list in the Storage tab is complete. |
| [History](#history) | [`PatchWatchDialog._fill_history`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4314-L4349)<br><sub>\_\_init\_\_.py</sub> | Every file is in the history. A long list stops with "… and 2 more", and a click shows the rest. |
|  | [`History`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2000-L2028)<br><sub>engine.py</sub> | The history is a plain text file, newest entry first, so you can read it without the plugin. |
|  | `whole` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>histview.py</sub> | Until this was added, a list stopped after 25 files. The change itself was saved with all of them, so an old entry gets the full list from there: the change with the same mod, and the same first files. |
| [Memory and Backups](#memory-and-backups) | [`trash`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/memory.py#L92-L99)<br><sub>memory.py</sub> | Clearing means the recycle bin. If that fails, nothing is deleted. |
|  | [`items`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/memory.py#L126-L270)<br><sub>memory.py</sub> | Lists everything the plugin has saved, with what you'd lose if you clear it. |
| [Total memory](#total-memory) | `PatchWatchDialog._say_total` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The total turns red over the size you picked. The tooltip says why, and what takes the most space. |
| [Release space](#release-space) | [`PatchWatchDialog._build_memory`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4072-L4101)<br><sub>\_\_init\_\_.py</sub> | Everything the plugin has saved, and how much of it could be packed. |
|  | `pack` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>patcher.py</sub> | A backup becomes one zip. The folder is only deleted after every file in the zip has been read back and is the same. |
|  | `scan` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>release.py</sub> | What there is, and how much of it could go. Nothing is changed here, and it runs beside Mod Organizer. |
|  | `by_itself` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>release.py</sub> | Only if you ticked it: when everything together is over your limit, your last choices are done once more. |
| [Crash log](#crash-log) | [`clean_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L26-L27)<br><sub>crashlog.py</sub> | Takes your Windows user name out, so you can share the text. |
|  | [`log`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L48-L75)<br><sub>crashlog.py</sub> | Writes an error down, with the last things the plugin did before it. |
|  | [`_ours`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L87-L92)<br><sub>crashlog.py</sub> | Only errors from this plugin's own code are logged. |
| [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) | [`step`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L45-L53)<br><sub>crashcatch.py</sub> | Writes each click down at once. After a crash it would be too late. |
|  | [`start`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L83-L98)<br><sub>crashcatch.py</sub> | Lets Python itself write down what was running, at the very moment of a crash. |
|  | [`judge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L133-L159)<br><sub>crashcatch.py</sub> | Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it. |
|  | [`last_crash`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L168-L183)<br><sub>crashcatch.py</sub> | At the next start: reads what was written down, and says something only if it points here. |

<!-- /code -->

<!-- timeline -->

## Timeline

11 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | The Storage tab and the activity log | A plugin that touches your mods should show what it does |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | History and activity log get a page for each day, and a search | The list got long within a day |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Its own crash log | "It gave an error" isn't enough to find one |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | What it remembers, with clean-up | If it saves something, you should be able to clear it |
| [Dec&nbsp;23,&nbsp;13:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/68d0737?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Plain steps, and a box that says what you'd lose | Clearing something shouldn't be a gamble |
| [Dec&nbsp;23,&nbsp;13:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/18145b9) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Tags fold up by mod and group | Long lists were hard to read |
| [Dec&nbsp;23,&nbsp;22:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f5ccd34?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | If the plugin crashes Mod Organizer, it says so at the next start and helps you report it | A crash leaves nothing in a normal log |
| Dec&nbsp;25,&nbsp;00:40 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | "What it remembers" is its own page now: Memory and Backups | Nobody looks for their backups under Storage |
| Dec&nbsp;25,&nbsp;01:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The history has every file now, and long lists open with a click | It stopped after 25 files with "… and 2 more" |
| Dec&nbsp;25,&nbsp;01:20 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Release space: packs backups, and lets go of the oldest | Clearing everything was the only way to make it smaller |
| Dec&nbsp;25,&nbsp;01:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Total memory: turns red over a size you pick, and says what to do | So you see it before it gets too big |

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

<details><summary><code>__init__.py</code> (2 parts)</summary>

**`PatchWatchDialog._build_memory`**: Everything the plugin has saved, and how much of it could be packed. [Lines 4072 to 4101](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4072-L4101)

```python
def _build_memory(self):
    w = QWidget()
    l = QVBoxLayout(w)
    l.setContentsMargins(0, 0, 0, 0)
    l.addWidget(self._intro(
        tr('<b>This is everything the plugin has saved. You can clear any of it.</b><br>'
           '<b>1.</b> Tick a line, or tick a group to pick everything in it. Ticking only marks it: nothing is cleared yet.<br>'
           '<b>2.</b> Press <b>Clear ticked…</b>. You see what you\'d lose, and it asks before it does anything.<br>'
           '<b>Safe to know:</b> your mods and downloads are never deleted. Cleared files go to the recycle bin, so you can get '
           'them back. Single entries (choices, tags, ignored options, favourites) are removed for good.')))
    self.msearch = self._search(self._fill_memory, tr('mod, file or option…'))
    l.addWidget(self.msearch)
    self.mem = make_tree([tr('What'), tr('Details'), tr('Last changed'), tr('Size')], stretch=(0, 1), name='mem_list',
                         mins={2: 130, 3: 80})
    self.mem.itemChanged.connect(lambda it, c: self._mem_ticked())
    l.addWidget(self.mem, 1)
    self.m_effect = QLabel()
    self.m_effect.setWordWrap(True)
    self.m_effect.setStyleSheet('QLabel { background: #5a3a10; color: #ffd9a0; padding: 6px; border-radius: 3px; }')
    self.m_effect.hide()
    l.addWidget(self.m_effect)
    self.m_note = QLabel()
    b1 = QPushButton(tr('Open folder'))
    b1.setToolTip(tr('Open the folder where the selected line is kept'))
    b1.clicked.connect(self._mem_open)
    self.b_forget = QPushButton(tr('Clear ticked…'))
    self.b_forget.setToolTip(tr('Clear what you ticked. It shows what you\'d lose and asks first.'))
    self.b_forget.clicked.connect(self._mem_forget)
    l.addLayout(self._bar(self.m_note, b1, self.b_forget))
    return w
```

**`PatchWatchDialog._fill_history`**: Every file is in the history. A long list stops with "… and 2 more", and a click shows the rest. [Lines 4314 to 4349](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4314-L4349)

```python
def _fill_history(self):
    words = self.hsearch.text().lower().split()
    days = [(d, [e for e in es if all(w in f'{d} {e[0]} {e[1]}'.lower() for w in words)])
            for d, es in engine.history_days(self.p._history.read())]
    self.hday.set_days([(d, len(es)) for d, es in days if es or not words or d == self.hday.day()],
                       *((lambda n: tr('{n} match{es}', n=n, es='es' * (n != 1)),) if words else ()))
    day = self.hday.day()
    show = [(d, es) for d, es in days if es and day in ('all', d)]
    total, out, left = sum(len(es) for _d, es in show), [], 400
    for d, es in show:
        if left <= 0:
            break
        out.append(f'# {engine.day_name(d)}\n')
        for t, body in es[:left]:
            # a heading that ends in a folder ("...Distributor\\") would otherwise swallow its closing **
            out.append(f'### {t}\n' + re.sub(r'\\(\*\*)$', r'\\\\\1', body, flags=re.M) + '\n')
        left -= len(es)
    if left < 0:
        out.append(tr('*Showing the newest 400 of {total}. Pick a day or search to see the rest.*', total=total))
    text = '\n'.join(out) or (tr('*Nothing found.*') if words else tr('*No history yet.*'))
    if text != getattr(self, '_hist_text', None):
        self._hist_text = text
        self.hist.setMarkdown(text)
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

Not out yet: `PatchWatchDialog._say_total`. The code shows up here with the next update.

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py)

</details>

<details><summary><code>crashcatch.py</code> (4 parts)</summary>

**`step`**: Writes each click down at once. After a crash it would be too late. [Lines 45 to 53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L45-L53)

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

**`start`**: Lets Python itself write down what was running, at the very moment of a crash. [Lines 83 to 98](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L83-L98)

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

**`judge`**: Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it. [Lines 133 to 159](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L133-L159)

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

**`last_crash`**: At the next start: reads what was written down, and says something only if it points here. [Lines 168 to 183](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py#L168-L183)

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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashcatch.py)

</details>

<details><summary><code>crashlog.py</code> (3 parts)</summary>

**`clean_paths`**: Takes your Windows user name out, so you can share the text. [Lines 26 to 27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L26-L27)

```python
def clean_paths(text):
    return re.sub(r'(?i)([a-z]:[\\/]+users[\\/]+)[^\\/\n"\']+', r'\1(you)', str(text))
```

**`log`**: Writes an error down, with the last things the plugin did before it. [Lines 48 to 75](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L48-L75)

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

**`_ours`**: Only errors from this plugin's own code are logged. [Lines 87 to 92](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py#L87-L92)

```python
def _ours(tb):
    while tb is not None:
        if os.path.normcase(os.path.abspath(tb.tb_frame.f_code.co_filename)).startswith(HERE + os.sep):
            return True
        tb = tb.tb_next
    return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/crashlog.py)

</details>

<details><summary><code>engine.py</code> (3 parts)</summary>

**`History`**: The history is a plain text file, newest entry first, so you can read it without the plugin. [Lines 2000 to 2028](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2000-L2028)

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

**`Activity`**: The list of every file the plugin touches. Things that happen thousands of times become one line. [Lines 2065 to 2135](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2065-L2135)

<details><summary>Show all 71 lines</summary>

```python
class Activity:
    """Every file Fomod & Config Manager reads or writes: kept in memory for the Storage tab and appended to a
    Markdown log file. `log` writes a line; `seen` only updates last-read/last-write times."""

    def __init__(self, path, title):
        self.path = path
        self.title = title
        self.lock = _threading.Lock()
        self.entries = []          # this session, oldest first: (time, action, target, detail)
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
            if len(self.entries) > 5000:
                del self.entries[:1000]
            try:
                new = not os.path.exists(self.path)
                with open(self.path, 'a', encoding='utf-8') as f:
                    if new:
                        f.write(f'# Fomod & Config Manager Activity — {self.title}\n\nEvery file Fomod & Config Manager read or '
                                f'wrote (oldest first).\n\n| Time | Action | Target | Detail |\n|---|---|---|---|\n')
                    f.write('| ' + ' | '.join(str(x).replace('|', '/').replace('\n', ' ') for x in e) + ' |\n')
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

**`act`**: Everything that reads or writes a file calls this, so the list in the Storage tab is complete. [Lines 2143 to 2147](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L2143-L2147)

```python
def act(action, target, detail=''):
    if ON_ACT:
        ON_ACT(action, target, detail)
    if ACTIVITY is not None:
        ACTIVITY.log(action, target, detail)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py)

</details>

<details><summary><code>memory.py</code> (2 parts)</summary>

**`trash`**: Clearing means the recycle bin. If that fails, nothing is deleted. [Lines 92 to 99](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/memory.py#L92-L99)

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

**`items`**: Lists everything the plugin has saved, with what you'd lose if you clear it. [Lines 126 to 270](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/memory.py#L126-L270)

<details><summary>Show all 145 lines</summary>

```python
def items(tool, ui_state, ui_save):
    """[{'kind', 'name', 'detail', 'when', 'size', 'path', 'remove'}]"""
    out, data, store = [], tool._data_dir, tool._store

    def add(kind, name, detail, remove, path='', when='', size=None, under=(), tag=''):
        """under: names of the fold-outs this line sits in, inside its group."""
        out.append(dict(kind=kind, about=(name, detail), name=tr(name) if kind in ('window', 'index', 'logs') else name, detail=tr(detail), remove=remove, path=path, when=when, size=size, under=under, tag=tag))

    def rewrite(path, value):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(value, f, indent=1, ensure_ascii=False)
        engine.act('write', path, 'You cleared an entry')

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
                add('copies', f'{m}: {f.replace("__", "/")}', ' + '.join(
                    ([tr('your copy')] if c.copy else []) + ([tr('{n} older version{s}', n=n, s="s" * (n != 1))] if n else [])),
                    c.remove, p, _when(p), _size(p))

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
        p, n = tool._changes.dir(mod), len(tool._changes.list(mod))
        add('changes', mod, tr('{n} change{s}', n=n, s="s" * (n != 1)), lambda p=p: trash(p), p, _when(p), _size(p))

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
    for x in tool.form_log.items:
        p = tool.form_log.folder(x)
        add('forms', f'{x["mod"]}: {x["name"]}', tr('form {v_from} → {to}', v_from=x["from"], to=x["to"]), lambda x=x: forget_form(x), p, x['time'],
            _size(p) if os.path.isdir(p) else 0)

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

    def forget_ui(fn):
        fn()
        if ui_save[0]:
            ui_save[0]()
    if ui_state.get('columns') or ui_state.get('hidden'):
        add('window', 'Column widths', tr('and hidden columns, in {n} tables (seen after a restart)', n=len(set(ui_state["columns"]) | set(ui_state.get("hidden", {})))),
            lambda: forget_ui(lambda: (ui_state['columns'].clear(), ui_state.get('hidden', {}).clear())), tool._ui_path)
    for m in sorted(ui_state.get('favorites', []), key=str.lower):
        add('window', f'★ {m}', 'favourite', lambda m=m: forget_ui(lambda: ui_state['favorites'].remove(m)), tool._ui_path)

    for x in list(tool.orders.items):
        add('orders', f'{x["time"][:16]} · {tr(x["label"])}', tr('{n} plugins, profile {profile}', n=len(x["order"]), profile=x["profile"]),
            lambda x=x: (tool.orders.items.remove(x), tool.orders.save()), tool.orders.path, x['time'])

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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/memory.py)

</details>

The parts in `histview.py` and `patcher.py` and `release.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
