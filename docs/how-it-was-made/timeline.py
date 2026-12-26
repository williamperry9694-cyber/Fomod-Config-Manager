#!/usr/bin/env python3
"""Every build of the plugin, written down once. Run this file to rebuild TIMELINE.md, and the timeline and navigator on
each feature's page:   python3 docs/how-it-was-made/timeline.py

To add a build, add a line to BUILDS: (feature, 'day hour:minute', kind, what changed, why, commit).
kind: New / Better / Fix / Undone. Several lines can share a commit."""
import hashlib
import os
import re
import subprocess
import sys

import code_links

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = 'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/'

# Builds that aren't on GitHub yet: listed, but without a link. Take them out once they're pushed.
NOT_ONLINE = {'9c34e4a', '3c18e6a', 'de5f353', 'b28c06c', '0de5bbc', '139000b', 'b4b9539', '40a8fa0', 'c70303f', 'afa988f', 'fe93967', 'a633175', '8b4bc14', 'b3bc6e3', 'db0145a', '4d37840', '5d90282', '5b1a7aa', '6964937', '626c930', '02868f1', '92c17a1', 'e8770ef', '8db65f3', '9922872', 'ba94197', 'a7f43d8', '43c74b8', '908d091', '773e599', 'b532718', '7c27204', 'b3eff13', '35ac568', '9a6f71f', '46f56dc', '46625a7', 'eca05f4', 'dbaa337', 'c9906c3', '3f27317', '8aa9bc9', '2cb08a4', '2d18d48', '66635e4', '1ce4cbb', '254cd63', 'f76559e', '65a042c', 'c2f06b3', '098772a', 'b10407f', 'c609f83', 'c605c30', 'e910b66', '908820b', 'ed4143c', '2659685', '65c3bb7', '6e7bc98', '780fd57', '0791cf8', '24ddfb0', '0bbf143', 'da40aa0', '7b51b9c', '3058bcb', '930a851', '7213d35', '6da70e9', '84b33ca', '8a37762', 'dd3b36d', '0c2788f', 'a96f876', '4561c4b', '64d8363', 'c658c86', '232c083', 'e0bc846', '1da153c', '9e59bdc', '1d8ff06', '0ed6b0c', '404041e', 'e426e32', '8989ef2', 'cb336db', 'cb96cb8'}

FEATURES = [  # key, name, group, what it's about
    ('installer', 'The installer', 'Installing mods', 'reading FOMODs, remembering choices, and giving every option a tag'),
    ('missing-mod', 'Missing a mod? It tells you which one', 'Installing mods', 'from a file name to a mod and its page'),
    ('fomods-tab', 'FOMODs', 'Installing mods', 'asking every installer again, and what counts as a patch'),
    ('unavailable', 'Unavailable', 'Installing mods', 'the options you can\'t use yet, and what they need. Planned for the next version'),
    ('patch-only-changes', 'Patch-only changes, with undo', 'Installing mods', 'installing twice on paper, and applying the difference'),
    ('make-a-fomod', 'Make a FOMOD (experimental)', 'Installing mods', 'the installer turned into an editor'),
    ('preferences', 'Preferences', 'Settings and files', 'what you picked, and what the game really loads'),
    ('config-files', 'Config files', 'Settings and files', 'finding settings, what they affect, and what you edited'),
    ('config-editor', 'Built-in config editor', 'Settings and files', 'an editor built around its history'),
    ('paths', 'Paths: every folder in one place', 'Settings and files', 'asking instead of guessing'),
    ('mod-checks', 'Mod checks', 'Checking and fixing', 'four things the files can prove'),
    ('load-order', 'Load order', 'Checking and fixing', 'watching it, and letting LOOT sort with a way back. Planned for the next version'),
    ('updates', 'Updates', 'Checking and fixing', 'is the file you have still the current one? Planned for the next version'),
    ('updating', 'Only what changed', 'Checking and fixing', 'updating a mod without installing all of it again. Planned for the next version'),
    ('wrong-tags', 'Wrong tags and reports', 'Checking and fixing', 'your tag wins, and reports with nothing hidden'),
    ('storage', 'Storage: nothing hidden', 'Checking and fixing', 'every read and write on a list'),
    ('../form-converter', 'Form converter (experimental)', 'Checking and fixing', 'what it changes in a plugin, byte by byte. Planned for the next version'),
    ('mods-page', 'Mods: your whole list', 'The window and MO2', 'every mod with its tags and MO2 categories. Planned for the next version'),
    ('managing-mods', 'Managing mods', 'The window and MO2', 'move mods and separators, and see the conflicts while you drag. Planned for the next version'),
    ('tags', 'Tags', 'The window and MO2', 'one list for every page, and each one explains itself. Planned for the next version'),
    ('categories', 'Categories', 'The window and MO2', 'the category of every mod, and what you changed yourself. Planned for the next version'),
    ('badges', 'Badges, filter and the F button', 'The window and MO2', 'finding an icon by its colour'),
    ('window', 'The window: columns, tooltips and settings', 'The window and MO2', 'making hundreds of rows readable'),
    ('speed', "Doesn't slow MO2 down", 'The window and MO2', 'reading everything once'),
]

VERSIONS = [  # name, first build, title, what this patch was for
    ('0', '00 00:00', 'Before the plugin: a script', 'A small script read every FOMOD in the downloads folder and wrote one long list: which options are patches, and for '
     'which mods. It worked, but somebody had to run it, read the list, and reinstall the mods by hand.'),
    ('1.0', '22 13:40', '1.0: Patch Watch', 'The script became a Mod Organizer plugin. It read 241 downloads once, remembered them, and showed which patches were waiting. '
     'Installing them was still left to FOMOD Plus.'),
    ('1.1', '22 14:25', '1.1: more than patches', 'Knowing what\'s in every installer turned out to be useful for more than patches. This one added the coloured status labels, '
     'and the tabs for preferences and mod checks.'),
    ('2.0', '22 14:45', '2.0: its own installer', 'The plugin got an installer of its own, so it no longer needed another one. It also got the config files, the editor, and the '
     'Storage tab. It was renamed twice on the way, from Patch Watch to FOMOD Manager to **Fomod & Config Manager**, because it did more than its name said. This is the first version on GitHub and Nexus.'),
    ('2.1', '22 17:46', '2.1: getting the tags right', 'Two themes. **Less work:** add a patch without reinstalling, with undo. **Fewer false alarms:** many of these builds fix '
     'cases where an option was called a patch and wasn\'t. The rules were run against 62 real installers. Make a FOMOD was added too.'),
    ('2.2', '23 10:16', '2.2: your edits, and Mod Organizer\'s own window', 'Built around three questions: which mods are FOMODs, which mod is this missing file from, and '
     'which files did I change? Much of it came from people on Nexus and from daily use.'),
    ('next', '23 19:10', 'Next version', 'Being built now. It\'s on GitHub, but not on Nexus yet, and details can still change.'),
]

