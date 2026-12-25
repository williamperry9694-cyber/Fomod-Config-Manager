"""The tick box "Make a backup", for every question that makes one."""

from PyQt6.QtWidgets import QCheckBox, QMessageBox

from .lang import tr

SETTING = 'make_backups'
STARTS = [lambda: True]         # the plugin puts its setting here


# NOTE: Each question has its own box, and it's ticked every time the question opens. Unticking counts once, for that
# question. Settings has the lasting switch: it decides how the boxes start.
# More: docs/how-it-was-made/patch-only-changes.md#without-a-backup
def box(parent=None):
    b = QCheckBox(tr('Make a backup'), parent)
    b.setChecked(bool(STARTS[0]()))
    b.setToolTip(tr('Ticked: the old files are kept, so you can undo this.\nUnticked: saves space, but this can\'t be undone, and neither can earlier changes to the same mod.\n'
                    'It counts for this one time. How the box starts is in Settings.'))
    return b


def tail(on, warn=True):
    """The end of a button's description or tooltip: what happens to the old files with the box as it is now."""
    if on:
        return tr('The old files are backed up first.')
    t = tr('The old files aren\'t kept.')
    return f'<span style="color:#f0c04a">{t}</span>' if warn else t


def cant():
    return tr('⚠ Without a backup, you can\'t undo this.')


def ask(message, text, kept, tip=''):
    """Puts the box into a QMessageBox. `text` stays; `kept` is what it says about undoing while the box is ticked. Add the
    Yes button first: its tooltip is `tip`, and what happens to the old files."""
    b = box(message)
    message.setCheckBox(b)

    def say(_on=None):
        message.setText(text + '\n\n' + (kept if b.isChecked() else cant()))
        yes = message.button(QMessageBox.StandardButton.Yes)
        if yes is not None:
            yes.setToolTip((tip + '\n' if tip else '') + tail(b.isChecked(), False))
    b.toggled.connect(say)
    say()
    return b


def question(parent, title, text, kept):
    """A yes/no question with the box. -> (yes, make a backup)"""
    m = QMessageBox(QMessageBox.Icon.Question, title, '', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, parent)
    b = ask(m, text, kept)
    yes = m.exec() == QMessageBox.StandardButton.Yes
    return yes, b.isChecked()
