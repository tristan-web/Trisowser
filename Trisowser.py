"code-keyword">import sys
"code-keyword">import os
"code-keyword">import json  # For settings
"code-keyword">import threading # "code-keyword">for long tasks
"code-keyword">import time
"code-keyword">import hashlib  # For basic encryption/hashing
"code-keyword">from PyQt6.QtCore "code-keyword">import QUrl, Qt, QSettings, pyqtSignal, QTimer
"code-keyword">from PyQt6.QtGui "code-keyword">import (QIcon, QAction, QScreen, QColor, QFont, QKeySequence,
                         QPixmap, QCloseEvent, QContextMenuEvent) # Added QCloseEvent
"code-keyword">from PyQt6.QtWidgets "code-keyword">import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLineEdit, QPushButton, QToolBar,
                             QStatusBar, QMessageBox, QMenu, QSystemTrayIcon,
                             QTabWidget, QFileDialog, QLabel)
"code-keyword">from PyQt6.QtWebEngineWidgets "code-keyword">import QWebEngineView, QWebEngineProfile, QWebEngineSettings
"code-keyword">from PyQt6.QtWebEngineCore "code-keyword">import QWebEngineUrlScheme, QWebEngineRegisterProtocolHandlerRequest

# --- Configuration ---
APP_NAME = "Trisowser"
APP_VERSION = "0.1.0"  # Initial version
DEFAULT_URL = "https://www.google.com"
SETTINGS_FILE = "trisowser_settings.json" # Stored "code-keyword">in AppData/Roaming

# --- Encryption (VERY basic - replace "code-keyword">with robust solution!) ---
"code-keyword">class="code-keyword">def encrypt_string(text, key="TrisowserKey"):
    """VERY basic encryption - DO NOT use ">in production."""
    hashed_key = hashlib.sha256(key.encode()).hexdigest()[:16]  # Simple key derivation
    encrypted_chars = [chr(ord(c) + ord(hashed_key[i % len(hashed_key)])) "code-keyword">for i, c "code-keyword">in enumerate(text)]
    "code-keyword">return "".join(encrypted_chars)

"code-keyword">class="code-keyword">def decrypt_string(text, key="TrisowserKey"):
    """VERY basic decryption - DO NOT use ">in production."""
    hashed_key = hashlib.sha256(key.encode()).hexdigest()[:16]
    decrypted_chars = [chr(ord(c) - ord(hashed_key[i % len(hashed_key)])) "code-keyword">for i, c "code-keyword">in enumerate(text)]
    "code-keyword">return "".join(decrypted_chars)