BUILDS = [
 # ---- before GitHub: from the project's own log
 ('fomods-tab', '00 00:00', 'New', 'A script lists every patch option in every download', 'To never lose track of a patch that\'s waiting for another mod', ''),
 ('fomods-tab', '22 13:40', 'New', 'Patch Watch 1.0: the script becomes a plugin that watches your mod list', 'A list you have to run yourself is a list you forget', ''),
 ('speed', '22 13:40', 'New', 'What\'s inside each download is remembered', 'Reading 241 downloads at every start would take far too long', ''),
 ('fomods-tab', '22 14:25', 'New', 'FOMODs tab, and All patch options with a search and a "Why" column', 'You should see the reason, not just the result', ''),
 ('preferences', '22 14:25', 'New', 'First version: choices that aren\'t patches, and whether another mod overrides them', 'The scan already knew every option, so it could answer this too', ''),
 ('mod-checks', '22 14:25', 'New', 'Missing masters, DLL version, KID folder, and installers that can\'t be read', 'These mistakes only show up when the game crashes, or not at all', ''),
 ('installer', '22 14:45', 'New', 'The first installer of its own, written from the public FOMOD format', 'The plugin shouldn\'t depend on another installer', ''),
 ('installer', '22 14:45', 'New', 'Choices are saved in each mod. For mods you already have, they\'re worked out from the files', 'On the first start this filled in 62 mods at once', ''),
 ('config-files', '22 15:20', 'New', 'All settings files in one list, linked to the mods they affect', 'Settings are spread over hundreds of folders', ''),
 ('config-editor', '22 15:20', 'New', 'An editor that backs up before every save, with history and compare', 'Editing is easy, getting back isn\'t', ''),
 ('storage', '22 15:20', 'New', 'The Storage tab and the activity log', 'A plugin that touches your mods should show what it does', ''),
 ('speed', '22 15:20', 'Better', 'Results are saved, scans run in the background, and tabs load when you open them', 'The window should open right away', ''),
 ('window', '22 16:54', 'Better', 'Two panes on every tab, favourites, and a tooltip on every button', 'So every tab works the same way', '7ba5746'),
 # ---- 2.1
 ('paths', '22 17:46', 'New', 'Folders come from Mod Organizer. The plugin\'s own files go in a folder inside each instance', 'Guessing a folder layout only works for the person who wrote it', '2f996af'),
 ('paths', '22 17:55', 'New', 'The Paths tab: every folder in one place, and you can change the plugin\'s own', 'So you can see what it uses, and fix it', '8fd02c4'),
 ('paths', '22 17:55', 'Undone', 'The folder inside each instance, after nine minutes. All instances share one again', 'Otherwise each one keeps its own copy of the same information', '8fd02c4'),
 ('installer', '22 18:31', 'Fix', 'It always opens on top, and pages turn faster', 'It could hide behind another window, and hovering read files from the disk', '3998803'),
 ('fomods-tab', '22 18:31', 'Fix', 'A mod\'s own extras, and outfit choices, no longer count as patches', 'They need a plugin too, but not another mod\'s', '3998803'),
 ('fomods-tab', '22 18:37', 'Fix', 'The installer and the scan agree again. Creation Club only counts if you have it', 'One installer had an invisible space in a file name', '86b057c'),
 ('installer', '22 18:49', 'New', 'Page dots you can click, coloured by what\'s on the page', 'So you can go straight to the page that needs you', '0c98488'),
 ('installer', '22 18:49', 'Fix', 'The short freeze when changing pages', 'Every tag had its own style, and all of them were worked out again', '0c98488'),
 ('installer', '22 18:54', 'Better', 'A dot is only yellow while a patch isn\'t ticked', 'Otherwise it asks for attention after you\'ve dealt with it', '67ef892'),
 ('patch-only-changes', '22 19:08', 'New', 'Add needed patches without reinstalling, with a list of changes and Revert change', 'One patch is often one file', '785d46f'),
 ('patch-only-changes', '22 19:13', 'Better', '"Open in installer" goes to the patch\'s page', 'For when you want to look first', '5ca9011'),
 ('patch-only-changes', '22 19:40', 'New', 'Swap, Merge and Rename instead of Mod Organizer\'s question', 'Merge leaves old files, and Replace deletes your own', '3def47e'),
 ('preferences', '22 20:18', 'Better', '"Can\'t tell" is settled by comparing file contents. You can also set it yourself', 'Some options install files with the same names', '77dd28e'),
 ('preferences', '22 20:18', 'New', 'The conflicts window, and Used by', 'Seeing a problem isn\'t much use if you can\'t fix it there', '77dd28e'),
 ('config-files', '22 20:32', 'Better', 'Selecting a conflict highlights the other mod, and one click goes to the winning file', 'The two copies can be far apart in the list', '2e7b149'),
 ('window', '22 20:40', 'Better', 'Dragging a column shares the space between the others', 'Before, only the next one gave way, and then the edge got stuck', 'b058e2a'),
 ('window', '22 20:46', 'Better', 'Only the side you drag towards gives way. Every column name has a tooltip', '', '7be4922'),
 ('window', '22 20:49', 'Fix', 'The edge follows the mouse exactly', 'Each step started from the last one, so small differences added up', 'ab04606'),
 ('make-a-fomod', '22 21:06', 'New', 'An editor laid out like the installer, with preview and packing', 'Asked for by IAmJustANeromalHuman', '0fc27d5'),
 ('installer', '22 21:13', 'New', 'The tag "Other one picked". Tags change while you click', 'In a pick-one group, the options you didn\'t pick aren\'t missing', '87197f5'),
 ('fomods-tab', '22 21:19', 'Fix', 'A plugin that the installer brings itself never counts as another mod', 'Big installers often have one main plugin that every option needs', '62d8f13'),
 ('fomods-tab', '22 21:27', 'Fix', 'If the author didn\'t write a condition, the option must be named after the other mod, or be called a patch', 'Depending on a plugin isn\'t proof. First checked against 62 real installers here', '92bf2ec'),
 ('installer', '22 21:32', 'New', 'Choices saved by FOMOD Plus are imported', 'Switching shouldn\'t mean starting over. Only its saved data is read', 'c7d369c'),
 ('installer', '22 21:47', 'New', 'The tag "Covered"', 'A merged patch already brings the single ones', '7331bad'),
 ('speed', '22 21:58', 'New', 'A progress bar for scans in the background', 'So you know that something is still running', '695601c'),
 ('fomods-tab', '22 22:01', 'Fix', 'The word "patch" must be in the option\'s own name, not just in its group\'s', 'A group called "Icon Color Patch" was full of colours', '27e4fc7'),
 ('speed', '22 22:01', 'Better', 'New rules run on the saved installers, without opening the downloads', 'The rules changed several times that evening', '122a0a4'),
 ('installer', '22 22:08', 'New', 'The tag "Read first"', 'Some authors write that a patch is old, or only for some setups', 'daa755d'),
 ('installer', '22 22:12', 'New', 'The tag "Add-on"', 'An extra for another patch isn\'t a patch you need', '6289373'),
 ('wrong-tags', '22 22:21', 'New', 'Right-click to say whether something is a patch, and report it on GitHub', 'Rules will always get some installers wrong', 'fcc7db2'),
 ('installer', '22 22:38', 'New', 'Every option gets a tag, and the dots use the same colours', 'An option without a tag left you wondering whether it had been checked', '2ef7960'),
 ('fomods-tab', '22 22:38', 'New', '"Not needed": a patch you have, for a mod that\'s gone', 'A patch can be left over just like it can be missing', '2ef7960'),
 ('wrong-tags', '22 22:38', 'Better', 'You can pick any tag, and report all your changes at once from the summary page', 'One report for ten tags is better than ten reports', '2ef7960'),
 ('installer', '22 22:42', 'Better', '"Not needed" gets its own purple', 'It isn\'t a warning, just something you can untick', 'cb028ce'),
 ('patch-only-changes', '22 22:49', 'New', 'Remove unneeded patches, with Revert', 'The other half of adding them', '284130d'),
 ('fomods-tab', '22 22:54', 'Fix', 'What you picked counts for more than which files are there', 'Two options can share a file, so one looked installed when it wasn\'t', 'f1045aa'),
 ('installer', '22 23:01', 'Better', 'It fits on small screens', 'Dots and buttons ran off the edge', 'd90adc1'),
 ('installer', '22 23:06', 'New', 'A key of all tags, next to the options', 'Colours only help if you know what they mean', '011e885'),
 ('installer', '22 23:13', 'Better', '"✚ adding" and "− removing" show what Install will change', 'A ticked patch looked as if it was installed already', '236cb21'),
 ('fomods-tab', '22 23:19', 'Fix', 'Standalone versions aren\'t patches', 'They\'re made for another mod\'s style, but don\'t need fixing', '9bacd4d'),
 ('patch-only-changes', '23 08:45', 'Fix', 'Swap failed with "Permission denied". Downloads weren\'t marked as installed', 'Reported by darkphoenixff4 and BoinkDonk', '9463f1e'),
 ('installer', '23 08:45', 'Better', '"Install as" suggests names, like Mod Organizer does', 'Reported by darkphoenixff4', '9463f1e'),
 ('fomods-tab', '23 08:50', 'Fix', '"Not needed" was too quick. It now needs proof from the patch\'s own plugin', 'Installers often list extra conditions that don\'t matter', 'edaf735'),
 ('fomods-tab', '23 08:53', 'Fix', 'The same for patches that are for several mods', 'Having one of them is enough', '0de6c99'),
 # ---- 2.2
 ('badges', '23 10:16', 'New', 'The orange F in Mod Organizer\'s mod list, with a filter', 'Suggested by Andyg65', '7fc8be2'),
 ('patch-only-changes', '23 10:16', 'Better', 'Each change opens up to show its files', '"3 files changed" makes you ask which ones', '7fc8be2'),
 ('installer', '23 10:16', 'Better', 'The tag "Setting", and version ranges like "1.5.97-1.6+"', 'A range that includes your version was marked as wrong', '7fc8be2'),
 ('fomods-tab', '23 10:16', 'Better', '"Patched" instead of "Up to date"', '"Up to date" sounded like the mod\'s version', '7fc8be2'),
 ('mod-checks', '23 10:35', 'Fix', 'A KID file you fixed no longer comes back as a problem. The Fix button says what it changed', 'The check used what it remembered from before the fix', 'b7945cf'),
 ('missing-mod', '23 12:15', 'New', 'A missing plugin gets a mod name and a link', '"Needs Cloaks.esp" doesn\'t tell you what to install', 'c5bfae1'),
 ('installer', '23 12:15', 'Better', 'No option is ever locked. You\'re told why it was marked', 'The author can\'t know every setup, so it\'s your decision', 'c5bfae1'),
 ('window', '23 12:15', 'New', 'The Settings tab, and a line that says why the window opened by itself', 'A window that just appears should explain itself', 'c5bfae1'),
 ('storage', '23 12:15', 'Better', 'History and activity log get a page for each day, and a search', 'The list got long within a day', 'c5bfae1'),
 ('config-files', '23 13:24', 'New', 'Current projects: only the files you edited, from all mods', 'Those are the ones you come back to', 'bc6dbaf'),
 ('wrong-tags', '23 13:24', 'Better', 'A report button in every main window, with the kind of problem filled in', 'The plugin already knows what you were looking at', 'bc6dbaf'),
 ('storage', '23 13:24', 'New', 'Its own crash log', '"It gave an error" isn\'t enough to find one', 'bc6dbaf'),
 ('config-files', '23 13:32', 'New', 'Your copy of every edited file is always kept', 'A mod update can replace your file without a word', '84b89f6'),
 ('storage', '23 13:32', 'New', 'What it remembers, with clean-up', 'If it saves something, you should be able to clear it', '84b89f6'),
 ('storage', '23 13:35', 'Better', 'Plain steps, and a box that says what you\'d lose', 'Clearing something shouldn\'t be a gamble', '68d0737'),
 ('storage', '23 13:40', 'Better', 'Tags fold up by mod and group', 'Long lists were hard to read', '18145b9'),
 ('config-files', '23 13:49', 'Better', 'The file names get their own panel, with edited files at the top', 'Long names were cut off', '5f56fa6'),
 ('window', '23 13:49', 'Better', 'Columns push each other from the far end', 'So the one next to your mouse shrinks last', '5f56fa6'),
 ('config-files', '23 13:51', 'Better', 'Smaller sideways steps, and it stops at the end of the text', 'It scrolled too far', '10e43aa'),
 ('badges', '23 14:01', 'New', 'An F button on the top bar. Clicking a mod\'s F opens the window at that mod', 'The Tools menu was a long way to go', 'da29a76'),
 ('badges', '23 14:04', 'Fix', 'Clicking the F works with orange themes', 'The plugin looks for orange, and the selected row was orange too', '2cca89f'),
 ('badges', '23 14:12', 'New', 'The blue pencil for mods with edited config files', 'The same idea, for your own changes', 'b2e1862'),
 ('window', '23 14:22', 'New', 'Hide columns. A dot marks where one is hidden', 'Not everyone needs every column, and a hidden one shouldn\'t be lost', '7dc98f5'),
 ('config-editor', '23 17:00', 'Better', 'The history is an ordinary folder, "Config Changes". A trash can deletes one version', 'So the folder and the list can\'t disagree', '4add82f'),
 ('config-editor', '23 17:14', 'New', 'Show original, with your changes shown in it as you type', 'So you see what you replaced without looking it up', 'f9426af'),
 ('config-files', '23 17:25', 'New', 'Edits made in other programs are found by comparing with the download. Not my edit', 'Not everyone edits in this window', '192825b'),
 ('config-editor', '23 17:28', 'Better', 'Yours moves to the middle: original, yours, history', 'It follows the order in which things happened', 'f525ff0'),
 ('fomods-tab', '23 17:54', 'Fix', '"Install Everything" no longer leaves its patches marked as missing', 'It installs them without ticking them. Reported by darkphoenixff4', '27182d8'),
 ('fomods-tab', '23 17:58', 'Fix', 'The main window calls them "Covered" too', 'It said "Other option picked", which was confusing', 'b458468'),
 ('preferences', '23 18:13', 'Fix', 'Opening Preferences before the first scan no longer logs an error', 'It asked for a mod list that wasn\'t there yet', 'cd5d5cd'),
 # ---- next
 ('../form-converter', '23 19:10', 'New', 'The Forms tab: finds plugins from the 2011 game and converts the ones it safely can', 'Mod Organizer warns about them, but doesn\'t say what to do', '57ba6b0'),
 ('../form-converter', '23 19:24', 'Better', 'Converted ammo weighs 0.1 instead of nothing', 'That\'s what nearly all of Bethesda\'s ammo weighs in Special Edition', 'f6e1598'),
 ('../form-converter', '23 19:33', 'New', '"Report it…" for plugins it won\'t convert, with the fields it didn\'t recognize', 'So it can be taught new layouts, after each one is checked', 'a7495fa'),
 ('badges', '23 21:54', 'New', 'A new icon: the F is a green rose vine in a red and black frame. A detailed one for large sizes, a simple one for small', 'The plain orange F could have been anybody\'s', '72f6edf'),
 ('badges', '23 21:54', 'Fix', 'Badges can be clicked on coloured rows', 'Mod Organizer colours rows when mods conflict, and the icon could get lost in it', '72f6edf'),
 ('badges', '23 21:59', 'Better', 'The top bar button shows the detailed icon, slightly larger', 'A square icon looked smaller than its neighbours', '5f2392a'),
 ('badges', '23 22:06', 'Fix', 'Clicking the top bar button could crash Mod Organizer', 'Came with the larger button: Python cleaned up the function behind it', 'd40b3c4'),
 ('storage', '23 22:17', 'New', 'If the plugin crashes Mod Organizer, it says so at the next start and helps you report it', 'A crash leaves nothing in a normal log', 'f5ccd34'),
 ('load-order', '23 23:01', 'New', 'The Load order tab: finds plugins in the wrong place, sorts with LOOT, shows what moved, and can put your order back', 'LOOT sorts well, but you have to remember it, and going back was up to you', 'e888112'),
 ('missing-mod', '23 23:01', 'Fix', 'Names in LOOT\'s list with a # in them, or on several lines, are read right', 'Found while comparing the small reader with a full one', 'e888112'),
 ('installer', '23 23:09', 'New', 'An Effect line: what the files of an option do, and if they only do something in a tool', 'A file name like ".patch" says nothing by itself', '0a512bc'),
 ('window', '24 16:07', 'New', 'The plugin can be shown in other languages: a translation is one text file', 'subirs, who translates Mod Organizer tools into Russian, offered to translate it', 'd2b2ad2'),
 ('updates', '24 17:56', 'New', 'The Updates tab: finds outdated files by the file itself, not by the version number', 'Mod Organizer\'s "newest version" often isn\'t the newest', '0de5bbc'),
 ('updates', '24 18:16', 'New', 'Not for your game: a newer file for another game version isn\'t called an update', 'Fuz Ro D\'oh 2.5 was called outdated, but 2.6 is for a newer game', '139000b'),
 ('updates', '24 18:53', 'New', 'A list of which version is for which game', 'Asked while looking at Fuz Ro D\'oh', 'b4b9539'),
 ('updates', '24 18:53', 'Fix', 'A page\'s version was mixed up with the version of your own file', 'Seen in the first real check', 'b4b9539'),
 ('updates', '24 19:07', 'New', 'With your own Nexus key: which file replaces yours, and which one is for your game. For personal use, not in the public plugin', 'Mod Organizer can\'t safely give a plugin the list of files', '40a8fa0'),
 ('updates', '24 19:24', 'Better', 'Which version is for which game: every known version, in a box that stays in place and scrolls', 'The user liked the list and wanted it the same for every mod', 'c70303f'),
 ('updates', '24 19:42', 'Better', 'With a key, the versions of the mod you select are asked for by themselves', 'It wasn\'t clear that Check now was needed first', 'afa988f'),
 ('window', '24 19:42', 'Fix', 'Moving a window was choppy while mods were read in the background', 'Reported by the user', 'afa988f'),
 ('updating', '24 19:55', 'New', 'Asks if you only want what changed when you install a newer version of a mod', 'Asked by the user. Community Shaders 2.1.2: 298 of 390 files are the same', 'fe93967'),
 ('speed', '24 20:34', 'Better', 'First speed pass: the work in the background is 2 to 6 times faster', 'Before the windows are redesigned', 'a633175'),
 ('window', '24 21:17', 'New', 'A menu on the left instead of twelve tabs, in the color of your theme', 'The row of tabs was full', '8b4bc14'),
 ('updates', '24 21:17', 'Better', 'The page says what to do with each mod, and one button does it', 'First page of the new look', '8b4bc14'),
 ('badges', '24 21:49', 'New', 'The F and the pencil can be in the Flags column', 'They say something about a mod, like Mod Organizer\'s own flags', 'b3bc6e3'),
 ('badges', '24 22:01', 'Fix', 'Folded separators show the icons of the mods inside', 'In a folded list there was nothing to see', 'db0145a'),
 ('updates', '24 22:27', 'Fix', 'Check now with a key doesn\'t crash Mod Organizer any more', 'Python threw away functions that were still waiting for an answer', '4d37840'),
 ('wrong-tags', '24 22:46', 'New', 'Tags from the community, with a choice after an update: all, keep yours, or none', 'A corrected tag only helped the person who corrected it', '5d90282'),
 ('updates', '24 23:00', 'New', 'Update a mod from here: a button, or double-click it', 'Going to Nexus and back for every mod was a detour', '5b1a7aa'),
 ('updates', '24 23:09', 'Fix', 'No more false alarms for other editions of the same version, and versions made for a newer game are recognized', 'On a real list, 9 of the 17 weren\'t news', '6964937'),
 ('updating', '24 23:34', 'New', 'Update + my changes: your settings go into the new version, and you can check them in the editor', 'Keeping the old file missed new settings, taking the new one lost yours', '626c930'),
 ('updating', '24 23:34', 'Better', 'A simpler question, with a button to see what is changing', 'It had too many ifs and ands', '626c930'),
 ('updating', '24 23:47', 'New', 'See what is changing: your copy and the update side by side, in red and blue', 'You could only see which files, not what is different in them', '02868f1'),
 ('updating', '25 00:10', 'Better', 'A mod you updated stays in the list for a week, with Undo update. The question says that you can undo it', 'The undo button left the list together with the mod', '92c17a1'),
 ('patch-only-changes', '25 00:23', 'New', 'A "Make a backup" box in every question that makes one, and a setting for how it starts', 'Some people would rather save the space', 'e8770ef'),
 ('updating', '25 00:36', 'Fix', 'An updated mod still said "Ready to install". Mod Organizer\'s note named the old download', 'Found with the first real update', '8db65f3'),
 ('storage', '25 00:40', 'Better', '"What it remembers" is its own page now: Memory and Backups', 'Nobody looks for their backups under Storage', '9922872'),
 ('storage', '25 01:00', 'Fix', 'The history has every file now, and long lists open with a click', 'It stopped after 25 files with "… and 2 more"', 'ba94197'),
 ('storage', '25 01:20', 'New', 'Release space: packs backups, and lets go of the oldest', 'Clearing everything was the only way to make it smaller', 'a7f43d8'),
 ('speed', '25 01:20', 'Better', 'The installer index stays packed. Ticking a big group is quick', 'Found by filling a test copy with 1 GB', 'a7f43d8'),
 ('storage', '25 01:24', 'New', 'Total memory: turns red over a size you pick, and says what to do', 'So you see it before it gets too big', '43c74b8'),
 ('storage', '25 01:50', 'Better', 'Memory and Backups are two panels, and a backup can be used right there', 'All you could do with a backup was clear it', '908d091'),
 ('updates', '25 01:59', 'Better', 'Says so when a mod has only one main file', 'A list of every old version looks like a choice', '773e599'),
 ('load-order', '25 02:08', 'New', 'Problems and turned off plugins on top, and you can turn them on from here', 'They were at the very bottom of 295 lines', 'b532718'),
 ('load-order', '25 02:24', 'New', 'Drag plugins to move them, or to turn them on or off. The list moves while you drag', 'It tells you what a move would cause before you let go', '7c27204'),
 ('load-order', '25 02:35', 'New', 'A padlock for each plugin: LOOT can\'t move the locked ones', 'Sometimes you know better than LOOT', 'b3eff13'),
 ('load-order', '25 03:11', 'Better', 'A locked plugin stays behind the plugin that matters to it, not at a number', 'A number says nothing when everything around it moves', '35ac568'),
 ('speed', '25 03:23', 'Better', 'The Load order page stays smooth with thousands of plugins', 'Dragging stuttered in a test with 3,000', '9a6f71f'),
 ('fomods-tab', '25 04:00', 'Better', 'Tighter rules: patches named after a mod you have are found, and character looks don\'t count as patches', 'Few people report wrong tags, so a real list was searched for them', '46f56dc'),
 ('fomods-tab', '25 04:08', 'Better', 'New FOMODs page: groups, one panel that explains the patch, and the tags always in view', 'A hub showed 709 patches you can\'t use between the 30 you have', '46625a7'),
 ('mods-page', '25 04:37', 'New', 'The Mods page: the whole mod list with the standard tags and MO2 categories. [+] shows plugins and config files', 'Every page showed a part of the mods, none showed all of them', 'eca05f4'),
 ('tags', '25 07:31', 'New', 'One list of tags for every page, in sets with their own color. Each one explains itself when you point at it', 'Every page had its own colors, and a box had to explain them', 'dbaa337'),
 ('tags', '25 07:31', 'New', 'Needs patch and Missing master pulse red. Unclear is now Please Define, and asks what the option is', 'Only what matters should move, and few people report wrong tags', 'dbaa337'),
 ('mods-page', '25 07:31', 'New', 'ON and OFF: one button in front of the tags. It warns if other mods need the one you turn off', 'You had to go back to the mod list for it', 'dbaa337'),
 ('fomods-tab', '25 07:31', 'Better', 'A click on a tag does what it says, and the box with the tags is gone', 'The tags explain themselves now', 'dbaa337'),
 ('unavailable', '25 07:31', 'New', 'The Unavailable page replaces All patch options: options and patches apart, with your own separators', 'The FOMODs page already shows what you can use. This shows what you\'re missing', 'dbaa337'),
 ('config-files', '25 07:31', 'Better', 'New Config files page: one list, your own labels, and an editor next to it. Edited is a tag instead of Current projects', 'Six columns, and a second view for the same files', 'dbaa337'),
 ('window', '25 07:31', 'Better', 'Right-click menus that fit what you clicked', 'One long menu for everything', 'dbaa337'),
 ('load-order', '25 07:31', 'Better', 'Turn a plugin on or off with a click on its tag', 'The tag already said whether it was on', 'dbaa337'),
 ('preferences', '25 07:31', 'Better', 'Replaced instead of Overridden, and no legend', 'The same word on every page', 'dbaa337'),
 ('window', '25 07:57', 'Better', 'A right-click on a tag shows only what fits that tag. The list of all tags is a step further', 'It opened a list of 17 tags every time', 'c9906c3'),
 ('tags', '25 07:57', 'Better', 'Smaller tooltips on tags, with only the meaning', 'They covered the text behind them', 'c9906c3'),
 ('unavailable', '25 08:02', 'Better', 'Options on top, patches below, and the mod search on the whole right side. An empty list folds down', 'The lists were narrow, and the search was squeezed in below them', '3f27317'),
 ('preferences', '25 08:02', 'Better', 'The same layout: your choices, the replaced files below, and a panel that explains the choice', 'Six columns that were too narrow to read, and nine buttons', '3f27317'),
 ('window', '25 08:15', 'New', 'Hold Shift and drag to select every line you pass. While Shift is held, nothing opens. Right-click works for several lines', 'Selecting many lines took many clicks, and one could open or switch something by accident', '8aa9bc9'),
 ('make-a-fomod', '25 14:25', 'Better', 'The FOMOD maker has its own page, with your saved projects on top', 'It was in the right-click menu of a mod it had nothing to do with', '2cb08a4'),
 ('window', '25 14:25', 'Better', 'The experimental pages have their own part of the menu', 'So you can see at once what is still being tested', '2cb08a4'),
 ('tags', '25 14:32', 'New', 'Tags you set: a page with every tag, label and ignored option of yours, and a way to take them off', 'They were spread over three pages, and hard to find again', '2d18d48'),
 ('window', '25 14:38', 'Fix', 'Dragging over a list only selects while Shift is held', 'A drag without Shift selected lines too', '66635e4'),
 ('load-order', '25 14:42', 'Better', 'The game\'s own plugins have a grey padlock', 'The empty column looked like something was missing', '1ce4cbb'),
 ('load-order', '25 14:46', 'Better', 'The Creation Club plugins are together in one line that folds open', 'There are more than 70, and nothing about them can be changed', '254cd63'),
 ('wrong-tags', '25 14:54', 'New', 'Report your set tags: a button on the page with your tags, and what a report does for others', 'Few people report a wrong tag, because changing it already solves it for them', 'f76559e'),
 ('tags', '25 14:58', 'Better', 'Please Define: pick an answer, then Set, or Set and report', 'One click saved it right away, and a window came up every time', '65a042c'),
 ('updates', '25 15:04', 'New', 'Fill in which game version a file is for, and report it', '"Not written down" was the end of it, while the answer is often on the page', 'c2f06b3'),
 ('updates', '25 15:05', 'Better', 'A downloaded file says itself which game version it is for', 'It was already read from the file, but the list still asked you', '098772a'),
 ('updates', '25 15:09', 'New', 'Send report, when a file says it is not for your game', 'The next person can then see it before downloading', 'b10407f'),
 ('updates', '25 15:13', 'Better', 'Only the version that works is used for an update', 'If the newest download was for another game, an older one that did work was passed over', 'c609f83'),
 ('updates', '25 15:15', 'New', 'It says that the compatibility check failed, and goes on with the version that works', 'You have to know why you get another version than the newest', 'c605c30'),
 ('updates', '25 15:22', 'New', 'Report an issue, for any version in the list', 'An author or the plugin can be wrong about a version that has an answer too', 'e910b66'),
 ('window', '25 15:32', 'New', 'The window opens on the page you were on last', 'It always started on FOMODs', '908820b'),
 ('tags', '25 15:36', 'Better', 'Please Define on the Mods page asks in a panel next to the list', 'A click took you to another page, and you had to find your way back for the next mod', 'ed4143c'),
 ('window', '25 15:43', 'New', 'The window can be minimized, maximized and full screen (F11)', 'It only had a close button', '2659685'),
 ('window', '25 15:43', 'Fix', 'Columns with tags grow back when the window gets bigger', 'After the window had been narrow once, tags stayed cut off', '2659685'),
 ('mods-page', '25 15:47', 'Fix', 'Fill them in: gives mods the category they have on Nexus', 'The steps for doing it in Mod Organizer were followed, and nothing happened', '65c3bb7'),
 ('fomods-tab', '25 15:54', 'Better', 'Extras of the mod itself get their tag by themselves, unless the text says it is a patch for something', 'The plugin wrote that it was not a patch, and then still asked', '6e7bc98'),
 ('mods-page', '25 15:59', 'New', 'A mod with Please Define shows the options it is about when you open it', 'You saw the tag, but not what it was for', '780fd57'),
 ('fomods-tab', '25 16:05', 'New', 'A double click on a mod opens its installer', 'It did nothing, and the button for it is on the other side of the window', '0791cf8'),
 ('installer', '25 16:27', 'Better', 'A new look for the installer, with the tags from the other pages, a purple light for last time, and what changes on each line', 'It showed everything at once, and a big key with twenty tags took up the top half', '24ddfb0'),
 ('installer', '25 16:27', 'Better', 'Pages open more than twice as fast', 'It worked out again for every option what the whole page allows', '24ddfb0'),
 ('installer', '25 16:32', 'New', 'The left and right arrow keys turn the pages', 'Quicker than going back and forth to the buttons', '0bbf143'),
 ('installer', '25 16:40', 'Better', 'The page dots show if there is something left to do, and a check if you changed something', 'They had eight meanings, and red stayed red after you had picked the patch', 'da40aa0'),
 ('installer', '25 16:42', 'New', '(module key): point at it to see what the dots, the light and the tag colors mean', 'The old key was always open and took up a lot of room', '7b51b9c'),
 ('installer', '25 16:42', 'Fix', 'Step 1 of 4 stood next to five page dots', 'Your picks can add a page, and the text was not updated', '7b51b9c'),
 ('installer', '25 16:45', 'New', 'Without the mouse: up and down go through the options, Space ticks, Enter installs on the summary', 'Going over an option never picks it, and holding a key never installs', '3058bcb'),
 ('window', '25 16:53', 'Fix', 'Up and down go through the list you clicked last', 'They went to the next button in the menu, and that opened another page', '930a851'),
 ('window', '25 17:03', 'New', 'Mark lines with Shift, go on with the arrow keys', 'To select several mods without the mouse', '7213d35'),
 ('installer', '25 17:03', 'New', 'Shift ticks an option, Shift with up or down ticks several boxes', 'So that it works the same as in the lists', '7213d35'),
 ('config-files', '25 17:12', 'New', 'A green tag for the file the game uses', 'Replaced only said which ones it does not use', '6da70e9'),
 ('config-files', '25 17:12', 'New', 'Two tabs above the text: this mod, and the one in use', 'To see and change what is really in effect without searching for it', '6da70e9'),
 ('window', '25 17:26', 'Fix', 'A click on a tag on the left picks only that one', 'Every click added one, so the list was nearly always empty', '84b33ca'),
 ('tags', '25 17:33', 'Better', 'Please Define: Change the tag and Report it are right below the question', 'The answers with Set and Set and report did the same a second time', '8a37762'),
 ('wrong-tags', '25 17:33', 'Fix', 'A label you selected is never in a report', 'Report an issue adds the selected line, and that could be a label', '8a37762'),
 ('mods-page', '25 17:49', 'Better', 'Every tag opens a panel next to the list', 'It took you to another page, and then you had to find your way back', 'dd3b36d'),
 ('mods-page', '25 17:49', 'New', 'Open a mod, and the files its tags are about are on top', 'Only Please Define did that', 'dd3b36d'),
 ('categories', '25 17:55', 'New', 'A page for categories, like Tags you set, with a report for only those', 'The Mods page has everything in it, so going through just the categories was slow', '0c2788f'),
 ('categories', '25 18:00', 'New', 'A mod can have up to three categories', 'With more, they say little about the mod and do not fit next to its name', 'a96f876'),
 ('load-order', '25 18:03', 'Better', 'Dragging is animated: the plugin lifts off, a gap shows where it lands, and the others slide out of the way', 'The rows jumped to their place, and you could hardly tell that anything had moved', '4561c4b'),
 ('window', '25 18:11', 'New', 'Author support: a small page with a link to Ko-fi', 'For people who want to say thanks. Nothing pops up', '64d8363'),
 ('window', '25 18:11', 'Better', 'In a low window, the pages in the menu move closer together', 'With all the new pages, the window had to be 824 pixels high', '64d8363'),
 ('window', '25 18:18', 'Fix', 'All the new pages checked in a test language: two words in the installer could not be translated', 'So that a translation covers everything', 'c658c86'),
 ('managing-mods', '25 18:31', 'New', 'Drag mods and separators on the Mods page, and add, rename or remove separators', 'You saw a mod in the wrong place there, but had to go back to MO2 to move it', '232c083'),
 ('managing-mods', '25 18:31', 'New', 'A column that shows which files change hands while you drag', 'MO2 only shows conflicts after you moved something', '232c083'),
 ('mods-page', '25 18:31', 'Fix', 'Filling the list again could leave two mods selected', 'The line you are on was selected too, next to the one you picked', '232c083'),
 ('managing-mods', '25 18:40', 'Better', 'Conflicts are green and red arrows, and the rows light up while you drag', 'As text, you had to read it to know if it was good or bad', 'e0bc846'),
 ('managing-mods', '25 18:40', 'Better', 'The Moving panel closes when you let go', 'It stayed open and took room from the list', 'e0bc846'),
 ('managing-mods', '25 18:42', 'New', 'Click an arrow: which mods it wins over and loses to, and exactly which files', 'The arrows only say how many', '1da153c'),
 ('managing-mods', '25 18:48', 'New', 'With a mod\'s conflicts open, the mods it wins over are green in the list and the ones it loses to are red', 'You had to look them up by name', '9e59bdc'),
 ('mods-page', '25 18:48', 'Fix', 'The panel opens as wide as you made it', 'It went back to its own width every time', '9e59bdc'),
 ('load-order', '25 18:49', 'Better', 'The padlock says that a plugin is locked relative to the relevant mod above it', 'It sounded like the plugin stays at one fixed spot', '1d8ff06'),
 ('window', '25 19:04', 'Fix', 'A column edge no longer gets stuck halfway when you drag it to the left', 'It stopped once it had moved as far as its own column is wide, even with room left', '0ed6b0c'),
 ('window', '25 19:07', 'New', 'Russian, translated by subirs', 'The first language besides English. What is newer than the translation still shows in English', '404041e'),
 ('window', '25 20:26', 'Fix', 'Moving the window is smooth, also while mods are read in the background', 'A glowing tag could freeze it for 0.2 seconds, again and again', 'e426e32'),
 ('speed', '25 20:26', 'New', 'It waits while you play, and goes on after the game has closed', 'The game should get the whole PC', 'e426e32'),
 ('speed', '25 20:26', 'Better', 'When Mod Organizer starts and nothing changed, nothing is read', 'All mods were read again at every start', 'e426e32'),
 ('speed', '25 20:26', 'Better', 'What the plugin looked up is saved at most every two minutes. What you do yourself is saved right away', 'Selecting a mod on the Updates page wrote 1 MB every time', 'e426e32'),
 ('speed', '25 20:45', 'Better', 'After an action, only the mods it is about are checked again', 'All mods were checked after everything you did', '8989ef2'),
 ('speed', '25 20:45', 'New', 'Moving a mod in Mod Organizer\'s own list, or turning it on or off, is noticed right away', 'Before, that only counted at the next check', '8989ef2'),
 ('speed', '25 21:13', 'Better', 'Pages and actions update right away', 'The window waited 0.25 seconds for every answer, and 1.5 seconds after an action', 'cb336db'),
 ('speed', '25 21:33', 'Better', 'Pages are made ready before you click them', 'A page was only filled at the click, so the first visit was always a moment late', 'cb96cb8'),
    ('managing-mods', '25 21:58', 'New', 'While you drag, a teal copy stays where the mod or plugin was. Orange shows where it lands', 'You could no longer see where it came from', 'b28c06c'),
    ('managing-mods', '25 21:58', 'Fix', 'Near the end of the list, the name of the row you hold no longer moves to the left', 'It took the indent of another row', 'b28c06c'),
    ('config-files', '25 22:17', 'New', 'A list of the files that more than one mod has. Click a mod to use its copy', 'You had to move the whole mod to get one file from it', 'de5f353'),
    ('config-files', '25 22:17', 'Better', 'The tags and labels are in a row above the lists', 'That list took their place', 'de5f353'),
    ('preferences', '25 22:29', 'Better', 'An option you haven\'t told it about has the tag Which one?. You click your answer in the panel, without a window', 'Please Define means something else: the plugin doesn\'t know what an option is', '3c18e6a'),
    ('preferences', '25 22:29', 'Fix', 'One answer no longer turns the other answers of that mod into Not chosen', 'Only that one answer was saved, if nothing was remembered for the mod yet', '3c18e6a'),
    ('preferences', '25 22:29', 'Fix', 'Questions with the same name on different pages each keep their own answer', 'They were looked up by name only', '3c18e6a'),
    ('preferences', '25 22:34', 'New', 'Undo for an answer you set, also after a restart', 'A wrong click could only be answered again, not taken back', '9c34e4a'),
    ('preferences', '25 22:34', 'Fix', 'The list stays on the row you were on when the page is filled again', 'It jumped to the first one', '9c34e4a'),
]

