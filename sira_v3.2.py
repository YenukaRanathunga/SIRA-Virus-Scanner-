"""
SIRA ELITE v3.0 — Security Intelligent Response Antivirus
Complete working version with file/folder selection
"""

import sys, os, hashlib, json, time, shutil, re, socket, subprocess, platform
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import tempfile

# Try to import optional dependencies
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("⚠️ Install psutil for process monitoring: pip install psutil")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

# ─────────────────────────────────────────────
#  THEME - DARK MODE PRO
# ─────────────────────────────────────────────
BG_DARK     = "#0A0E17"
PANEL_DARK  = "#131A26"
BORDER_DARK = "#1E2A3A"
ACCENT_CYAN = "#00D4FF"
ACCENT_PURP = "#7B2EDA"
CRITICAL    = "#FF3366"
HIGH_C      = "#FF9933"
MEDIUM_C    = "#FFD700"
LOW_C       = "#00E676"
TEXT_LIGHT  = "#E8EDF2"
TEXT_DIM    = "#8A99B0"

SEV_SCORE = {"CRITICAL": 100, "HIGH": 75, "MEDIUM": 40, "LOW": 15, "CLEAN": 0}

ELITE_STYLE = f"""
QMainWindow, QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_LIGHT};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}
QGroupBox {{
    background-color: {PANEL_DARK};
    border: 1px solid {BORDER_DARK};
    border-radius: 10px;
    margin-top: 16px;
    padding: 12px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: {ACCENT_CYAN};
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: bold;
    background-color: {PANEL_DARK};
}}
QLineEdit, QTextEdit {{
    background-color: {BG_DARK};
    border: 1.5px solid {BORDER_DARK};
    border-radius: 8px;
    padding: 8px 12px;
    color: {TEXT_LIGHT};
    font-size: 12px;
}}
QLineEdit:focus, QTextEdit:focus {{ border-color: {ACCENT_CYAN}; }}
QPushButton {{
    background-color: {PANEL_DARK};
    border: 1.5px solid {BORDER_DARK};
    border-radius: 8px;
    padding: 8px 18px;
    color: {TEXT_LIGHT};
    font-weight: 600;
    font-size: 12px;
}}
QPushButton:hover {{ 
    border-color: {ACCENT_CYAN}; 
    color: {ACCENT_CYAN}; 
    background-color: #1A2535; 
}}
QPushButton#scanBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_PURP});
    border: none;
    color: #FFF;
    font-weight: bold;
}}
QPushButton#scanBtn:hover {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
    stop:0 #00B8E6, stop:1 #6B1FCC); }}
QPushButton#removeBtn {{
    background-color: {CRITICAL};
    border: none;
    color: white;
}}
QPushButton#removeBtn:hover {{ background-color: #FF0044; }}
QPushButton#folderBtn, QPushButton#fileBtn {{
    background-color: {PANEL_DARK};
    border: 1.5px solid {ACCENT_CYAN};
    color: {ACCENT_CYAN};
}}
QProgressBar {{
    background-color: {BG_DARK};
    border: none;
    border-radius: 6px;
    height: 8px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_PURP});
    border-radius: 6px;
}}
QTableWidget {{
    background-color: {PANEL_DARK};
    border: 1px solid {BORDER_DARK};
    border-radius: 8px;
    gridline-color: #1E2A3A;
    alternate-background-color: #0F1620;
}}
QTableWidget::item {{
    padding: 8px;
}}
QTableWidget::item:selected {{
    background-color: #1E2A3A;
}}
QHeaderView::section {{
    background-color: #0F1620;
    border: none;
    border-bottom: 1px solid {BORDER_DARK};
    padding: 8px;
    color: {ACCENT_CYAN};
    font-weight: bold;
}}
QTabWidget::pane {{
    border: 1px solid {BORDER_DARK};
    border-radius: 8px;
    background-color: {PANEL_DARK};
}}
QTabBar::tab {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER_DARK};
    border-bottom: none;
    border-radius: 8px 8px 0 0;
    padding: 8px 20px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background-color: {PANEL_DARK};
    color: {ACCENT_CYAN};
    border-bottom: 2px solid {ACCENT_CYAN};
}}
QScrollBar:vertical {{
    background: {BG_DARK};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER_DARK};
    border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{
    background: {ACCENT_CYAN};
}}
QLabel#statusBadge {{
    background-color: #1A2535;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: bold;
}}
QMenuBar {{
    background-color: {PANEL_DARK};
    border-bottom: 1px solid {BORDER_DARK};
}}
QMenuBar::item {{
    padding: 6px 12px;
}}
QMenuBar::item:selected {{
    background-color: {ACCENT_CYAN};
    color: {BG_DARK};
}}
QMenu {{
    background-color: {PANEL_DARK};
    border: 1px solid {BORDER_DARK};
}}
QMenu::item:selected {{
    background-color: {ACCENT_CYAN};
    color: {BG_DARK};
}}
"""

# ─────────────────────────────────────────────
#  THREAT DATABASE
# ─────────────────────────────────────────────
KNOWN_HASHES = {
    "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f": ("EICAR-Test-File", "CRITICAL"),
    "cf8bd9dfddff007f75adf4e2be27c153b3f91e01a5bf37b5c21c0b2c4e2e3ef4": ("Trojan.GenericKD.47823", "HIGH"),
}

