from krita import *
from PyQt5.QtGui import QKeySequence, QIcon
from PyQt5.QtCore import QObject, QEvent
from PyQt5.QtWidgets import qApp

class UndoBlocker(QObject):
    """Intercepts and swallows UNDO key events."""
    def __init__(self, parent, callback):
        super().__init__(parent)

        # self.undo_action = action
        self.callback = callback


    def eventFilter(self, obj, event):
        if event.type() == QEvent.ShortcutOverride or event.type() == QEvent.KeyPress:

            # Combine modifiers and key into one integer
            seq_int = int(event.modifiers()) | event.key()
            seq = QKeySequence(seq_int)
            # self.callback(seq.toString().encode('utf-8', 'ignore').decode('utf-8'))
            
            action = Krita.instance().action("edit_undo")

            # QKeySequence("Ctrl+Z")

            if seq == action.shortcuts()[0]:
                self.callback("Undo Blocked")
                event.accept()
                return True

        return super().eventFilter(obj, event)


class UndoDisableExtension(Extension):
    def __init__(self, parent):
        super().__init__(parent)
        # self.saved_shortcut = "Ctrl+Z"
        self.app = Krita.instance()
        self.action = None

        self.undo_enabled = True
        self.blocker = UndoBlocker(
            parent = self,
            callback = self.show_message
        )

        self.icons:dict = {
            "Disabled" : self.app.icon("object-locked"),
            "Enabled" : self.app.icon("object-unlocked")
        }


    def setup(self):
        pass

    def createActions(self, window):
        # This creates the action that shows up in 'Configure Toolbars'
        self.action = window.createAction("disable_undo_action", "Disable Undo", "tools/scripts")
        self.action.setCheckable(True)
        
        # Set the icon for the toolbar (using Krita's internal 'object-locked' icon)
        self.action.setIcon(self.icons["Enabled"])
        self.action.setText("Block Undo")
        
        # Connect to the logic
        self.action.triggered.connect(lambda: self.toggle_undo(self.action))

    def cleanup(self):
        # Ensure the filter is gone when Krita shuts down or plugin is disabled
        qApp.removeEventFilter(self.blocker)

    def toggle_undo(self, action):
        
        undo_action = self.app.action("edit_undo")
        
        if not undo_action:
            return
        
        qApp.removeEventFilter(self.blocker)

        if self.undo_enabled:
            # LOCKING: Save shortcut and clear it
            self.undo_enabled = False
            qApp.installEventFilter(self.blocker)
            message = "Undo BLOCKED"
            action.setIcon(self.icons["Disabled"])
            self.action.setText("Unblock Undo")
        else:
            # UNLOCKING: Restore shortcut
            self.undo_enabled = True
            qApp.removeEventFilter(self.blocker)
            message = "Undo UNBLOCKED"
            action.setIcon(self.icons["Enabled"])
            self.action.setText("Block Undo")

        self.show_message(message)
        
    def show_message(self, message):
        # Show a quick message on screen
        if self.app.activeWindow() and self.app.activeWindow().activeView():
            self.app.activeWindow().activeView().showFloatingMessage(message, QIcon(), 1000, 1)