KIND = {'New': '🟢 New', 'Better': '🔵 Better', 'Fix': '🟠 Fix', 'Undone': '⚪ Undone'}
A, B = '<!-- navigator -->', '<!-- /navigator -->'
TA, TB = '<!-- timeline -->', '<!-- /timeline -->'
NOTES = code_links.notes()
THERE = code_links.online() if NOTES else {}


def when(t):
    return 'Before' if t == '00 00:00' else f'Dec {t[:2]}, {t[3:]}'


def version_of(t):
    return [v for v in VERSIONS if v[1] <= t][-1]


def slug(h):
    return re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')


def link(key):
    return key + '.md'


PAGES = {}


def commit_link(c, feature):
    """The commit, opened at a page that changed in it: the feature's own page, or else a README. GitHub shows raw text
    there by default; short_path makes it show that one file as a page, with its pictures ("rich diff")."""
    if c not in PAGES:
        got = subprocess.run(['git', '-C', HERE, 'show', '--name-only', '--format=', c], capture_output=True, text=True)
        PAGES[c] = got.stdout.split('\n')
    own = os.path.normpath(os.path.join('docs/how-it-was-made', feature + '.md')).replace(os.sep, '/')
    page = next((x for x in (own, 'README.md', 'fomod_config_manager/README.md') if x in PAGES[c]), '')
    if not page:
        return REPO + c                                 # only code changed: there's nothing to show as a page
    h = hashlib.sha256(page.encode()).hexdigest()
    return f'{REPO}{c}?short_path={h[:7]}#diff-{h}'