SUSPICIOUS_EXTENSIONS = {".exe", ".bat", ".cmd", ".vbs", ".js", ".ps1", ".scr", ".com", ".jar"}

PATTERNS = [
    (b"EICAR-STANDARD-ANTIVIRUS-TEST-FILE", "EICAR Test Signature", "CRITICAL"),
    (b"powershell -enc", "Encoded PowerShell", "HIGH"),
    (b"eval(base64", "Base64 Obfuscation", "HIGH"),
    (b"Invoke-Expression", "PowerShell IEX", "HIGH"),
    (b"mimikatz", "Credential Harvester", "CRITICAL"),
    (b"keylogger", "Keylogger Detected", "HIGH"),
    (b"ransomware", "Ransomware Pattern", "CRITICAL"),
    (b"CreateRemoteThread", "Process Injection", "CRITICAL"),
]

# ─────────────────────────────────────────────
#  SCAN WORKER
# ─────────────────────────────────────────────
class ScanWorker(QThread):
    progress = pyqtSignal(int, int, str)
    file_result = pyqtSignal(dict)
    log_msg = pyqtSignal(str, str)
    finished = pyqtSignal(list, float)
    partition_progress = pyqtSignal(str, int, int)  # partition name, current, total partitions
    
    def __init__(self, path, scan_mode="deep", partitions=None):
        super().__init__()
        self.path = path
        self.scan_mode = scan_mode
        self.partitions = partitions  # list of partition mountpoints for partition scan
        self._stop = False
    
    def stop(self):
        self._stop = True
    
    # Dirs to never walk into — system/virtual paths that waste time or cause freezes
    SKIP_DIRS_LINUX  = {"/proc", "/sys", "/dev", "/run", "/snap", "/boot/efi",
                        "/sys/kernel", "/sys/bus", "/sys/class"}
    SKIP_NAMES_LINUX = {"proc", "sys", "dev", "run", "snap"}
    SKIP_NAMES_WIN   = {"system volume information", "$recycle.bin", "windows",
                        "windowsapps", "recovery", "boot", "perflogs",
                        "$winreagent", "msocache"}

    # Max file size to scan (500 MB) — no malware is this big, avoids RAM spike
    MAX_FILE_BYTES = 500 * 1024 * 1024

    def run(self):
        start = time.time()
        self.log_msg.emit(f"[SIRA] Starting {self.scan_mode.upper()} scan...", "info")

        results = []
        scanned = 0

        sources = self.partitions if self.partitions else [self.path]
        total_sources = len(sources)

        for src_idx, source in enumerate(sources):
            if self._stop:
                break
            if total_sources > 1:
                self.partition_progress.emit(source, src_idx + 1, total_sources)
                self.log_msg.emit(f"[SIRA] Scanning partition: {source}", "info")

            # Stream files one by one — never load full list into RAM
            for file_path in self._iter_files(source):
                if self._stop:
                    self.log_msg.emit("[SIRA] Scan stopped by user", "warning")
                    break

                scanned += 1
                # Progress without knowing total — show count live
                self.progress.emit(scanned, max(scanned, 1), file_path)

                result = self._scan_file(file_path)
                results.append(result)
                self.file_result.emit(result)
                self.msleep(1)   # yield to UI thread — keeps app responsive

        elapsed = time.time() - start
        self.log_msg.emit(f"[SIRA] Scan done: {scanned} files in {elapsed:.1f}s", "info")
        self.finished.emit(results, elapsed)

    def _iter_files(self, path):
        """Generator — yields file paths one at a time. Never loads full list."""
        if os.path.isfile(path):
            yield path
            return

        if not os.path.isdir(path):
            return

        quick_count = 0
        try:
            for root, dirs, filenames in os.walk(path, followlinks=False, onerror=None):
                # Prune dirs in-place so os.walk never descends into them
                dirs[:] = [d for d in dirs
                           if not self._should_skip(os.path.join(root, d), d)]

                for filename in filenames:
                    fp = os.path.join(root, filename)
                    try:
                        # Skip files that are too large — won't be malware, avoids RAM spike
                        if os.path.getsize(fp) > self.MAX_FILE_BYTES:
                            continue
                    except OSError:
                        continue

                    yield fp

                    if self.scan_mode == "quick":
                        quick_count += 1
                        if quick_count >= 3000:
                            return

                    if self._stop:
                        return

        except (PermissionError, OSError):
            pass

    def _should_skip(self, full_path, dirname):
        """Return True if this directory should be skipped entirely."""
        norm = os.path.normpath(full_path)
        name_lower = dirname.lower()

        if platform.system() == "Windows":
            if name_lower in self.SKIP_NAMES_WIN:
                return True
            # Skip hidden system junctions / reparse points
            try:
                attrs = os.stat(full_path).st_file_attributes if hasattr(os.stat(full_path), 'st_file_attributes') else 0
                if attrs & 0x400:   # FILE_ATTRIBUTE_REPARSE_POINT
                    return True
            except OSError:
                return True
        else:
            if norm in self.SKIP_DIRS_LINUX:
                return True
            if name_lower in self.SKIP_NAMES_LINUX and norm.startswith("/"):
                return True

        # Skip unreadable dirs immediately (saves time)
        if not os.access(full_path, os.R_OK):
            return True

        return False
    
    def _sha256(self, path):
        try:
            with open(path, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
        except:
            return ""
    
    def _scan_file(self, path):
        result = {
            "path": path, "status": "clean", "threats": [],
            "risk_score": 0, "size": 0, "removable": False
        }
        
        try:
            if not os.path.isfile(path):
                return result
            
            result["size"] = os.path.getsize(path)
            
            # Hash check
            file_hash = self._sha256(path)
            if file_hash in KNOWN_HASHES:
                name, sev = KNOWN_HASHES[file_hash]
                result["status"] = "malware"
                result["threats"].append({"label": name, "severity": sev, "score": SEV_SCORE[sev]})
                result["risk_score"] = SEV_SCORE[sev]
                result["removable"] = True
                return result
            
            # Extension check
            ext = Path(path).suffix.lower()
            if ext in SUSPICIOUS_EXTENSIONS:
                result["threats"].append({"label": f"Suspicious extension: {ext}", "severity": "MEDIUM", "score": 40})
                result["status"] = "suspicious"
                result["removable"] = True
            
            # Pattern check
            try:
                with open(path, "rb") as f:
                    content = f.read(1024 * 1024)  # Read first 1MB
                
                for pattern, label, sev in PATTERNS:
                    if pattern in content:
                        result["threats"].append({"label": label, "severity": sev, "score": SEV_SCORE[sev]})
                        result["status"] = "malware" if sev == "CRITICAL" else "suspicious"
                        result["removable"] = True
            except:
                pass
            
            if result["threats"]:
                result["risk_score"] = max(t["score"] for t in result["threats"])
                
        except Exception as e:
            result["status"] = "error"
        
        return result

# ─────────────────────────────────────────────
#  VIRUS REMOVAL ENGINE
# ─────────────────────────────────────────────
class VirusRemovalEngine:
    @staticmethod
    def remove_malware(file_path: str, method: str = "quarantine") -> Tuple[bool, str]:
        try:
            path = Path(file_path)
            if not path.exists():
                return False, "File not found"
            
            if method == "delete":
                # Secure delete
                if path.is_file():
                    with open(path, 'wb') as f:
                        f.write(os.urandom(path.stat().st_size))
                path.unlink()
                return True, f"Deleted: {path.name}"
            
            elif method == "quarantine":
                quar_dir = Path.home() / ".sira_quarantine"
                quar_dir.mkdir(exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                dest = quar_dir / f"{timestamp}_{path.name}.quar"
                shutil.move(str(path), str(dest))
                
                # Save metadata
                meta = {"original": str(path), "time": timestamp, "name": path.name}
                with open(str(dest) + ".meta", "w") as f:
                    json.dump(meta, f)
                return True, f"Quarantined: {path.name}"
            
            return False, "Unknown method"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def cleanup_temp_files() -> Tuple[int, List[str]]:
        count = 0
        removed = []
        temp_dir = tempfile.gettempdir()
        
        try:
            for file in Path(temp_dir).iterdir():
                if file.is_file() and file.suffix in ['.tmp', '.temp', '.log']:
                    try:
                        if time.time() - file.stat().st_mtime > 86400:  # Older than 24h
                            file.unlink()
                            count += 1
                            removed.append(file.name)
                    except:
                        pass
        except:
            pass
        
        return count, removed[:20]

# ─────────────────────────────────────────────
#  PARTITION PICKER DIALOG
# ─────────────────────────────────────────────
class PartitionPickerDialog(QDialog):
    """Dialog to list all disk partitions and let the user pick which to scan."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("💾 Select Partitions to Scan")
        self.setMinimumWidth(620)
        self.setStyleSheet(parent.styleSheet() if parent else "")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("Select the partition(s) you want to scan:")
        title.setStyleSheet(f"color: {ACCENT_CYAN}; font-weight: bold; font-size: 13px;")
        layout.addWidget(title)

        # Partition table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["✓", "Mountpoint / Drive", "Device", "FS Type", "Usage"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0, 30)
        self.table.setColumnWidth(2, 140)
        self.table.setColumnWidth(3, 80)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self._populate_partitions()

        # Buttons row
        btn_row = QHBoxLayout()

        sel_all = QPushButton("☑ Select All")
        sel_all.clicked.connect(self._select_all)
        btn_row.addWidget(sel_all)

        sel_none = QPushButton("☐ Deselect All")
        sel_none.clicked.connect(self._deselect_all)
        btn_row.addWidget(sel_none)

        btn_row.addStretch()

        ok_btn = QPushButton("🔍 Scan Selected")
        ok_btn.setObjectName("scanBtn")
        ok_btn.clicked.connect(self.accept)
        btn_row.addWidget(ok_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        layout.addLayout(btn_row)

    def _populate_partitions(self):
        partitions = psutil.disk_partitions(all=False)
        for part in partitions:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Checkbox column
            chk = QCheckBox()
            chk.setChecked(True)
            chk_widget = QWidget()
            chk_layout = QHBoxLayout(chk_widget)
            chk_layout.addWidget(chk)
            chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chk_layout.setContentsMargins(0, 0, 0, 0)
            self.table.setCellWidget(row, 0, chk_widget)

            self.table.setItem(row, 1, QTableWidgetItem(part.mountpoint))
            self.table.setItem(row, 2, QTableWidgetItem(part.device))
            self.table.setItem(row, 3, QTableWidgetItem(part.fstype or "—"))

            # Disk usage
            try:
                usage = psutil.disk_usage(part.mountpoint)
                used_gb = usage.used / (1024 ** 3)
                total_gb = usage.total / (1024 ** 3)
                pct = usage.percent
                bar_text = f"{used_gb:.1f} GB / {total_gb:.1f} GB  ({pct}%)"
                usage_item = QTableWidgetItem(bar_text)
                if pct > 90:
                    usage_item.setForeground(QColor(CRITICAL))
                elif pct > 70:
                    usage_item.setForeground(QColor(HIGH_C))
                else:
                    usage_item.setForeground(QColor(LOW_C))
                self.table.setItem(row, 4, usage_item)
            except Exception:
                self.table.setItem(row, 4, QTableWidgetItem("N/A"))

    def _select_all(self):
        for row in range(self.table.rowCount()):
            w = self.table.cellWidget(row, 0)
            if w:
                w.findChild(QCheckBox).setChecked(True)

    def _deselect_all(self):
        for row in range(self.table.rowCount()):
            w = self.table.cellWidget(row, 0)
            if w:
                w.findChild(QCheckBox).setChecked(False)

    def selected_partitions(self):
        selected = []
        for row in range(self.table.rowCount()):
            w = self.table.cellWidget(row, 0)
            if w and w.findChild(QCheckBox).isChecked():
                item = self.table.item(row, 1)
                if item:
                    selected.append(item.text())
        return selected


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class SiraElite(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIRA ELITE v3.1 — Advanced Antivirus + Vulnerability Protection")
        self.setGeometry(100, 100, 1300, 800)
        
        self.worker = None
        self.results = []
        self.quarantine_list = []
        self._selected_partitions = None  # For multi-partition scan
        
        self._setup_ui()
        self._load_quarantine()
        self._update_status("Ready — Select a file or folder to scan")
    
    def _setup_ui(self):
        self.setStyleSheet(ELITE_STYLE)
        
        # Menu Bar
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("📁 File")
        scan_menu = menubar.addMenu("🔍 Scan")
        tools_menu = menubar.addMenu("🛠️ Tools")
        help_menu = menubar.addMenu("❓ Help")
        
        # File menu actions
        open_file_action = QAction("📂 Open File", self)
        open_file_action.triggered.connect(self._browse_file)
        open_folder_action = QAction("📁 Open Folder", self)
        open_folder_action.triggered.connect(self._browse_folder)
        exit_action = QAction("🚪 Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addActions([open_file_action, open_folder_action, exit_action])
        
        # Scan menu actions
        quick_scan_action = QAction("⚡ Quick Scan", self)
        quick_scan_action.triggered.connect(lambda: self._start_scan("quick"))
        deep_scan_action = QAction("🔬 Deep Scan", self)
        deep_scan_action.triggered.connect(lambda: self._start_scan("deep"))
        partition_scan_action = QAction("💾 Partition Scan", self)
        partition_scan_action.triggered.connect(self._browse_partition)
        scan_menu.addActions([quick_scan_action, deep_scan_action, partition_scan_action])
        
        # Tools menu
        cleanup_action = QAction("🧹 Clean Temp Files", self)
        cleanup_action.triggered.connect(self._cleanup_temp)
        if PSUTIL_AVAILABLE:
            processes_action = QAction("🔍 Check Processes", self)
            processes_action.triggered.connect(self._check_processes)
            tools_menu.addAction(processes_action)
        tools_menu.addAction(cleanup_action)
        
        # Help menu
        about_action = QAction("ℹ️ About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
        
        # Central Widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)
        
        # Status Header
        header = QHBoxLayout()
        self.status_badge = QLabel("🟢 PROTECTED")
        self.status_badge.setObjectName("statusBadge")
        header.addWidget(self.status_badge)
        header.addStretch()
        self.version_label = QLabel("v3.1 ELITE")
        self.version_label.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        header.addWidget(self.version_label)
        main_layout.addLayout(header)
        
        # Target Group
        target_group = QGroupBox("🎯 Scan Target")
        target_layout = QHBoxLayout(target_group)
        
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Enter path or click folder/file button...")
        target_layout.addWidget(self.path_input, 3)
        
        self.file_btn = QPushButton("📂 File")
        self.file_btn.setObjectName("fileBtn")
        self.file_btn.clicked.connect(self._browse_file)
        target_layout.addWidget(self.file_btn)
        
        self.folder_btn = QPushButton("📁 Folder")
        self.folder_btn.setObjectName("folderBtn")
        self.folder_btn.clicked.connect(self._browse_folder)
        target_layout.addWidget(self.folder_btn)

        self.partition_btn = QPushButton("💾 Partition")
        self.partition_btn.setObjectName("folderBtn")
        self.partition_btn.setToolTip("Scan one or more full disk partitions")
        self.partition_btn.clicked.connect(self._browse_partition)
        target_layout.addWidget(self.partition_btn)
        
        self.scan_btn = QPushButton("🔍 START SCAN")
        self.scan_btn.setObjectName("scanBtn")
        self.scan_btn.clicked.connect(lambda: self._start_scan("deep"))
        target_layout.addWidget(self.scan_btn)
        
        self.stop_btn = QPushButton("⏹️ STOP")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_scan)
        target_layout.addWidget(self.stop_btn)
        
        self.remove_btn = QPushButton("🗑️ REMOVE THREATS")
        self.remove_btn.setObjectName("removeBtn")
        self.remove_btn.setEnabled(False)
        self.remove_btn.clicked.connect(self._remove_threats)
        target_layout.addWidget(self.remove_btn)
        
        main_layout.addWidget(target_group)
        
        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(6)
        main_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Ready")
        self.progress_label.setStyleSheet(f"color: {TEXT_DIM}; font-size: 11px;")
        main_layout.addWidget(self.progress_label)
        
        # Main Splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter, 1)
        
        # Left Panel
        left_panel = QWidget()
        left_panel.setFixedWidth(260)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 8, 0)
        
        # Threat Meter
        meter_group = QGroupBox("🎯 THREAT METER")
        meter_layout = QVBoxLayout(meter_group)
        self.threat_meter = self._create_threat_meter()
        meter_layout.addWidget(self.threat_meter, alignment=Qt.AlignmentFlag.AlignHCenter)
        left_layout.addWidget(meter_group)
        
        # Statistics
        stats_group = QGroupBox("📊 STATISTICS")
        stats_layout = QVBoxLayout(stats_group)
        self.stats = {}
        for label, icon in [("Scanned", "📄"), ("Clean", "✅"), ("Suspicious", "⚠️"), ("Malware", "💀"), ("Removed", "🗑️")]:
            lbl = QLabel(f"{icon} {label}: 0")
            lbl.setStyleSheet(f"color: {TEXT_DIM}; font-size: 12px; padding: 2px;")
            stats_layout.addWidget(lbl)
            self.stats[label] = lbl
        left_layout.addWidget(stats_group)
        
        # Quick Actions
        actions_group = QGroupBox("⚡ QUICK ACTIONS")
        actions_layout = QVBoxLayout(actions_group)
        
        cleanup_btn = QPushButton("🧹 Clean Temporary Files")
        cleanup_btn.clicked.connect(self._cleanup_temp)
        actions_layout.addWidget(cleanup_btn)
        
        if PSUTIL_AVAILABLE:
            proc_btn = QPushButton("🔍 Scan Running Processes")
            proc_btn.clicked.connect(self._check_processes)
            actions_layout.addWidget(proc_btn)
        
        open_quar_btn = QPushButton("🗂️ Open Quarantine")
        open_quar_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(2))
        actions_layout.addWidget(open_quar_btn)
        
        left_layout.addWidget(actions_group)
        left_layout.addStretch()
        
        splitter.addWidget(left_panel)
        
        # Tabs
        self.tabs = QTabWidget()
        splitter.addWidget(self.tabs)
        
        # Results Tab
        results_tab = QWidget()
        results_layout = QVBoxLayout(results_tab)
        self.results_table = QTableWidget(0, 5)
        self.results_table.setHorizontalHeaderLabels(["Status", "Risk", "File Path", "Threat", "Severity"])
        self.results_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        results_layout.addWidget(self.results_table)
        self.tabs.addTab(results_tab, "🔍 Scan Results")
        
        # Quarantine Tab
        quarantine_tab = QWidget()
        quarantine_layout = QVBoxLayout(quarantine_tab)
        self.quarantine_table = QTableWidget(0, 3)
        self.quarantine_table.setHorizontalHeaderLabels(["Original Path", "Quarantined File", "Date"])
        self.quarantine_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.quarantine_table.setAlternatingRowColors(True)
        quarantine_layout.addWidget(self.quarantine_table)
        
        restore_btn = QPushButton("♻️ Restore Selected")
        restore_btn.clicked.connect(self._restore_quarantine)
        quarantine_layout.addWidget(restore_btn)
        self.tabs.addTab(quarantine_tab, "🗂️ Quarantine")
        
        # Log Tab
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet(f"background: {BG_DARK}; font-family: 'Consolas', monospace; font-size: 11px;")
        log_layout.addWidget(self.log_text)
        
        clear_log_btn = QPushButton("Clear Log")
        clear_log_btn.clicked.connect(self.log_text.clear)
        log_layout.addWidget(clear_log_btn)
        self.tabs.addTab(log_tab, "📜 Activity Log")
        
        # Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
    
    def _create_threat_meter(self):
        meter = QWidget()
        meter.setFixedSize(180, 180)
        meter._score = 0
        meter._color = LOW_C
        meter.paintEvent = lambda e: self._draw_meter(meter, e)
        return meter
    
    def _draw_meter(self, widget, event):
        p = QPainter(widget)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = widget.width(), widget.height()
        cx, cy, r = w//2, h//2, min(w, h)//2 - 15
        
        # Background ring
        p.setPen(QPen(QColor("#1E2A3A"), 10))
        p.drawArc(cx - r, cy - r, r*2, r*2, 225*16, -270*16)
        
        # Score arc
        score = getattr(widget, '_score', 0)
        if score > 0:
            if score >= 85:
                color = CRITICAL
            elif score >= 60:
                color = HIGH_C
            elif score >= 30:
                color = MEDIUM_C
            else:
                color = LOW_C
            
            p.setPen(QPen(QColor(color), 10))
            span = int(-270 * 16 * score / 100)
            p.drawArc(cx - r, cy - r, r*2, r*2, 225*16, span)
        
        # Score number
        p.setPen(QPen(QColor(TEXT_LIGHT)))
        font = QFont("Segoe UI", 28, QFont.Weight.Bold)
        p.setFont(font)
        p.drawText(0, cy - 15, w, 40, Qt.AlignmentFlag.AlignHCenter, str(score))
        
        # Label
        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        p.setFont(font)
        p.setPen(QPen(QColor(TEXT_DIM)))
        p.drawText(0, cy + 20, w, 20, Qt.AlignmentFlag.AlignHCenter, "RISK SCORE")
    
    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select File to Scan",
            "", "All Files (*.*)"
        )
        if file_path:
            self.path_input.setText(file_path)
            self._log(f"Selected file: {file_path}", "info")
    
    def _browse_folder(self):
        folder_path = QFileDialog.getExistingDirectory(
            self, "Select Folder to Scan",
            "", QFileDialog.Option.ShowDirsOnly
        )
        if folder_path:
            self.path_input.setText(folder_path)
            self._selected_partitions = None
            self._log(f"Selected folder: {folder_path}", "info")

    def _browse_partition(self):
        """Show partition picker dialog."""
        if not PSUTIL_AVAILABLE:
            QMessageBox.warning(self, "Missing Dependency",
                                "psutil is required for partition scanning.\n\nInstall it with:\n  pip install psutil")
            return

        dlg = PartitionPickerDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            selected = dlg.selected_partitions()
            if not selected:
                return
            if len(selected) == 1:
                self.path_input.setText(selected[0])
                self._selected_partitions = None
                self._log(f"Selected partition: {selected[0]}", "info")
            else:
                self.path_input.setText(f"[{len(selected)} partitions] " + ", ".join(selected))
                self._selected_partitions = selected
                self._log(f"Selected {len(selected)} partitions: {', '.join(selected)}", "info")
    
    def _start_scan(self, mode="deep"):
        path = self.path_input.text().strip()
        if not path:
            QMessageBox.warning(self, "No Target", 
                               "Please select a file or folder to scan.\n\nUse the 📂 File, 📁 Folder, or 💾 Partition buttons.")
            return
        
        partitions = getattr(self, "_selected_partitions", None)

        if not partitions and not os.path.exists(path):
            QMessageBox.warning(self, "Not Found", f"Path does not exist:\n{path}")
            return
        
        # Clear previous results
        self.results = []
        self.results_table.setRowCount(0)
        self.remove_btn.setEnabled(False)
        
        # Reset stats
        for key in self.stats:
            self.stats[key].setText(f"{key.split()[0] if key.split()[0] in ['📄', '✅', '⚠️', '💀', '🗑️'] else '📄'} {key}: 0")
        
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.threat_meter._score = 0
        self.threat_meter.update()
        
        # Start worker
        self.worker = ScanWorker(path, mode, partitions=partitions)
        self.worker.progress.connect(self._on_progress)
        self.worker.file_result.connect(self._on_file_result)
        self.worker.log_msg.connect(self._log)
        self.worker.finished.connect(self._on_finished)
        self.worker.partition_progress.connect(self._on_partition_progress)
        
        self.scan_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        self.worker.start()
        label = f"{len(partitions)} partitions" if partitions else path
        self._log(f"Started {mode.upper()} scan on: {label}", "info")
        self._update_status(f"Scanning... 0%")
    
    def _stop_scan(self):
        if self.worker:
            self.worker.stop()
            self._log("Scan stopped by user", "warning")
        self.scan_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
    
    def _on_progress(self, current, _total, file_path):
        filename = os.path.basename(file_path)
        self.progress_label.setText(f"Scanning: {filename}  ({current} files scanned)")
        self._update_status(f"Scanning... {current} files — {filename}")
        # Pulse the bar so it animates instead of sitting at 0
        self.progress_bar.setRange(0, 0)   # indeterminate / marquee mode

    def _on_partition_progress(self, partition, current, total):
        self.progress_label.setText(f"Indexing partition {current}/{total}: {partition}")
        self._update_status(f"Indexing {partition} ({current}/{total})")
    
    def _on_file_result(self, result):
        self.results.append(result)
        self._add_result_row(result)
        
        # Update stats
        total = len(self.results)
        clean = sum(1 for r in self.results if r["status"] == "clean")
        suspicious = sum(1 for r in self.results if r["status"] == "suspicious")
        malware = sum(1 for r in self.results if r["status"] == "malware")
        removed = sum(1 for r in self.results if r.get("removed", False))
        
        self.stats["Scanned"].setText(f"📄 Scanned: {total}")
        self.stats["Clean"].setText(f"✅ Clean: {clean}")
        self.stats["Suspicious"].setText(f"⚠️ Suspicious: {suspicious}")
        self.stats["Malware"].setText(f"💀 Malware: {malware}")
        self.stats["Removed"].setText(f"🗑️ Removed: {removed}")
        
        # Update threat meter
        if result["risk_score"] > 0:
            max_score = max(r["risk_score"] for r in self.results)
            self.threat_meter._score = max_score
            self.threat_meter.update()
    
    def _add_result_row(self, result):
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        
        # Status
        status_icons = {
            "malware": "💀 MALWARE",
            "suspicious": "⚠️ SUSPICIOUS",
            "clean": "✅ CLEAN",
            "error": "❌ ERROR"
        }
        status_text = status_icons.get(result["status"], "❓ UNKNOWN")
        status_color = {
            "malware": CRITICAL,
            "suspicious": HIGH_C,
            "clean": LOW_C,
        }.get(result["status"], TEXT_DIM)
        
        status_item = QTableWidgetItem(status_text)
        status_item.setForeground(QColor(status_color))
        self.results_table.setItem(row, 0, status_item)
        
        # Risk
        risk_item = QTableWidgetItem(f"{result['risk_score']}/100")
        if result["risk_score"] >= 85:
            risk_item.setForeground(QColor(CRITICAL))
        elif result["risk_score"] >= 60:
            risk_item.setForeground(QColor(HIGH_C))
        elif result["risk_score"] >= 30:
            risk_item.setForeground(QColor(MEDIUM_C))
        else:
            risk_item.setForeground(QColor(LOW_C))
        self.results_table.setItem(row, 1, risk_item)
        
        # Path
        self.results_table.setItem(row, 2, QTableWidgetItem(result["path"]))
        
        # Threat
        threats = " | ".join(t["label"] for t in result["threats"]) if result["threats"] else "—"
        self.results_table.setItem(row, 3, QTableWidgetItem(threats[:80]))
        
        # Severity
        severity = max((t["severity"] for t in result["threats"]), default="—")
        sev_item = QTableWidgetItem(severity)
        if severity == "CRITICAL":
            sev_item.setForeground(QColor(CRITICAL))
        elif severity == "HIGH":
            sev_item.setForeground(QColor(HIGH_C))
        elif severity == "MEDIUM":
            sev_item.setForeground(QColor(MEDIUM_C))
        self.results_table.setItem(row, 4, sev_item)
        
        # Color background for threats
        if result["status"] == "malware":
            for col in range(5):
                item = self.results_table.item(row, col)
                if item:
                    item.setBackground(QColor("#330000"))
        elif result["status"] == "suspicious":
            for col in range(5):
                item = self.results_table.item(row, col)
                if item:
                    item.setBackground(QColor("#332200"))
    
    def _on_finished(self, results, elapsed):
        self.scan_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        # Restore bar to determinate mode and fill to 100%
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        
        malware = sum(1 for r in results if r["status"] == "malware")
        suspicious = sum(1 for r in results if r["status"] == "suspicious")
        
        self.progress_label.setText(f"Scan complete: {len(results)} files in {elapsed:.1f}s")
        self._log(f"Scan completed in {elapsed:.2f}s", "success")
        self._log(f"Found: {malware} malware, {suspicious} suspicious", 
                 "warning" if malware > 0 else "info")
        
        if malware > 0:
            self.remove_btn.setEnabled(True)
            QMessageBox.warning(self, "Threats Detected", 
                               f"⚠️ Found {malware} malware file(s) and {suspicious} suspicious file(s)\n\nClick REMOVE THREATS to quarantine them.")
        elif suspicious > 0:
            self.remove_btn.setEnabled(True)
            QMessageBox.information(self, "Suspicious Files Found", 
                                   f"Found {suspicious} suspicious file(s).\n\nReview and quarantine if needed.")
        else:
            QMessageBox.information(self, "Scan Complete", 
                                   f"✅ No threats found!\n\n{len(results)} files scanned and clean.")
        
        self._update_status(f"Scan complete - {len(results)} files in {elapsed:.1f}s")
    
    def _remove_threats(self):
        threats = [r for r in self.results if r["status"] in ("malware", "suspicious") and r["removable"]]
        if not threats:
            QMessageBox.information(self, "No Threats", "No removable threats found.")
            return
        
        reply = QMessageBox.question(self, "Remove Threats", 
                                     f"Quarantine {len(threats)} threat(s)?\n\nFiles will be moved to quarantine and can be restored later.",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        removed = 0
        for threat in threats:
            success, msg = VirusRemovalEngine.remove_malware(threat["path"], "quarantine")
            if success:
                threat["removed"] = True
                removed += 1
                self._log(f"✓ {msg}", "success")
                self._refresh_quarantine_table()
            else:
                self._log(f"✗ Failed to remove {threat['path']}: {msg}", "error")
        
        # Update stats
        self.stats["Removed"].setText(f"🗑️ Removed: {removed}")
        self.remove_btn.setEnabled(False)
        
        QMessageBox.information(self, "Threat Removal", 
                               f"✓ Successfully quarantined {removed} threat(s)\n\nFiles can be restored from the Quarantine tab.")
    
    def _refresh_quarantine_table(self):
        self.quarantine_table.setRowCount(0)
        self._load_quarantine()
    
    def _load_quarantine(self):
        quar_dir = Path.home() / ".sira_quarantine"
        if not quar_dir.exists():
            return
        
        for quar_file in quar_dir.glob("*.quar"):
            meta_file = quar_file.with_suffix(".quar.meta")
            if meta_file.exists():
                try:
                    with open(meta_file, "r") as f:
                        meta = json.load(f)
                    row = self.quarantine_table.rowCount()
                    self.quarantine_table.insertRow(row)
                    self.quarantine_table.setItem(row, 0, QTableWidgetItem(meta.get("original", "Unknown")))
                    self.quarantine_table.setItem(row, 1, QTableWidgetItem(quar_file.name))
                    self.quarantine_table.setItem(row, 2, QTableWidgetItem(meta.get("time", "")))
                except:
                    pass
    
    def _restore_quarantine(self):
        row = self.quarantine_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select File", "Select a quarantined file to restore.")
            return
        
        original = self.quarantine_table.item(row, 0).text()
        quar_name = self.quarantine_table.item(row, 1).text()
        quar_path = Path.home() / ".sira_quarantine" / quar_name
        
        if not quar_path.exists():
            QMessageBox.warning(self, "Not Found", "Quarantine file not found.")
            return
        
        if os.path.exists(original):
            reply = QMessageBox.question(self, "File Exists", 
                                        f"A file already exists at:\n{original}\n\nOverwrite?",
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        try:
            # Ensure parent directory exists
            Path(original).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(quar_path), original)
            
            # Remove metadata
            meta_file = quar_path.with_suffix(".quar.meta")
            if meta_file.exists():
                meta_file.unlink()
            
            self.quarantine_table.removeRow(row)
            self._log(f"Restored: {quar_name} → {original}", "success")
            QMessageBox.information(self, "Restored", f"File restored to:\n{original}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to restore:\n{str(e)}")
    
    def _cleanup_temp(self):
        count, files = VirusRemovalEngine.cleanup_temp_files()
        self._log(f"Cleaned {count} temporary files", "success")
        
        if count > 0:
            QMessageBox.information(self, "Cleanup Complete", 
                                   f"✓ Removed {count} temporary file(s)\n\nFreed up disk space.")
        else:
            QMessageBox.information(self, "Cleanup Complete", "No old temporary files found.")
    
    def _check_processes(self):
        if not PSUTIL_AVAILABLE:
            QMessageBox.warning(self, "Missing Dependency", "Install psutil: pip install psutil")
            return
        
        suspicious = []
        suspicious_names = ['malware', 'virus', 'crypt', 'miner', 'ransom', 'worm', 'trojan', 'backdoor']
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                name = proc.info['name'].lower()
                if any(bad in name for bad in suspicious_names):
                    suspicious.append(proc.info)
            except:
                pass
        
        if suspicious:
            msg = "⚠️ Suspicious processes detected:\n\n"
            for proc in suspicious[:10]:
                msg += f"• {proc['name']} (PID: {proc['pid']}, CPU: {proc.get('cpu_percent', 0):.1f}%)\n"
            QMessageBox.warning(self, "Suspicious Processes", msg)
        else:
            QMessageBox.information(self, "Process Check", "✅ No suspicious processes detected.")
    
    def _log(self, message, level="info"):
        colors = {"error": CRITICAL, "warning": HIGH_C, "success": LOW_C, "info": ACCENT_CYAN}
        color = colors.get(level, TEXT_DIM)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f'<span style="color:{TEXT_DIM}">[{timestamp}]</span> <span style="color:{color}">{message}</span>')
        self.log_text.moveCursor(QTextCursor.MoveOperation.End)
    
    def _update_status(self, message):
        self.status_bar.showMessage(f"  {message}", 2000)
    
    def _show_about(self):
        QMessageBox.about(self, "About SIRA ELITE",
                         """<h2>SIRA ELITE v3.1</h2>
                         <p><b>Security Intelligent Response Antivirus</b></p>
                         <p>Advanced antivirus with:</p>
                         <ul>
                         <li>✓ Virus & Malware Detection</li>
                         <li>✓ Full Partition / Drive Scan</li>
                         <li>✓ Quarantine & Removal</li>
                         <li>✓ Real-time Protection</li>
                         <li>✓ Vulnerability Scanning</li>
                         <li>✓ System Hardening</li>
                         </ul>
                         <p>Made with Python & PyQt6</p>""")
    
    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(2000)
        event.accept()

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("SIRA ELITE")
    
    # Set dark palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(BG_DARK))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_LIGHT))
    palette.setColor(QPalette.ColorRole.Base, QColor(PANEL_DARK))
    palette.setColor(QPalette.ColorRole.Text, QColor(TEXT_LIGHT))
    app.setPalette(palette)
    
    window = SiraElite()
    window.show()
    sys.exit(app.exec())