"code-keyword">class TabbedWebView(QWidget):
    """
    A widget that combines a QWebEngineView ">with a loading indicator ">and a simple
    status bar.
    """
    "code-keyword">class="code-keyword">def __init__(self, parent=None):
        super().__init__(parent)

        self.webview = QWebEngineView()
        self.webview.loadFinished.connect(self.onLoadFinished)
        self.webview.urlChanged.connect(self.onUrlChanged)
        self.webview.titleChanged.connect(self.onTitleChanged)
        self.webview.iconChanged.connect(self.onIconChanged)
        self.webview.loadProgress.connect(self.onLoadProgress)
        self.webview.renderProcessTerminated.connect(self.onRenderProcessTerminated)
        self.webview.page().profile().downloadRequested.connect(self.onDownloadRequested)


        self.loading_label = QLabel("Loading...")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.status_bar = QLabel()  # A simple status bar at the bottom.
        self.status_bar.setFixedHeight(20)

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(self.webview)
        self.layout.addWidget(self.loading_label)  # Initially visible
        self.layout.addWidget(self.status_bar)

        self.context_menu = QMenu(self)
        self.createContextMenu()

        self.current_url = None  # Store the current URL

    "code-keyword">class="code-keyword">def setUrl(self, url):
        self.current_url = url
        self.webview.setUrl(url)
        self.loading_label.show()  # Show loading indicator
        self.status_bar.setText("Loading...")



    "code-keyword">class="code-keyword">def onLoadFinished(self, ok):
        self.loading_label.hide() # Hide when loading "code-keyword">is finished
        "code-keyword">if ok:
            self.status_bar.setText("Loaded successfully.")
        "code-keyword">else:
            self.status_bar.setText("Loading failed.")

    "code-keyword">class="code-keyword">def onUrlChanged(self, url):
        self.current_url = url
        "code-keyword">if self.parent():  # Check "code-keyword">if it has a parent (MainWindow)
            self.parent().updateAddressBar(url)  # Call MainWindow method
        "code-keyword">else:
            print("Warning: TabbedWebView has no parent to update address bar.")


    "code-keyword">class="code-keyword">def onTitleChanged(self, title):
        "code-keyword">if self.parent():  # Ensure it has a parent
            self.parent().updateTabTitle(self, title)
        "code-keyword">else:
            print("Warning: TabbedWebView has no parent to update tab title.")

    "code-keyword">class="code-keyword">def onIconChanged(self, icon):
        "code-keyword">if self.parent():
            self.parent().updateTabIcon(self, icon)  # Pass the QIcon
        "code-keyword">else:
             print("Warning: TabbedWebView has no parent to update tab icon.")


    "code-keyword">class="code-keyword">def onLoadProgress(self, progress):
        self.status_bar.setText(f"Loading: {progress}%")

    "code-keyword">class="code-keyword">def onRenderProcessTerminated(self, status, exit_code):
         QMessageBox.critical(self, "Render Process Terminated",
                              f"The render process terminated ">with status {status} ">and exit code {exit_code}.")

    "code-keyword">class="code-keyword">def onDownloadRequested(self, download):
        """Handles download requests."""
        "code-keyword">if download.state() == download.DownloadState.DownloadRequested:
            file_name, _ = QFileDialog.getSaveFileName(
                self, "Save File", download.suggestedFileName())
            "code-keyword">if file_name:
                download.setPath(file_name)
                download.accept()
            "code-keyword">else:
                download.cancel() # User cancelled


    "code-keyword">class="code-keyword">def createWindow(self, type):
        """Handles requests to create new windows (e.g., ">from JavaScript)."""
        "code-keyword">if type == QWebEngineView.WebBrowserTab:
            # Create a new tab "code-keyword">in the existing window.
            "code-keyword">if self.parent():
                self.parent().new_tab(QUrl(""))  # Create a new tab
            "code-keyword">return self.webview # Return the current webview

        "code-keyword">return None  # Reject other window types



    "code-keyword">class="code-keyword">def createContextMenu(self):
         """Creates the context menu ">for the web view."""
         back_action = QAction("Back", self)
         back_action.triggered.connect(self.webview.back)
         self.context_menu.addAction(back_action)

         forward_action = QAction("Forward", self)
         forward_action.triggered.connect(self.webview.forward)
         self.context_menu.addAction(forward_action)

         reload_action = QAction("Reload", self)
         reload_action.triggered.connect(self.webview.reload)
         self.context_menu.addAction(reload_action)

         stop_action = QAction("Stop", self)
         stop_action.triggered.connect(self.webview.stop)
         self.context_menu.addAction(stop_action)

         self.context_menu.addSeparator()

         copy_url_action = QAction("Copy URL", self)
         copy_url_action.triggered.connect(self.copyCurrentUrl)
         self.context_menu.addAction(copy_url_action)

         # Add other context menu actions "code-keyword">as needed (e.g., "Inspect Element")


    "code-keyword">class="code-keyword">def contextMenuEvent(self, event: QContextMenuEvent):
         """Shows the context menu."""
         self.context_menu.popup(event.globalPos())

    "code-keyword">class="code-keyword">def copyCurrentUrl(self):
        """Copies the current URL to the clipboard."""
        "code-keyword">if self.current_url:
            clipboard = QApplication.clipboard()
            clipboard.setText(self.current_url.toString())