def table(rows, feature_column=False):
    out = ['| When | | ' + ('Feature | ' if feature_column else 'Version | ') + 'What changed | Why |', '|---|---|---|---|---|']
    names = {k: n for k, n, _g, _d in FEATURES}
    for f, t, kind, what, why, c in rows:
        w = when(t).replace(' ', '&nbsp;')
        at = w + ' <sub>not&nbsp;out&nbsp;yet</sub>' if c in NOT_ONLINE else f'[{w}]({commit_link(c, f)})' if c else w
        third = f'[{names[f]}]({link(f)})' if feature_column else f'[{version_of(t)[0]}]({{tl}}#{slug(version_of(t)[2])})' if version_of(t)[0] != '0' else '–'
        out.append(f'| {at} | {KIND[kind].replace(" ", "&nbsp;")} | {third} | {what} | {why} |')
    return '\n'.join(out)


def navigator(i, headings):
    """The box at the top of a feature's page: previous, next, all, and what's on this page."""
    here = '../form-converter' == FEATURES[i][0]
    fix = lambda k: ('how-it-was-made/' + k if here and not k.startswith('../') else k.replace('../', '') if here else k) + '.md'
    p, n = FEATURES[i - 1], FEATURES[(i + 1) % len(FEATURES)]
    out = [A, '', f'| ← [{p[1]}]({fix(p[0])}) | [All features]({fix("README")}) · [Main timeline]({fix("TIMELINE")}) | [{n[1]}]({fix(n[0])}) → |', '|:---|:---:|---:|', '']
    if headings:
        out += ['**On this page:** ' + ' · '.join(f'[{h}](#{slug(h)})' for h in headings), '']
    out += ['<details><summary>Go to another feature</summary>', '']
    for g in dict.fromkeys(f[2] for f in FEATURES):
        out.append(f'- **{g}:** ' + ' · '.join(f'**{f[1]}** (you are here)' if f is FEATURES[i] else f'[{f[1]}]({fix(f[0])})' for f in FEATURES if f[2] == g))
    return '\n'.join(out + ['', '</details>', '', B])


