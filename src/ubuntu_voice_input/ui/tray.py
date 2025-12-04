import logging
import threading
import gi

# Require Gtk 3.0 and AppIndicator3 0.1
try:
    gi.require_version('Gtk', '3.0')
    gi.require_version('AppIndicator3', '0.1')
    from gi.repository import Gtk, AppIndicator3, GLib
except ValueError:
    # Fallback or error if not available
    # For now, we'll just log and potentially fail later if run
    logging.getLogger(__name__).error("Gtk 3.0 or AppIndicator3 0.1 not found.")
    Gtk = None
    AppIndicator3 = None

from ubuntu_voice_input.pipeline.session import SessionState

logger = logging.getLogger(__name__)

class TrayIcon:
    def __init__(self, controller):
        self.controller = controller
        self.indicator = None
        self.app_id = "ubuntu-voice-input"
        
        if AppIndicator3:
            self.indicator = AppIndicator3.Indicator.new(
                self.app_id,
                "microphone-sensitivity-medium-symbolic", # Default icon
                AppIndicator3.IndicatorCategory.APPLICATION_STATUS
            )
            self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
            self.indicator.set_menu(self._build_menu())
        else:
            logger.warning("AppIndicator3 not available. Tray icon will not work.")

    def _build_menu(self):
        menu = Gtk.Menu()
        
        # Toggle Item
        item_toggle = Gtk.MenuItem(label="Start/Stop Dictation")
        item_toggle.connect('activate', self._on_toggle)
        menu.append(item_toggle)
        
        # Quit Item
        item_quit = Gtk.MenuItem(label="Quit")
        item_quit.connect('activate', self._on_quit)
        menu.append(item_quit)
        
        menu.show_all()
        return menu

    def _on_toggle(self, source):
        self.controller.toggle_dictation()

    def _on_quit(self, source):
        Gtk.main_quit()

    def update_status(self, status: SessionState):
        if not self.indicator:
            return
            
        # Update icon based on status
        # Note: These icon names depend on the system icon theme.
        # microphone-sensitivity-muted-symbolic (Idle)
        # microphone-sensitivity-high-symbolic (Listening)
        # process-working-symbolic (Processing)
        
        icon_name = "microphone-sensitivity-medium-symbolic" # Default
        
        if status == SessionState.IDLE:
            icon_name = "microphone-sensitivity-muted-symbolic"
        elif status == SessionState.LISTENING:
            icon_name = "microphone-sensitivity-high-symbolic"
        elif status == SessionState.PROCESSING:
            icon_name = "process-working-symbolic"
            
        # Use GLib.idle_add to ensure UI updates happen on the main thread
        GLib.idle_add(self.indicator.set_icon_full, icon_name, "Status")

    def run(self):
        """Start the GTK main loop."""
        if Gtk:
            logger.info("Starting GTK main loop...")
            Gtk.main()
