"""
Floating indicator window for voice input status.
Shows a small popup on screen corner when recording.
Supports dragging to move the window.
"""
import logging
import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib

from ubuntu_voice_input.pipeline.session import SessionState

logger = logging.getLogger(__name__)


class FloatingIndicator:
    """A floating window that shows recording status. Draggable."""
    
    def __init__(self):
        self.window = None
        self.label = None
        self.current_state = SessionState.IDLE
        
        # Drag state
        self.drag_active = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.saved_position = None  # Remember position between shows
        
        self._create_window()
        
    def _create_window(self):
        """Create the floating window."""
        # Use TOPLEVEL instead of POPUP to allow interaction
        self.window = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.window.set_decorated(False)
        self.window.set_keep_above(True)
        self.window.set_skip_taskbar_hint(True)
        self.window.set_skip_pager_hint(True)
        self.window.set_resizable(False)
        
        # Make window semi-transparent
        screen = self.window.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.window.set_visual(visual)
        self.window.set_app_paintable(True)
        self.window.connect("draw", self._on_draw)
        
        # Enable mouse events for dragging
        self.window.add_events(Gdk.EventMask.BUTTON_PRESS_MASK |
                               Gdk.EventMask.BUTTON_RELEASE_MASK |
                               Gdk.EventMask.POINTER_MOTION_MASK)
        self.window.connect("button-press-event", self._on_button_press)
        self.window.connect("button-release-event", self._on_button_release)
        self.window.connect("motion-notify-event", self._on_motion)
        
        # Create container with event box for cursor change
        event_box = Gtk.EventBox()
        event_box.set_visible_window(False)
        
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        box.set_margin_start(15)
        box.set_margin_end(15)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        
        # Microphone icon (using unicode)
        icon_label = Gtk.Label()
        icon_label.set_markup('<span size="large">🎤</span>')
        box.pack_start(icon_label, False, False, 0)
        
        # Status text
        self.label = Gtk.Label()
        self.label.set_markup('<span foreground="white" size="medium">錄音中...</span>')
        box.pack_start(self.label, False, False, 0)
        
        # Drag hint
        drag_hint = Gtk.Label()
        drag_hint.set_markup('<span foreground="#aaaaaa" size="small">⋮⋮</span>')
        box.pack_start(drag_hint, False, False, 5)
        
        event_box.add(box)
        self.window.add(event_box)
        
        # Set cursor to indicate draggable
        self.window.connect("realize", self._on_realize)
        
        # Position in top-right corner initially
        self._position_window()
        
    def _on_realize(self, widget):
        """Set cursor when window is realized."""
        cursor = Gdk.Cursor.new_from_name(widget.get_display(), "grab")
        if cursor:
            widget.get_window().set_cursor(cursor)
        
    def _on_button_press(self, widget, event):
        """Start dragging."""
        if event.button == 1:  # Left mouse button
            self.drag_active = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            # Change cursor to grabbing
            cursor = Gdk.Cursor.new_from_name(widget.get_display(), "grabbing")
            if cursor:
                widget.get_window().set_cursor(cursor)
            return True
        return False
    
    def _on_button_release(self, widget, event):
        """Stop dragging."""
        if event.button == 1:
            self.drag_active = False
            # Save position for next show
            self.saved_position = self.window.get_position()
            # Change cursor back to grab
            cursor = Gdk.Cursor.new_from_name(widget.get_display(), "grab")
            if cursor:
                widget.get_window().set_cursor(cursor)
            return True
        return False
    
    def _on_motion(self, widget, event):
        """Move window while dragging."""
        if self.drag_active:
            # Get current window position
            win_x, win_y = self.window.get_position()
            # Calculate new position
            new_x = int(win_x + event.x - self.drag_start_x)
            new_y = int(win_y + event.y - self.drag_start_y)
            self.window.move(new_x, new_y)
            return True
        return False
        
    def _position_window(self):
        """Position window in top-right corner of screen (or saved position)."""
        if self.saved_position:
            self.window.move(self.saved_position[0], self.saved_position[1])
            return
            
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor()
        if monitor:
            geometry = monitor.get_geometry()
            
            # Get window size (need to show first to get actual size)
            self.window.show_all()
            width, height = self.window.get_size()
            self.window.hide()
            
            # Position: top-right with some margin
            x = geometry.x + geometry.width - width - 20
            y = geometry.y + 50  # Below top panel
            
            self.window.move(x, y)
    
    def _on_draw(self, widget, cr):
        """Draw rounded rectangle background."""
        width = widget.get_allocated_width()
        height = widget.get_allocated_height()
        radius = 15
        
        # Draw rounded rectangle
        cr.new_path()
        cr.arc(radius, radius, radius, 3.14159, 1.5 * 3.14159)
        cr.arc(width - radius, radius, radius, 1.5 * 3.14159, 2 * 3.14159)
        cr.arc(width - radius, height - radius, radius, 0, 0.5 * 3.14159)
        cr.arc(radius, height - radius, radius, 0.5 * 3.14159, 3.14159)
        cr.close_path()
        
        # Fill with semi-transparent dark background
        if self.current_state == SessionState.LISTENING:
            cr.set_source_rgba(0.8, 0.1, 0.1, 0.9)  # Red for recording
        elif self.current_state == SessionState.PROCESSING:
            cr.set_source_rgba(0.1, 0.5, 0.8, 0.9)  # Blue for processing
        else:
            cr.set_source_rgba(0.2, 0.2, 0.2, 0.9)  # Dark gray
            
        cr.fill()
        
        return False
        
    def update_state(self, state: SessionState):
        """Update the indicator based on session state."""
        self.current_state = state
        
        def _update():
            if state == SessionState.LISTENING:
                self.label.set_markup('<span foreground="white" size="medium" weight="bold">錄音中...</span>')
                if self.saved_position:
                    self.window.move(self.saved_position[0], self.saved_position[1])
                else:
                    self._position_window()
                self.window.show_all()
            elif state == SessionState.PROCESSING:
                self.label.set_markup('<span foreground="white" size="medium">辨識中...</span>')
                self.window.queue_draw()  # Redraw with new color
            else:  # IDLE
                self.window.hide()
            return False
        
        GLib.idle_add(_update)
    
    def show(self):
        """Show the indicator."""
        GLib.idle_add(self.window.show_all)
        
    def hide(self):
        """Hide the indicator."""
        GLib.idle_add(self.window.hide)

