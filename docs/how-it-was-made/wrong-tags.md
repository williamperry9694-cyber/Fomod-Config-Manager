# How it was made: Wrong tags and reports

<!-- navigator -->

| ← [Load order](load-order.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Storage: nothing hidden](storage.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Your tag wins](#your-tag-wins) · [One report for all of them](#one-report-for-all-of-them) · [How reports are sent](#how-reports-are-sent) · [What a report turns into](#what-a-report-turns-into) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · **Wrong tags and reports** (you are here) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** you fix a tag for yourself first, and one click tells me, with everything needed to fix it for everyone.

## The idea

The tags are worked out by rules, and rules get some installers wrong (see [what counts as a patch](fomods-tab.md#what-counts-as-a-patch)). Waiting for an update to fix one tag isn't fair to you. And "a tag is wrong somewhere" isn't enough to fix it.

## Your tag wins

Right-click a tag and pick the right one. It's saved for that option in that mod, and it goes before every rule, also in later scans and in the other tabs.

![Right-click a tag, pick the right one, and report them all](../images/report-steps.png)

*From wrong tag to report, in the real installer.*

## One report for all of them

Each change is noted with what the rule said, what you said, and what the option needs. Before you install, the summary page offers to send them together. If you change your mind about a tag, only the last one counts, and tags you already reported aren't sent twice.

## How reports are sent

There's no server, and the plugin sends nothing by itself. The button opens a **new GitHub issue in your browser with the text already filled in**. You see all of it, you can change it, and it's only sent when you submit it.

![A GitHub issue with everything filled in except what happened](../images/making/report-text.png)

*Mock-up. The installer is made up. The fields are the ones the plugin fills in.*

- The text is also copied, in case the browser cuts it off. If it's too long for a link, you're asked to paste it.
- Your Windows user name is taken out of paths.
- From the config editor, the report has the file's name and the line you're on, never what's in the file.

**The kind of problem is filled in from what you were doing.** Reporting from the installer with an option selected adds that option and its tag. If the plugin just ran into an error, that's added too, from its [crash log](storage.md#crash-log).

## What a report turns into

**The more reports people send, the better the rules get.** Each one shows a case the rules haven't met yet, and a fix for one installer often helps with others that are written the same way.

The rule gets fixed, and the case is added to the tests so it stays fixed. Sometimes a case shows that a tag was missing. That's how "Other one picked", "Covered", "Add-on" and "Read first" came to be while this was built: "Needs patch" was wrong there, and none of the other tags fit either.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Your tag wins](#your-tag-wins) | [`Store.set_override`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L335-L345)<br><sub>engine.py</sub> | Saves the tag you picked, for that option in that mod. |
|  | [`InstallerDialog._opt_menu`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1257-L1299)<br><sub>installer.py</sub> | Right-click on a tag: pick the right one. It's saved and goes before every rule. |
|  | [`InstallerDialog._chip_key`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1364-L1371)<br><sub>installer.py</sub> | The tag you see: yours if you set one, otherwise the one the rules picked. |
| [One report for all of them](#one-report-for-all-of-them) | [`Store.queue_report`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L364-L377)<br><sub>engine.py</sub> | Keeps a changed tag for the next report. If you change your mind, only the last one counts. |
|  | [`InstallerDialog._report_tags`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1325-L1362)<br><sub>installer.py</sub> | Puts all the tags you changed in one report, so ten fixes don't become ten reports. |
| [How reports are sent](#how-reports-are-sent) | [`clean_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/crashlog.py#L24-L25)<br><sub>crashlog.py</sub> | Takes your Windows user name out, so you can share the text. |
|  | [`open_issue`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/report.py#L29-L59)<br><sub>report.py</sub> | Opens a GitHub page in your browser with the report filled in. Nothing is sent until you submit it there. |

<!-- /code -->

<!-- timeline -->

## Timeline

3 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;22:21](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/fcc7db2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Right-click to say whether something is a patch, and report it on GitHub | Rules will always get some installers wrong |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | You can pick any tag, and report all your changes at once from the summary page | One report for ten tags is better than ten reports |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A report button in every main window, with the kind of problem filled in | The plugin already knows what you were looking at |

<!-- /timeline -->

## What isn't certain

- A tag you set is only right for your setup. It isn't checked.
- A report doesn't promise a fix: some installers don't give enough to go on.
- The page needs a GitHub account to send a report.

**What it's meant to do:** Let you fix a tag for yourself right away, and make it easy to fix for everyone.

**What to expect:** Your tag stays until you change it. A clear report can lead to a better rule in a later version.

---

Code: [`report.py`](../../fomod_config_manager/report.py) · [`installer.py`](../../fomod_config_manager/installer.py) · [`crashlog.py`](../../fomod_config_manager/crashlog.py)

[← All features](README.md) · [Main page](../../README.md)