def cut(s, a, b):
    return re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n*', '', s, flags=re.S)


def page(i):
    key, name = FEATURES[i][:2]
    path = os.path.normpath(os.path.join(HERE, key + '.md'))
    with open(path, encoding='utf-8') as f:
        s = cut(cut(f.read(), A, B), TA, TB)
    if NOTES:                                           # no notes in the code (yet): leave the tables as they are
        s = cut(s, code_links.CA, code_links.CB)
    rows = [b for b in BUILDS if b[0] == key]
    tl = ('how-it-was-made/' if key.startswith('../') else '') + 'TIMELINE.md'
    n = len(rows)
    first, last = rows[0][1], rows[-1][1]
    block = '\n'.join([TA, '', '## Timeline', '', (f'{n} changes, oldest first.' if n > 1 else 'One change so far.') + ' A time with a link opens the code of that build on GitHub.' + (' Builds marked "not out yet" come with the next update.' if any(b[5] in NOT_ONLINE for b in rows) else ''), '',
                       table(rows).replace('{tl}', tl), '', TB, '', ''])
    # before "What isn't certain" (or "Check it yourself"), so the page ends with how sure it is
    m = re.search(r"(?m)^## (?:What isn't certain|Check it yourself)$", s)
    if NOTES:
        block = code_links.block(os.path.basename(key), re.findall(r'(?m)^## (.+)$', s), slug, NOTES, THERE) + block
    s = s[:m.start()] + block + s[m.start():]
    if NOTES:
        s = code_links.parts(os.path.basename(key), s, NOTES, THERE)
    heads = re.findall(r'(?m)^## (.+)$', s)
    t = re.search(r'(?m)^# .+\n+', s)
    s = s[:t.end()] + navigator(i, heads) + '\n\n' + s[t.end():]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)
    return n, first, last