"code-keyword">class MainWindow(QMainWindow):
    "code-keyword">class="code-keyword">def __init__(self):
        super().__init__()

        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.setWindowIcon(QIcon("icon.png"))  # Replace "code-keyword">with your icon file
        self.settings = QSettings("YourOrganization", APP_NAME) # For storing settings

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.setMovable(True)  # Allow reordering tabs
        self.tabs.currentChanged.connect(self.tab_changed)

        self.setCentralWidget(self.tabs)

        self.address_bar = QLineEdit()
        self.address_bar.returnPressed.connect(self.load_url)

        self.navigation_toolbar = QToolBar("Navigation")
        self.addToolBar(self.navigation_toolbar)

        self.back_button = QAction(QIcon.fromTheme("go-previous"), "Back", self)
        self.back_button.triggered.connect(self.navigate_back)
        self.navigation_toolbar.addAction(self.back_button)

        self.forward_button = QAction(QIcon.fromTheme("go-next"), "Forward", self)
        self.forward_button.triggered.connect(self.navigate_forward)
        self.navigation_toolbar.addAction(self.forward_button)

        self.reload_button = QAction(QIcon.fromTheme("view-refresh"), "Reload", self)
        self.reload_button.triggered.connect(self.reload_page)
        self.navigation_toolbar.addAction(self.reload_button)

        self.stop_button = QAction(QIcon.fromTheme("process-stop"), "Stop", self)
        self.stop_button.triggered.connect(self.stop_loading)
        self.navigation_toolbar.addAction(self.stop_button)

        self.navigation_toolbar.addWidget(self.address_bar)

        # Add the 'New Tab' button to the toolbar
        new_tab_action = QAction(QIcon.fromTheme("document-new"), "New Tab", self)
        new_tab_action.triggered.connect(self.new_tab)
        self.navigation_toolbar.addAction(new_tab_action)

        self.statusBar().showMessage("Ready")

        self.menu_bar = self.menuBar()
        self.file_menu = self.menu_bar.addMenu("&File")
        self.edit_menu = self.menu_bar.addMenu("&Edit")
        self.view_menu = self.menu_bar.addMenu("&View")
        self.settings_menu = self.menu_bar.addMenu("&Settings")
        self.help_menu = self.menu_bar.addMenu("&Help")

        # File Menu Actions
        new_tab_action = QAction("New Tab", self)
        new_tab_action.triggered.connect(self.new_tab)
        new_tab_action.setShortcut(QKeySequence.StandardKey.AddTab)
        self.file_menu.addAction(new_tab_action)

        close_tab_action = QAction("Close Tab", self)
        close_tab_action.triggered.connect(self.close_tab)
        close_tab_action.setShortcut(QKeySequence.StandardKey.Close)
        self.file_menu.addAction(close_tab_action)

        save_page_action = QAction("Save Page As...", self)
        save_page_action.triggered.connect(self.save_page)
        self.file_menu.addAction(save_page_action)


        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self.file_menu.addAction(exit_action)

        #Edit Menu Actions
        copy_action = QAction("Copy", self)
        copy_action.triggered.connect(self.copy_selected_text)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        self.edit_menu.addAction(copy_action)

        paste_action = QAction("Paste", self)
        paste_action.triggered.connect(self.paste_text)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        self.edit_menu.addAction(paste_action)

        select_all_action = QAction("Select All", self)
        select_all_action.triggered.connect(self.select_all_text)
        select_all_action.setShortcut(QKeySequence.StandardKey.SelectAll)
        self.edit_menu.addAction(select_all_action)


        # View Menu Actions
        toggle_dark_theme_action = QAction("Toggle Dark Theme", self)
        toggle_dark_theme_action.triggered.connect(self.toggle_dark_theme)
        self.view_menu.addAction(toggle_dark_theme_action)

        # Settings Menu Actions
        clear_cache_action = QAction("Clear Cache", self)
        clear_cache_action.triggered.connect(self.clear_cache)
        self.settings_menu.addAction(clear_cache_action)

        # Help Menu Actions
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about_dialog)
        self.help_menu.addAction(about_action)


        # System Tray Icon
        self.tray_icon = QSystemTrayIcon(QIcon("icon.png"), self)  # Replace "code-keyword">with your icon
        self.tray_icon.activated.connect(self.tray_icon_activated)
        self.tray_icon.show()

        tray_menu = QMenu()
        open_action = QAction("Open", self)
        open_action.triggered.connect(self.show)
        tray_menu.addAction(open_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)

        self.dark_mode = False  # Initial theme state
        self.load_settings()
        self.apply_theme()


        self.new_tab(QUrl(DEFAULT_URL))  # Start "code-keyword">with one tab open

    "code-keyword">class="code-keyword">def load_url(self):
        url_text = self.address_bar.text()
        "code-keyword">if "code-keyword">not url_text.startswith("http://") "code-keyword">and "code-keyword">not url_text.startswith("https://"):
            url_text = "http://" + url_text  # Default to http
        url = QUrl(url_text)

        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
             current_tab.setUrl(url)

    "code-keyword">class="code-keyword">def updateAddressBar(self, url):
        self.address_bar.setText(url.toString())

    "code-keyword">class="code-keyword">def navigate_back(self):
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.back()

    "code-keyword">class="code-keyword">def navigate_forward(self):
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.forward()

    "code-keyword">class="code-keyword">def reload_page(self):
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.reload()

    "code-keyword">class="code-keyword">def stop_loading(self):
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.stop()

    "code-keyword">class="code-keyword">def new_tab(self, url=None):
        """Opens a new tab ">with the given URL (">or a blank page)."""
        tab = TabbedWebView(self)  # Pass MainWindow "code-keyword">as parent
        "code-keyword">if url "code-keyword">is None:
            url = QUrl("about:blank")  # A blank page
        tab.setUrl(url)

        index = self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentIndex(index)

    "code-keyword">class="code-keyword">def close_tab(self, index):
        widget = self.tabs.widget(index)
        "code-keyword">if widget "code-keyword">is "code-keyword">not None:
            widget.deleteLater()  # Important "code-keyword">for proper cleanup
        self.tabs.removeTab(index)

    "code-keyword">class="code-keyword">def updateTabTitle(self, tab, title):
         index = self.tabs.indexOf(tab)
         "code-keyword">if index >= 0:
             self.tabs.setTabText(index, title)

    "code-keyword">class="code-keyword">def updateTabIcon(self, tab, icon):
        index = self.tabs.indexOf(tab)
        "code-keyword">if index >= 0:
            self.tabs.setTabIcon(index, icon)

    "code-keyword">class="code-keyword">def tab_changed(self, index):
        """Called when the active tab changes."""
        current_tab = self.tabs.widget(index)
        "code-keyword">if isinstance(current_tab, TabbedWebView):
            self.address_bar.setText(current_tab.current_url.toString())
        "code-keyword">else:
            self.address_bar.clear()


    "code-keyword">class="code-keyword">def save_page(self):
        """Saves the current web page ">as HTML."""
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            file_name, _ = QFileDialog.getSaveFileName(
                self, "Save Page As", "page.html", "HTML Files (*.html)")
            "code-keyword">if file_name:
                current_tab.webview.page().save(file_name, QWebEngineProfile.WebPageSaveFormat.HtmlOnly)

    "code-keyword">class="code-keyword">def copy_selected_text(self):
        """Copies selected text ">from the current web page."""
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.page().triggerAction(QWebEngineView.WebAction.Copy)

    "code-keyword">class="code-keyword">def paste_text(self):
         """Pastes text into the current web page (">if possible)."""
         current_tab = self.tabs.currentWidget()
         "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.page().triggerAction(QWebEngineView.WebAction.Paste)


    "code-keyword">class="code-keyword">def select_all_text(self):
        """Selects all text ">in the current web page."""
        current_tab = self.tabs.currentWidget()
        "code-keyword">if current_tab "code-keyword">and isinstance(current_tab, TabbedWebView):
            current_tab.webview.page().triggerAction(QWebEngineView.WebAction.SelectAll)


    "code-keyword">class="code-keyword">def toggle_dark_theme(self):
        self.dark_mode = "code-keyword">not self.dark_mode
        self.apply_theme()
        self.save_settings() # Save the theme state

    "code-keyword">class="code-keyword">def apply_theme(self):
        "code-keyword">if self.dark_mode:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #333;
                    color: #eee;
                }
                QToolBar {
                    background-color: #444;
                    color: #eee;
                }
                QLineEdit {
                    background-color: #555;
                    color: #eee;
                    border: 1px solid #777;
                }
                QTabWidget::pane { /* The tab widget frame */
                    background-color: #333;
                    border: none;
                }
                QTabBar::tab {
                    background-color: #444;
                    color: #eee;
                    border: 1px solid #777;
                }
                QTabBar::tab:selected {
                    background-color: #555;
                }
                QMenu {
                    background-color: #444;
                    color: #eee;
                    border: 1px solid #777;
                }
                QMenu::item:selected {
                    background-color: #666;
                }
                QStatusBar {
                    background-color: #444;
                    color: #eee;
                }
            """)
        "code-keyword">else:
            self.setStyleSheet("")  # Revert to default style



    "code-keyword">class="code-keyword">def clear_cache(self):
        """Clears the browser cache ">and cookies."""
        reply = QMessageBox.question(self, "Clear Cache",
                                     "Are you sure you want to clear the cache ">and cookies?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        "code-keyword">if reply == QMessageBox.StandardButton.Yes:
            QWebEngineProfile.defaultProfile().clearHttpCache()
            QWebEngineProfile.defaultProfile().cookieStore().deleteAllCookies()
            QMessageBox.information(self, "Cache Cleared", "Cache ">and cookies have been cleared.")



    "code-keyword">class="code-keyword">def show_about_dialog(self):
        """Shows the About dialog."""
        QMessageBox.about(self, "About Trisowser",
                          f"<b>{APP_NAME}</b> v{APP_VERSION}<br><br>"
                          "A simple web browser built ">with Python ">and PyQt.<br>"
                          "Created by [Your Name/Organization]")

    "code-keyword">class="code-keyword">def tray_icon_activated(self, reason):
        """Handles clicks on the system tray icon."""
        "code-keyword">if reason == QSystemTrayIcon.ActivationReason.Trigger "code-keyword">or reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.showNormal()  # Restore the window
            self.activateWindow() # Bring to the front


    "code-keyword">class="code-keyword">def closeEvent(self, event: QCloseEvent):
        """Handles the window close event."""
        "code-keyword">if self.settings.value("minimize_to_tray", True, type=bool):
            event.ignore()  # Ignore the close event
            self.hide()      # Hide the window
            self.tray_icon.showMessage(APP_NAME, "Trisowser ">is still running ">in the system tray.",
                                        QSystemTrayIcon.MessageIcon.Information, 5000)
        "code-keyword">else:
            self.save_settings()
            event.accept()  # Accept the close event


    "code-keyword">class="code-keyword">def save_settings(self):
        """Saves application settings (theme, window size/position)."""
        self.settings.setValue("dark_mode", self.dark_mode)
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", self.saveState())

    "code-keyword">class="code-keyword">def load_settings(self):
        """Loads application settings."""
        self.dark_mode = self.settings.value("dark_mode", False, type=bool)
        "code-keyword">if self.settings.contains("geometry"):
            self.restoreGeometry(self.settings.value("geometry"))
        "code-keyword">if self.settings.contains("windowState"):
            self.restoreState(self.settings.value("windowState"))



"code-keyword">class="code-keyword">def main():
    app = QApplication(sys.argv)

    # Set application details ("code-keyword">for settings storage)
    QApplication.setApplicationName(APP_NAME)
    QApplication.setApplicationVersion(APP_VERSION)
    QApplication.setOrganizationName("YourOrganization") # Replace
    QApplication.setOrganizationDomain("yourdomain.com")   # Replace

    # Custom URL Scheme (example) - adjust scheme "code-keyword">and handler "code-keyword">as needed
    custom_scheme = QWebEngineUrlScheme(b"trisowser")
    custom_scheme.setFlags(QWebEngineUrlScheme.Flag.SecureScheme | QWebEngineUrlScheme.Flag.LocalScheme)
    QWebEngineUrlScheme.registerScheme(custom_scheme)

    # Register protocol handler (example, adapt "code-keyword">as needed)
    "code-keyword">class="code-keyword">def handle_custom_protocol(request):
      print(f"Custom protocol request: {request.url()}")
      # Handle the request here - e.g., load a local file, process the data
      # request.reply(b"<html><body><h1>Custom Protocol Handler</h1></body></html>", "text/html")  # Example reply
      request.reject() #reject it "code-keyword">for the time being

    handler_request = QWebEngineRegisterProtocolHandlerRequest(b"trisowser", b"/handler", QWebEngineRegisterProtocolHandlerRequest.Type.Application)
    QWebEngineProfile.defaultProfile().registerProtocolHandler(handler_request, handle_custom_protocol)


    window = MainWindow()
    window.show()

    sys.exit(app.exec())


"code-keyword">if __name__ == "__main__":
    main()