def main_timeline():
    out = ['# Timeline', '', 'Every build of Fomod & Config Manager, from the first script to now. Times are Pacific Time, December 2026.', '',
           '![The versions on one line, with the number of new features and fixes in each](../images/making/timeline.png)', '',
           '**Navigator:** ' + ' · '.join(f'[{v[2]}](#{slug(v[2])})' for v in VERSIONS), '',
           '**By feature:** ' + ' · '.join(f'[{f[1]}]({f[0]}.md#timeline)' for f in FEATURES), '',
           '## How to read this', '', '| | |', '|---|---|', '| 🟢 New | something that wasn\'t there before |', '| 🔵 Better | something that worked, and works better now |',
           '| 🟠 Fix | something that was wrong |', '| ⚪ Undone | an idea that was taken back |', '',
           '**The word "patch" means two things here.**', '',
           '- **A patch for a mod** is a small file that makes two mods work together. Finding those is what this plugin is for.',
           '- **A patch of this plugin** is a new version of it: 1.0, 1.1, 2.0 and so on. Those are the sections below. Each one is made of many small **builds**, and each row is one change in a build.', '']
    for k, v in enumerate(VERSIONS):
        end = VERSIONS[k + 1][1] if k + 1 < len(VERSIONS) else '99'
        rows = [b for b in BUILDS if v[1] <= b[1] < end]
        n = {x: sum(b[2] == x for b in rows) for x in KIND}
        out += [f'## {v[2]}', '', v[3], '', ' · '.join(f'{KIND[x]}: {n[x]}' for x in KIND if n[x]), '', table(rows, True), '',
                '[↑ Navigator](#timeline)', '']
    out += ['---', '', '**Where this comes from:** the builds since 2.0 come from the history on GitHub, and you can open each one. The ones before that were on one PC only, and come from the '
            'project\'s own log. Changes to the documentation aren\'t listed. Builds marked "not out yet" are finished, and come with the next update.', '', '[← All features](README.md) · [Main page](../../README.md)', '']
    with open(os.path.join(HERE, 'TIMELINE.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))


def overview(stats):
    path = os.path.join(HERE, 'README.md')
    with open(path, encoding='utf-8') as f:
        s = f.read()
    s = cut(s, A, B)
    s = re.sub(r'\| Feature \| What it\'s about \|\n\|---\|---\|\n(?:\|.*\n)+\n*', '\x00', s)
    out = [A, '', '## Navigator', '', '**[Main timeline](TIMELINE.md)**: every version and build of the plugin in order, and what each one was for.', '']
    for g in dict.fromkeys(f[2] for f in FEATURES):
        out += [f'### {g}', '', '| Feature | What it\'s about | Built | Timeline |', '|---|---|---|---|']
        for i, (key, name, grp, about) in enumerate(FEATURES):
            if grp == g:
                n, first, last = stats[i]
                span = when(first) if first == last else f'{when(first)} → {when(last)}'
                out.append(f'| [{name}]({key}.md) | {about} | {span} | [{n} change{"s" * (n != 1)}]({key}.md#timeline) |')
        out.append('')
    nav = '\n'.join(out + [B]) + '\n\n'
    if '\x00' in s:
        s = s.replace('\x00', nav)
    else:
        m = re.search(r'(?m)^## How the work was done$', s)
        s = s[:m.start()] + nav + s[m.start():]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)


if __name__ == '__main__':
    assert [b[1] for b in BUILDS] == sorted(b[1] for b in BUILDS), 'keep the builds in order'
    overview([page(i) for i in range(len(FEATURES))])
    main_timeline()
    print(len(BUILDS), 'changes,', len(FEATURES), 'features')
