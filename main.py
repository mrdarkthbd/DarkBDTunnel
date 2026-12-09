# -*- coding: utf-8 -*-
"""
main.py — DarkBD File Hosting Bot (ULTIMATE PROFESSIONAL FULL VERSION — FINAL + POWER PACK)
"""

# =============================================================================
# STEP 1: LOAD ENV VARIABLES
# =============================================================================
import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _PROJECT_ROOT)

try:
    import vars as _elite_vars  # noqa: F401
    print("✅ Loaded CipherElite vars.py")
except ImportError:
    print("⚠️ vars.py not found, will try .env directly")

_ENV_PATHS = [
    os.path.join(_PROJECT_ROOT, '.env'),
    os.path.join(os.getcwd(), '.env'),
    os.path.join(_PROJECT_ROOT, 'config', '.env'),
]
_ENV_LOADED = False
for _env_path in _ENV_PATHS:
    if os.path.isfile(_env_path):
        try:
            with open(_env_path, 'r', encoding='utf-8') as _f:
                for _line in _f:
                    _line = _line.strip()
                    if not _line or _line.startswith('#') or '=' not in _line:
                        continue
                    _k, _v = _line.split('=', 1)
                    _k = _k.strip()
                    _v = _v.strip().strip('"').strip("'")
                    if _k and _k not in os.environ:
                        os.environ[_k] = _v
            print(f"✅ Loaded .env from: {_env_path}")
            _ENV_LOADED = True
            break
        except Exception as _e:
            print(f"⚠️ Failed to load {_env_path}: {_e}")

if not _ENV_LOADED:
    print(f"⚠️ No .env file found in: {_ENV_PATHS}")

# =============================================================================
# STEP 2: VERIFY TOKEN
# =============================================================================
_TOKEN_CHECK = (
    os.environ.get('HOST_BOT_TOKEN', '').strip()
    or os.environ.get('BOT_TOKEN', '').strip()
    or ''
)

if not _TOKEN_CHECK:
    raise SystemExit(
        "\n❌ ============================================\n"
        "❌ BOT TOKEN IS MISSING!\n"
        "❌ ============================================\n"
        "\n📌 Set HOST_BOT_TOKEN in your environment or .env file.\n"
        "❌ ============================================\n"
    )

print(f"✅ Token found: {_TOKEN_CHECK[:10]}...{_TOKEN_CHECK[-4:]}")

# =============================================================================
# STEP 3: IMPORTS
# =============================================================================
import telebot
import subprocess
import uuid
import zipfile
import tarfile
import shutil
import tempfile
import glob
import time
import re
import signal  # noqa: F401
import sqlite3
import logging
import threading
import atexit
import requests
import psutil
from telebot import types
from datetime import datetime, timedelta
import collections
import html as _html
import secrets

# =============================================================================
# CONFIGURATION
# =============================================================================
TOKEN = _TOKEN_CHECK
OWNER_ID = int(os.environ.get('HOST_OWNER_ID', os.environ.get('OWNER_ID', '5076047031')))
ADMIN_ID = int(os.environ.get('HOST_ADMIN_ID', str(OWNER_ID)))
YOUR_USERNAME = os.environ.get('HOST_CONTACT', '@mrdarkvipx')
UPDATE_CHANNEL = os.environ.get('HOST_CHANNEL', 'https://t.me/numbervirtualfast')

PERSISTENT_DIR = os.environ.get(
    'HOSTING_PERSISTENT_DIR',
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_BOTS_DIR = os.path.join(PERSISTENT_DIR, 'upload_bots')
IROTECH_DIR = os.path.join(PERSISTENT_DIR, 'inf')
DATABASE_PATH = os.path.join(IROTECH_DIR, 'bot_data.db')
BACKUP_DIR = os.path.join(PERSISTENT_DIR, 'backups')
SAFETY_DIR = os.path.join(PERSISTENT_DIR, 'pre_restore_backup')
LOG_FILE = os.path.join(IROTECH_DIR, 'hosting_bot.log')

for _d in (PERSISTENT_DIR, UPLOAD_BOTS_DIR, IROTECH_DIR, BACKUP_DIR, SAFETY_DIR):
    os.makedirs(_d, exist_ok=True)

# ---- File limits ----
FREE_USER_LIMIT = int(os.environ.get('FREE_USER_LIMIT', '3'))
SUBSCRIBED_USER_LIMIT = int(os.environ.get('SUBSCRIBED_USER_LIMIT', '15'))
ADMIN_LIMIT = 999
OWNER_LIMIT = float('inf')

# ---- Backup config ----
AUTO_BACKUP_ENABLED = os.environ.get('AUTO_BACKUP_ENABLED', '1') == '1'
AUTO_BACKUP_INTERVAL_HOURS = int(os.environ.get('AUTO_BACKUP_INTERVAL_HOURS', '6'))
AUTO_BACKUP_KEEP = int(os.environ.get('AUTO_BACKUP_KEEP', '10'))

# ---- Auto-restart config ----
AUTO_RESTART_ENABLED = os.environ.get('AUTO_RESTART_ENABLED', '1') == '1'
AUTO_RESTART_MAX_RETRIES = int(os.environ.get('AUTO_RESTART_MAX_RETRIES', '5'))
AUTO_RESTART_COOLDOWN = int(os.environ.get('AUTO_RESTART_COOLDOWN', '60'))

# ---- Dependency install config ----
AUTO_INSTALL_DEPS = os.environ.get('AUTO_INSTALL_DEPS', '1') == '1'
PIP_INSTALL_TIMEOUT = int(os.environ.get('PIP_INSTALL_TIMEOUT', '120'))
NPM_INSTALL_TIMEOUT = int(os.environ.get('NPM_INSTALL_TIMEOUT', '120'))

# ---- Port allocation ----
PORT_RANGE_START = int(os.environ.get('PORT_RANGE_START', '10000'))
PORT_RANGE_END = int(os.environ.get('PORT_RANGE_END', '20000'))

# ---- Power Pack config ----
FORWARD_UPLOADS_TO_OWNER = os.environ.get('FORWARD_UPLOADS_TO_OWNER', '1') == '1'
SECURITY_SCAN_ENABLED = os.environ.get('SECURITY_SCAN_ENABLED', '1') == '1'
MAX_SCRIPT_MEMORY_MB = int(os.environ.get('MAX_SCRIPT_MEMORY_MB', '512'))   # 0 = off (admins exempt)
WATCHDOG_INTERVAL = int(os.environ.get('WATCHDOG_INTERVAL', '15'))
RATE_LIMIT_MSGS = int(os.environ.get('RATE_LIMIT_MSGS', '15'))              # 0 = off
RATE_LIMIT_WINDOW = int(os.environ.get('RATE_LIMIT_WINDOW', '10'))
MAX_ARCHIVE_UNCOMPRESSED_MB = int(os.environ.get('MAX_ARCHIVE_UNCOMPRESSED_MB', '200'))
STABLE_RUNTIME_RESET = int(os.environ.get('STABLE_RUNTIME_RESET', '600'))   # seconds
ADMIN_DAILY_REPORT = os.environ.get('ADMIN_DAILY_REPORT', '1') == '1'

# ---- Log rotation ----
LOG_MAX_SIZE_MB = int(os.environ.get('LOG_MAX_SIZE_MB', '5'))
LOG_MAX_FILES = int(os.environ.get('LOG_MAX_FILES', '3'))

# ---- File type rules ----
SCRIPT_EXTS = {'.py', '.js'}
ARCHIVE_EXTS = {'.zip', '.tar.gz', '.tgz', '.tar'}
CONFIG_EXTS = {
    '.env', '.json', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
    '.txt', '.xml', '.properties', '.sh', '.bash', '.bat', '.cmd',
    '.csv', '.md', '.sql', '.pem', '.key', '.crt', '.cer', '.log',
    '.lock', '.gitignore', '.npmrc', '.babelrc', '.eslintrc',
}

# ---- Environment whitelist for user scripts ----
SAFE_ENV_KEYS = {
    'PATH', 'HOME', 'USER', 'USERNAME', 'LOGNAME',
    'LANG', 'LC_ALL', 'LC_CTYPE', 'LANGUAGE',
    'TZ', 'TMPDIR', 'TMP', 'TEMP', 'SHELL',
    'PYTHONPATH', 'PYTHONHOME', 'PYTHONIOENCODING', 'PYTHONUNBUFFERED', 'PYTHONDONTWRITEBYTECODE',
    'NODE_PATH', 'NODE_ENV',
    'TERM', 'COLORTERM',
    'SYSTEMROOT', 'SYSTEMDRIVE', 'WINDIR', 'COMSPEC', 'PATHEXT',
    'APPDATA', 'LOCALAPPDATA', 'PROGRAMFILES', 'PROGRAMFILES(X86)',
    'PROGRAMDATA', 'ALLUSERSPROFILE', 'PUBLIC',
    'COMPUTERNAME', 'HOSTNAME', 'OS', 'PROCESSOR_ARCHITECTURE',
    'PORT',
    'SQLITE_DB_PATH', 'SQLITE_DB_NAME', 'DB_PATH', 'DB_NAME',
}

# =============================================================================
# LOGGING  (🔧 FIX #3: configure logging ONCE, before any handler is used)
# =============================================================================
class RotatingFileHandler(logging.Handler):
    def __init__(self, filepath, max_size_bytes, max_files):
        super().__init__()
        self.filepath = filepath
        self.max_size = max_size_bytes
        self.max_files = max_files
        self._lock = threading.Lock()

    def _check_rotation(self):
        try:
            if os.path.exists(self.filepath) and os.path.getsize(self.filepath) > self.max_size:
                for i in range(self.max_files - 1, 0, -1):
                    old = f"{self.filepath}.{i}"
                    new = f"{self.filepath}.{i + 1}"
                    if os.path.exists(old):
                        if os.path.exists(new):
                            os.remove(new)
                        os.rename(old, new)
                if os.path.exists(self.filepath):
                    os.rename(self.filepath, f"{self.filepath}.1")
        except Exception:
            pass

    def emit(self, record):
        try:
            with self._lock:
                self._check_rotation()
                msg = self.format(record) + '\n'
                with open(self.filepath, 'a', encoding='utf-8', errors='ignore') as f:
                    f.write(msg)
        except Exception:
            pass


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(LOG_FILE, LOG_MAX_SIZE_MB * 1024 * 1024, LOG_MAX_FILES),
        logging.StreamHandler(sys.stdout),
    ],
    force=True,
)
logging.getLogger("TeleBot").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)
logger = logging.getLogger("HostingBot")

# =============================================================================
# BOT INIT
# =============================================================================
bot = telebot.TeleBot(TOKEN)
bot_scripts = {}
user_subscriptions = {}
user_files = {}
active_users = set()
admin_ids = {ADMIN_ID, OWNER_ID}
bot_locked = False
BOT_START_TIME = datetime.now()
RESTORE_STATE = {}
UPDATE_STATE = {}
DB_LOCK = threading.Lock()
SCRIPTS_LOCK = threading.Lock()
ENV_EDIT_STATE = {}
FILE_UPLOAD_STATE = {}
USED_PORTS = {}
DEPS_INSTALLING = set()  # prevent concurrent dependency installs
STARTING_SCRIPTS = set()  # serialize start requests per script
MANUALLY_STOPPED = set()  # prevent monitor threads from auto-restarting a user-stopped script

banned_users = set()
maintenance_mode = False
MAINTENANCE_MSG = "🔧 Bot is under maintenance. Please try later."
custom_file_limits = {}
muted_users = set()
RENAME_STATE = {}
CUSTOM_WELCOME_MSG = {}
ADMIN_VIEW_STATE = {}

# =============================================================================
# BUTTON LAYOUTS
# =============================================================================
COMMAND_BUTTONS_LAYOUT_USER = [
    ["📢 Updates Channel"],
    ["📤 Upload File", "📂 Check Files"],
    ["⚡ Bot Speed"],
    ["📞 Contact Owner"]
]

ADMIN_COMMAND_BUTTONS_LAYOUT = [
    ["📢 Updates Channel"],
    ["📤 Upload File", "📂 Check Files"],
    ["⚡ Bot Speed", "📊 Statistics"],
    ["💳 Subscriptions", "📢 Broadcast"],
    ["🔒 Lock Bot", "🟢 Running All Code"],
    ["👑 Admin Panel", "📞 Contact Owner"]
]

# =============================================================================
# DATABASE
# =============================================================================
def _new_file_id():
    return uuid.uuid4().hex[:12]


def init_db():
    logger.info(f"Initializing database at: {DATABASE_PATH}")
    try:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS subscriptions
                     (user_id INTEGER PRIMARY KEY, expiry TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS active_users
                     (user_id INTEGER PRIMARY KEY)''')
        c.execute('''CREATE TABLE IF NOT EXISTS admins
                     (user_id INTEGER PRIMARY KEY)''')

        c.execute("PRAGMA table_info(user_files)")
        cols = [row[1] for row in c.fetchall()]
        if not cols:
            c.execute('''CREATE TABLE user_files (
                user_id INTEGER,
                file_id TEXT,
                file_name TEXT,
                file_type TEXT,
                port INTEGER DEFAULT 0,
                auto_restart INTEGER DEFAULT 0,
                restart_count INTEGER DEFAULT 0,
                auto_start INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, file_id)
            )''')
        elif 'file_id' not in cols:
            c.execute('ALTER TABLE user_files RENAME TO user_files_legacy')
            c.execute('''CREATE TABLE user_files (
                user_id INTEGER,
                file_id TEXT,
                file_name TEXT,
                file_type TEXT,
                port INTEGER DEFAULT 0,
                auto_restart INTEGER DEFAULT 0,
                restart_count INTEGER DEFAULT 0,
                auto_start INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, file_id)
            )''')
            legacy = c.execute("SELECT user_id, file_name, file_type FROM user_files_legacy").fetchall()
            for uid, fname, ftype in legacy:
                c.execute(
                    'INSERT INTO user_files (user_id, file_id, file_name, file_type) VALUES (?, ?, ?, ?)',
                    (uid, _new_file_id(), fname, ftype)
                )
            c.execute('DROP TABLE user_files_legacy')
        else:
            for col in ['port', 'auto_restart', 'restart_count', 'auto_start']:
                if col not in cols:
                    c.execute(f'ALTER TABLE user_files ADD COLUMN {col} INTEGER DEFAULT 0')

        c.execute('''CREATE TABLE IF NOT EXISTS script_env (
            user_id INTEGER,
            file_id TEXT,
            key TEXT,
            value TEXT,
            PRIMARY KEY (user_id, file_id, key)
        )''')
        c.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (OWNER_ID,))
        if ADMIN_ID != OWNER_ID:
            c.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (ADMIN_ID,))

        c.execute('''CREATE TABLE IF NOT EXISTS banned_users
                     (user_id INTEGER PRIMARY KEY, reason TEXT, banned_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS custom_limits
                     (user_id INTEGER PRIMARY KEY, file_limit INTEGER)''')
        c.execute('''CREATE TABLE IF NOT EXISTS muted_users
                     (user_id INTEGER PRIMARY KEY)''')
        c.execute('''CREATE TABLE IF NOT EXISTS bot_settings
                     (key TEXT PRIMARY KEY, value TEXT)''')

        conn.commit()
        conn.close()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"❌ DB init error: {e}", exc_info=True)


def load_data():
    logger.info("Loading data from database...")
    try:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()

        c.execute('SELECT user_id, expiry FROM subscriptions')
        for user_id, expiry in c.fetchall():
            try:
                user_subscriptions[user_id] = {'expiry': datetime.fromisoformat(expiry)}
            except ValueError:
                pass

        c.execute('SELECT user_id, file_id, file_name, file_type, port, auto_restart, restart_count, auto_start FROM user_files')
        for user_id, file_id, file_name, file_type, port, auto_restart, restart_count, auto_start in c.fetchall():
            user_files.setdefault(user_id, []).append({
                'file_id': file_id, 'file_name': file_name, 'file_type': file_type,
                'port': port or 0, 'auto_restart': bool(auto_restart),
                'restart_count': restart_count or 0, 'auto_start': bool(auto_start),
            })

        c.execute('SELECT user_id FROM active_users')
        active_users.update(uid for (uid,) in c.fetchall())
        c.execute('SELECT user_id FROM admins')
        admin_ids.update(uid for (uid,) in c.fetchall())

        try:
            c.execute('SELECT user_id FROM banned_users')
            banned_users.update(uid for (uid,) in c.fetchall())
        except Exception:
            pass
        try:
            c.execute('SELECT user_id, file_limit FROM custom_limits')
            for uid, lim in c.fetchall():
                custom_file_limits[uid] = lim
        except Exception:
            pass
        try:
            c.execute('SELECT user_id FROM muted_users')
            muted_users.update(uid for (uid,) in c.fetchall())
        except Exception:
            pass
        try:
            c.execute("SELECT value FROM bot_settings WHERE key='welcome_msg'")
            row = c.fetchone()
            if row:
                CUSTOM_WELCOME_MSG['msg'] = row[0]
        except Exception:
            pass
        try:
            c.execute("SELECT value FROM bot_settings WHERE key='maintenance_mode'")
            row = c.fetchone()
            if row and row[0] == '1':
                global maintenance_mode
                maintenance_mode = True
        except Exception:
            pass

        conn.close()
        logger.info(f"Data loaded: {len(active_users)} users, {len(admin_ids)} admins, {len(banned_users)} banned.")
    except Exception as e:
        logger.error(f"❌ Load data error: {e}", exc_info=True)

# =============================================================================
# HELPERS
# =============================================================================
def sanitize_filename(name: str) -> str:
    if not name:
        return ""
    name = str(name).replace('\\', '/').split('/')[-1]
    name = os.path.basename(name).replace('\x00', '')
    name = re.sub(r'[\x01-\x1f\x7f]', '', name)
    if name in ('', '.', '..'):
        return ""
    return name


def classify_file(filename: str):
    safe = sanitize_filename(filename)
    if not safe:
        return ('unknown', '')
    lower = safe.lower()
    if lower.startswith('.'):
        return ('config', lower)
    for ext in ('.tar.gz', '.tgz'):
        if lower.endswith(ext):
            return ('archive', ext)
    ext = os.path.splitext(lower)[1]
    if ext in SCRIPT_EXTS:
        return ('script', ext)
    if ext in ARCHIVE_EXTS:
        return ('archive', ext)
    if ext in CONFIG_EXTS:
        return ('config', ext)
    return ('unknown', ext)


def load_user_env(folder: str) -> dict:
    env = {}
    env_path = os.path.join(folder, '.env')
    if not os.path.isfile(env_path):
        return env
    try:
        with open(env_path, 'r', encoding='utf-8', errors='ignore') as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, val = line.split('=', 1)
                key, val = key.strip(), val.strip().strip('"').strip("'")
                if key and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key):
                    env[key] = val
    except Exception:
        pass
    return env


def load_script_env_from_db(user_id, file_id) -> dict:
    env = {}
    try:
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            c.execute('SELECT key, value FROM script_env WHERE user_id = ? AND file_id = ?',
                      (user_id, file_id))
            for key, value in c.fetchall():
                env[key] = value
            conn.close()
    except Exception as e:
        logger.error(f"load_script_env: {e}")
    return env


def save_script_env_to_db(user_id, file_id, key, value):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR REPLACE INTO script_env (user_id, file_id, key, value) VALUES (?, ?, ?, ?)',
                      (user_id, file_id, key, value))
            conn.commit()
        except Exception as e:
            logger.error(f"save_script_env: {e}")
        finally:
            conn.close()


def delete_script_env_key(user_id, file_id, key):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM script_env WHERE user_id = ? AND file_id = ? AND key = ?',
                      (user_id, file_id, key))
            conn.commit()
        except Exception as e:
            logger.error(f"delete_script_env: {e}")
        finally:
            conn.close()


def build_subprocess_env(upload_folder: str, user_id=None, file_id=None) -> dict:
    env = {}
    for k in SAFE_ENV_KEYS:
        if k in os.environ:
            env[k] = os.environ[k]
    env.setdefault('PYTHONUNBUFFERED', '1')
    env.setdefault('PYTHONIOENCODING', 'utf-8')
    env.setdefault('HOME', upload_folder)
    env.setdefault('PWD', upload_folder)
    env.update(load_user_env(upload_folder))
    if user_id and file_id:
        env.update(load_script_env_from_db(user_id, file_id))
    return env


def get_user_folder(user_id) -> str:
    folder = os.path.join(UPLOAD_BOTS_DIR, str(user_id))
    os.makedirs(folder, exist_ok=True)
    return folder


def get_upload_folder(user_id, file_id) -> str:
    folder = os.path.join(get_user_folder(user_id), str(file_id))
    os.makedirs(folder, exist_ok=True)
    return folder


def find_file_record(user_id, file_id):
    for f in user_files.get(user_id, []):
        if f['file_id'] == file_id:
            return f
    return None


def get_user_file_limit(user_id):
    if user_id == OWNER_ID:
        return OWNER_LIMIT
    if user_id in admin_ids:
        return ADMIN_LIMIT
    if user_id in custom_file_limits:
        return custom_file_limits[user_id]
    if user_id in user_subscriptions and user_subscriptions[user_id].get('expiry', datetime.min) > datetime.now():
        return SUBSCRIBED_USER_LIMIT
    return FREE_USER_LIMIT


def get_user_file_count(user_id):
    return sum(1 for f in user_files.get(user_id, []) if f['file_type'] in ('py', 'js'))


def get_uptime_str():
    delta = datetime.now() - BOT_START_TIME
    d = delta.days
    h, rem = divmod(delta.seconds, 3600)
    m, s = divmod(rem, 60)
    parts = []
    if d:
        parts.append(f"{d}d")
    if h:
        parts.append(f"{h}h")
    if m:
        parts.append(f"{m}m")
    parts.append(f"{s}s")
    return " ".join(parts)


def get_user_status_str(user_id):
    if user_id == OWNER_ID:
        return "👑 Owner"
    if user_id in admin_ids:
        return "🛡️ Admin"
    if user_id in user_subscriptions:
        ed = user_subscriptions[user_id].get('expiry')
        if ed and ed > datetime.now():
            return "⭐ Premium"
    return "🆓 Free User"


def allocate_port() -> int:
    for port in range(PORT_RANGE_START, PORT_RANGE_END):
        if port in USED_PORTS.values():
            continue
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            result = s.connect_ex(('127.0.0.1', port))
            s.close()
            if result != 0:
                return port
        except Exception:
            continue
    return 0


def _cleanup_script_entry(script_key, expected_process=None):
    info = bot_scripts.get(script_key)
    if not info:
        return
    # A previous monitor thread must never remove a newer process entry.
    if expected_process is not None and info.get('process') is not expected_process:
        return
    lf = info.get('log_file')
    if lf is not None and hasattr(lf, 'close'):
        try:
            if not lf.closed:
                lf.close()
        except Exception:
            pass
    port = info.get('port')
    if port:
        USED_PORTS.pop(script_key, None)
    bot_scripts.pop(script_key, None)


def is_bot_running(script_owner_id, file_id):
    script_key = f"{script_owner_id}_{file_id}"
    info = bot_scripts.get(script_key)
    if info and info.get('process'):
        process = info['process']
        try:
            rc = process.poll()
            if rc is not None:
                _cleanup_script_entry(script_key, expected_process=process)
                return False
            return True
        except Exception:
            # Fallback only if Popen polling itself fails.
            try:
                proc = psutil.Process(process.pid)
                return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
            except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
                return False
    return False


def _read_proc_parent_map():
    """Read Linux /proc PPIDs without psutil (works when /proc/stat is restricted)."""
    parent_map = {}
    proc_root = '/proc'
    try:
        names = os.listdir(proc_root)
    except OSError:
        return parent_map
    for name in names:
        if not name.isdigit():
            continue
        try:
            with open(os.path.join(proc_root, name, 'stat'), 'r', encoding='utf-8') as f:
                raw = f.read()
            # comm may contain spaces and ')' so split only after its final ')'.
            tail = raw[raw.rfind(')') + 2:].split()
            if len(tail) > 1:
                parent_map[int(name)] = int(tail[1])  # state is tail[0], ppid tail[1]
        except (OSError, ValueError, IndexError, PermissionError):
            continue
    return parent_map


def kill_process_tree(process_info):
    """Stop a hosted process tree without relying on psutil's /proc/stat access."""
    process = process_info.get('process')
    stopped = False
    try:
        pid = getattr(process, 'pid', None) if process else None
        if not pid:
            return True

        # Build descendants from /proc PPID data. This avoids psutil.Process.children(),
        # which calls create_time()/boot_time() and can fail on restricted Android /proc.
        ppid_map = _read_proc_parent_map()
        descendants = set()
        frontier = {pid}
        while frontier:
            children = {child for child, parent in ppid_map.items()
                        if parent in frontier and child not in descendants}
            if not children:
                break
            descendants.update(children)
            frontier = children

        # Best-effort psutil supplement; AccessDenied is expected on some Termux builds.
        try:
            for child in psutil.Process(pid).children(recursive=True):
                descendants.add(child.pid)
        except (psutil.AccessDenied, psutil.NoSuchProcess, OSError):
            pass
        except Exception as e:
            logger.warning('psutil child scan skipped for PID %s: %s', pid, e)

        # Stop deepest descendants first, then the hosted parent process.
        targets = list(descendants) + [pid]
        for target_pid in targets:
            try:
                os.kill(target_pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError, OSError):
                pass

        deadline = time.time() + 2.5
        while time.time() < deadline:
            alive = []
            for target_pid in targets:
                try:
                    os.kill(target_pid, 0)
                    alive.append(target_pid)
                except (ProcessLookupError, PermissionError, OSError):
                    continue
            if not alive:
                break
            time.sleep(0.1)

        # Force-kill anything that ignored SIGTERM.
        for target_pid in targets:
            try:
                os.kill(target_pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError, OSError):
                pass

        if process is not None:
            try:
                process.wait(timeout=2)
            except Exception:
                pass
            try:
                stopped = process.poll() is not None
            except Exception:
                stopped = True
        else:
            stopped = True
        if not stopped:
            logger.error('Hosted process PID %s still appears alive after SIGKILL.', pid)
        else:
            logger.info('Stopped hosted process tree (PID %s, descendants %s).', pid, len(descendants))
        return stopped
    except Exception as e:
        logger.error('Error killing process tree: %s', e, exc_info=True)
        return False
    finally:
        lf = process_info.get('log_file')
        if lf is not None and hasattr(lf, 'close'):
            try:
                if not lf.closed:
                    lf.close()
            except Exception:
                pass


def get_process_resource_usage(script_key):
    info = bot_scripts.get(script_key)
    if not info or not info.get('process'):
        return None
    try:
        proc = psutil.Process(info['process'].pid)
        if not proc.is_running() or proc.status() == psutil.STATUS_ZOMBIE:
            return None
        cpu = proc.cpu_percent(interval=0.5)
        mem_info = proc.memory_info()
        mem_mb = mem_info.rss / (1024 * 1024)
        threads = proc.num_threads()
        uptime = datetime.now() - info['start_time']
        return {
            'cpu': round(cpu, 1),
            'mem_mb': round(mem_mb, 2),
            'threads': threads,
            'uptime': str(uptime).split('.')[0],
            'pid': proc.pid,
            'status': proc.status(),
        }
    except Exception:
        return None


def get_last_log_lines(log_path, n=15):
    try:
        if not os.path.exists(log_path):
            return "(no log file)"
        size = os.path.getsize(log_path)
        if size == 0:
            return "(empty log)"
        with open(log_path, 'rb') as f:
            if size > 5000:
                f.seek(-5000, os.SEEK_END)
                data = f.read()
            else:
                f.seek(0)
                data = f.read()
        text = data.decode('utf-8', errors='ignore')
        lines = text.splitlines()[-n:]
        return '\n'.join(lines)
    except Exception:
        return "(error reading log)"

# =============================================================================
# DB OPERATIONS
# =============================================================================
def save_user_file(user_id, file_id, file_name, file_type='py', port=0, auto_restart=False, auto_start=False):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute(
                'INSERT OR REPLACE INTO user_files '
                '(user_id, file_id, file_name, file_type, port, auto_restart, restart_count, auto_start) '
                'VALUES (?, ?, ?, ?, ?, ?, 0, ?)',
                (user_id, file_id, file_name, file_type, port, 1 if auto_restart else 0, 1 if auto_start else 0)
            )
            conn.commit()
            lst = user_files.setdefault(user_id, [])
            lst[:] = [f for f in lst if f['file_id'] != file_id]
            lst.append({
                'file_id': file_id, 'file_name': file_name, 'file_type': file_type,
                'port': port, 'auto_restart': auto_restart, 'restart_count': 0, 'auto_start': auto_start,
            })
        except Exception as e:
            logger.error(f"save_user_file: {e}")
        finally:
            conn.close()


def update_file_port(user_id, file_id, port):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('UPDATE user_files SET port = ? WHERE user_id = ? AND file_id = ?',
                      (port, user_id, file_id))
            conn.commit()
            for f in user_files.get(user_id, []):
                if f['file_id'] == file_id:
                    f['port'] = port
        except Exception as e:
            logger.error(f"update_file_port: {e}")
        finally:
            conn.close()


def update_auto_restart(user_id, file_id, enabled):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('UPDATE user_files SET auto_restart = ? WHERE user_id = ? AND file_id = ?',
                      (1 if enabled else 0, user_id, file_id))
            conn.commit()
            for f in user_files.get(user_id, []):
                if f['file_id'] == file_id:
                    f['auto_restart'] = enabled
        except Exception as e:
            logger.error(f"update_auto_restart: {e}")
        finally:
            conn.close()


def update_auto_start(user_id, file_id, enabled):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('UPDATE user_files SET auto_start = ? WHERE user_id = ? AND file_id = ?',
                      (1 if enabled else 0, user_id, file_id))
            conn.commit()
            for f in user_files.get(user_id, []):
                if f['file_id'] == file_id:
                    f['auto_start'] = enabled
        except Exception as e:
            logger.error(f"update_auto_start: {e}")
        finally:
            conn.close()


def update_restart_count(user_id, file_id, count):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('UPDATE user_files SET restart_count = ? WHERE user_id = ? AND file_id = ?',
                      (count, user_id, file_id))
            conn.commit()
            for f in user_files.get(user_id, []):
                if f['file_id'] == file_id:
                    f['restart_count'] = count
        except Exception as e:
            logger.error(f"update_restart_count: {e}")
        finally:
            conn.close()


def remove_user_file_db(user_id, file_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM user_files WHERE user_id = ? AND file_id = ?', (user_id, file_id))
            c.execute('DELETE FROM script_env WHERE user_id = ? AND file_id = ?', (user_id, file_id))
            conn.commit()
            if user_id in user_files:
                user_files[user_id] = [f for f in user_files[user_id] if f['file_id'] != file_id]
                if not user_files[user_id]:
                    del user_files[user_id]
        except Exception as e:
            logger.error(f"remove_user_file: {e}")
        finally:
            conn.close()


def add_active_user(user_id):
    active_users.add(user_id)
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR IGNORE INTO active_users (user_id) VALUES (?)', (user_id,))
            conn.commit()
        except Exception:
            pass
        finally:
            conn.close()


def save_subscription(user_id, expiry):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR REPLACE INTO subscriptions (user_id, expiry) VALUES (?, ?)',
                      (user_id, expiry.isoformat()))
            conn.commit()
            user_subscriptions[user_id] = {'expiry': expiry}
        except Exception as e:
            logger.error(f"save_subscription: {e}")
        finally:
            conn.close()


def remove_subscription_db(user_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM subscriptions WHERE user_id = ?', (user_id,))
            conn.commit()
            user_subscriptions.pop(user_id, None)
        except Exception:
            pass
        finally:
            conn.close()


def add_admin_db(admin_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (admin_id,))
            conn.commit()
            admin_ids.add(admin_id)
        except Exception:
            pass
        finally:
            conn.close()


def remove_admin_db(admin_id):
    if admin_id == OWNER_ID:
        return False
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM admins WHERE user_id = ?', (admin_id,))
            conn.commit()
            admin_ids.discard(admin_id)
            return True
        except Exception:
            return False
        finally:
            conn.close()


def ban_user_db(user_id, reason=""):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR REPLACE INTO banned_users (user_id, reason, banned_at) VALUES (?, ?, ?)',
                      (user_id, reason, datetime.now().isoformat()))
            conn.commit()
            banned_users.add(user_id)
        except Exception as e:
            logger.error(f"ban_user_db: {e}")
        finally:
            conn.close()


def unban_user_db(user_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM banned_users WHERE user_id = ?', (user_id,))
            conn.commit()
            banned_users.discard(user_id)
        except Exception as e:
            logger.error(f"unban_user_db: {e}")
        finally:
            conn.close()


def set_custom_limit_db(user_id, limit):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR REPLACE INTO custom_limits (user_id, file_limit) VALUES (?, ?)',
                      (user_id, limit))
            conn.commit()
            custom_file_limits[user_id] = limit
        except Exception as e:
            logger.error(f"set_custom_limit_db: {e}")
        finally:
            conn.close()


def remove_custom_limit_db(user_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM custom_limits WHERE user_id = ?', (user_id,))
            conn.commit()
            custom_file_limits.pop(user_id, None)
        except Exception as e:
            logger.error(f"remove_custom_limit_db: {e}")
        finally:
            conn.close()


def mute_user_db(user_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR IGNORE INTO muted_users (user_id) VALUES (?)', (user_id,))
            conn.commit()
            muted_users.add(user_id)
        except Exception as e:
            logger.error(f"mute_user_db: {e}")
        finally:
            conn.close()


def unmute_user_db(user_id):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('DELETE FROM muted_users WHERE user_id = ?', (user_id,))
            conn.commit()
            muted_users.discard(user_id)
        except Exception as e:
            logger.error(f"unmute_user_db: {e}")
        finally:
            conn.close()


def save_bot_setting(key, value):
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('INSERT OR REPLACE INTO bot_settings (key, value) VALUES (?, ?)', (key, value))
            conn.commit()
        except Exception as e:
            logger.error(f"save_bot_setting: {e}")
        finally:
            conn.close()


def rename_file_db(user_id, file_id, new_name):
    fi = find_file_record(user_id, file_id)
    if not fi:
        return False, "File not found."
    old_name = fi['file_name']
    folder = get_upload_folder(user_id, file_id)
    old_path = os.path.join(folder, old_name)
    new_name_safe = sanitize_filename(new_name)
    if not new_name_safe:
        return False, "Invalid name."
    new_path = os.path.join(folder, new_name_safe)
    if os.path.exists(new_path) and old_path != new_path:
        return False, "A file with that name already exists."
    try:
        if os.path.exists(old_path):
            os.rename(old_path, new_path)
        old_log = os.path.join(folder, f"{os.path.splitext(old_name)[0]}.log")
        new_log = os.path.join(folder, f"{os.path.splitext(new_name_safe)[0]}.log")
        if os.path.exists(old_log) and old_log != new_log:
            os.rename(old_log, new_log)
    except Exception as e:
        return False, f"Disk rename failed: {e}"
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        try:
            c.execute('UPDATE user_files SET file_name = ? WHERE user_id = ? AND file_id = ?',
                      (new_name_safe, user_id, file_id))
            conn.commit()
            for f in user_files.get(user_id, []):
                if f['file_id'] == file_id:
                    f['file_name'] = new_name_safe
        except Exception as e:
            conn.close()
            return False, f"DB rename failed: {e}"
        finally:
            conn.close()
    return True, new_name_safe


def kill_all_user_bots(target_user_id):
    count = 0
    for sk in list(bot_scripts.keys()):
        try:
            owner = int(sk.split('_', 1)[0])
        except Exception:
            continue
        if owner != target_user_id:
            continue
        info = bot_scripts.get(sk)
        if info:
            with SCRIPTS_LOCK:
                MANUALLY_STOPPED.add(sk)
            kill_process_tree(info)
            bot_scripts.pop(sk, None)
            USED_PORTS.pop(sk, None)
            count += 1
    return count

# =============================================================================
# DEPENDENCY INSTALLATION  (🔧 FIX #2: async-safe with locks)
# =============================================================================
def install_pip_requirements(folder, chat_id, file_name):
    req_path = os.path.join(folder, 'requirements.txt')
    if not os.path.isfile(req_path):
        return False
    try:
        try:
            with open(req_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().strip()
                if not content:
                    return False
        except Exception:
            return False

        try:
            bot.send_message(chat_id,
                             f"📦 Installing Python dependencies for `{file_name}`...\n"
                             f"⏳ This may take a while...",
                             parse_mode='Markdown')
        except Exception:
            pass

        cmd = [sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check', '-r', req_path]
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=PIP_INSTALL_TIMEOUT,
            cwd=folder,
            stdin=subprocess.DEVNULL,
        )
        if result.returncode == 0:
            try:
                bot.send_message(chat_id,
                                 f"✅ Dependencies installed for `{file_name}`",
                                 parse_mode='Markdown')
            except Exception:
                pass
            return True
        else:
            stderr = (result.stderr or result.stdout or "unknown")[-800:]
            try:
                bot.send_message(chat_id,
                                 f"⚠️ Dependency install failed for `{file_name}`:\n```\n{stderr}\n```",
                                 parse_mode='Markdown')
            except Exception:
                pass
            return False
    except subprocess.TimeoutExpired:
        try:
            bot.send_message(chat_id,
                             f"⚠️ Dependency install timed out for `{file_name}`",
                             parse_mode='Markdown')
        except Exception:
            pass
        return False
    except Exception as e:
        logger.error(f"pip install error: {e}", exc_info=True)
        return False


def install_npm_requirements(folder, chat_id, file_name):
    pkg_path = os.path.join(folder, 'package.json')
    if not os.path.isfile(pkg_path):
        return False
    try:
        try:
            bot.send_message(chat_id,
                             f"📦 Installing Node.js dependencies for `{file_name}`...\n"
                             f"⏳ This may take a while...",
                             parse_mode='Markdown')
        except Exception:
            pass

        cmd = ['npm', 'install', '--prefix', folder, '--no-audit', '--no-fund']
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=NPM_INSTALL_TIMEOUT,
            cwd=folder,
            stdin=subprocess.DEVNULL,
        )
        if result.returncode == 0:
            try:
                bot.send_message(chat_id,
                                 f"✅ Node.js dependencies installed for `{file_name}`",
                                 parse_mode='Markdown')
            except Exception:
                pass
            return True
        else:
            stderr = (result.stderr or result.stdout or "unknown")[-800:]
            try:
                bot.send_message(chat_id,
                                 f"⚠️ npm install failed for `{file_name}`:\n```\n{stderr}\n```",
                                 parse_mode='Markdown')
            except Exception:
                pass
            return False
    except subprocess.TimeoutExpired:
        try:
            bot.send_message(chat_id,
                             f"⚠️ npm install timed out for `{file_name}`",
                             parse_mode='Markdown')
        except Exception:
            pass
        return False
    except Exception as e:
        logger.error(f"npm install error: {e}", exc_info=True)
        return False


def install_dependencies_if_needed(user_id, file_id, chat_id):
    """🔧 FIX #2: guarded so two concurrent starts don't both run pip."""
    fi = find_file_record(user_id, file_id)
    if not fi or fi['file_type'] not in ('py', 'js'):
        return

    sk = f"{user_id}_{file_id}"
    with SCRIPTS_LOCK:
        if sk in DEPS_INSTALLING:
            logger.info(f"Dep install already running for {sk}, skipping.")
            return
        DEPS_INSTALLING.add(sk)

    folder = get_upload_folder(user_id, file_id)
    fname = fi['file_name']
    try:
        if fi['file_type'] == 'py':
            req_path = os.path.join(folder, 'requirements.txt')
            if os.path.isfile(req_path):
                logger.info(f"Auto-installing pip deps for {fname} (User: {user_id})")
                install_pip_requirements(folder, chat_id, fname)
        elif fi['file_type'] == 'js':
            pkg_path = os.path.join(folder, 'package.json')
            if os.path.isfile(pkg_path):
                logger.info(f"Auto-installing npm deps for {fname} (User: {user_id})")
                install_npm_requirements(folder, chat_id, fname)
    except Exception as e:
        logger.error(f"Auto-dep install error: {e}")
    finally:
        with SCRIPTS_LOCK:
            DEPS_INSTALLING.discard(sk)

# =============================================================================
# MENU
# =============================================================================
def create_main_menu_inline(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton('📢 Updates Channel', url=UPDATE_CHANNEL),
        types.InlineKeyboardButton('📤 Upload File', callback_data='upload'),
        types.InlineKeyboardButton('📂 Check Files', callback_data='check_files'),
        types.InlineKeyboardButton('⚡ Bot Speed', callback_data='speed'),
        types.InlineKeyboardButton('📞 Contact Owner',
                                   url=f'https://t.me/{YOUR_USERNAME.replace("@", "")}')
    ]
    if user_id in admin_ids:
        admin_buttons = [
            types.InlineKeyboardButton('💳 Subscriptions', callback_data='subscription'),
            types.InlineKeyboardButton('📊 Statistics', callback_data='stats'),
            types.InlineKeyboardButton('🔒 Lock Bot' if not bot_locked else '🔓 Unlock Bot',
                                       callback_data='lock_bot' if not bot_locked else 'unlock_bot'),
            types.InlineKeyboardButton('📢 Broadcast', callback_data='broadcast'),
            types.InlineKeyboardButton('👑 Admin Panel', callback_data='admin_panel'),
            types.InlineKeyboardButton('🟢 Run All Scripts', callback_data='run_all_scripts')
        ]
        markup.add(buttons[0])
        markup.add(buttons[1], buttons[2])
        markup.add(buttons[3], admin_buttons[0])
        markup.add(admin_buttons[1], admin_buttons[3])
        markup.add(admin_buttons[2], admin_buttons[5])
        markup.add(admin_buttons[4])
        markup.add(buttons[4])
    else:
        markup.add(buttons[0])
        markup.add(buttons[1], buttons[2])
        markup.add(buttons[3])
        markup.add(buttons[4])
    return markup


def create_reply_keyboard_main_menu(user_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    layout = ADMIN_COMMAND_BUTTONS_LAYOUT if user_id in admin_ids else COMMAND_BUTTONS_LAYOUT_USER
    for row_buttons_text in layout:
        markup.add(*[types.KeyboardButton(text) for text in row_buttons_text])
    return markup


def create_control_buttons(script_owner_id, file_id, file_name, is_running=True,
                           auto_restart=False, auto_start=False, port=0):
    markup = types.InlineKeyboardMarkup(row_width=2)
    if is_running:
        markup.row(
            types.InlineKeyboardButton("🔴 Stop", callback_data=f'stop_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🔄 Restart", callback_data=f'restart_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("🗑️ Delete", callback_data=f'delete_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("📜 Logs", callback_data=f'logs_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("📊 Resources", callback_data=f'resources_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("⚙️ Auto-Restart: " + ("ON" if auto_restart else "OFF"),
                                       callback_data=f'autorestart_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("🔁 Auto-Start: " + ("ON" if auto_start else "OFF"),
                                       callback_data=f'autostart_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🔄 Update", callback_data=f'update_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("📦 Install Deps", callback_data=f'installdeps_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🧹 Clear Log", callback_data=f'clearlog_{script_owner_id}_{file_id}')
        )
        if port:
            markup.row(types.InlineKeyboardButton(
                f"🌐 Port: {port}", callback_data=f'portinfo_{script_owner_id}_{file_id}'))
    else:
        markup.row(
            types.InlineKeyboardButton("🟢 Start", callback_data=f'start_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🗑️ Delete", callback_data=f'delete_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("📜 View Logs", callback_data=f'logs_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🧹 Clear Log", callback_data=f'clearlog_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("📊 Resources", callback_data=f'resources_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("⚙️ Auto-Restart: " + ("ON" if auto_restart else "OFF"),
                                       callback_data=f'autorestart_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("🔁 Auto-Start: " + ("ON" if auto_start else "OFF"),
                                       callback_data=f'autostart_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🔄 Update", callback_data=f'update_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("📦 Install Deps", callback_data=f'installdeps_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("🔧 Env Vars", callback_data=f'envmanage_{script_owner_id}_{file_id}')
        )
        markup.row(
            types.InlineKeyboardButton("✏️ Rename", callback_data=f'rename_{script_owner_id}_{file_id}'),
            types.InlineKeyboardButton("📁 List Files", callback_data=f'filelist_{script_owner_id}_{file_id}')
        )
        if port:
            markup.row(types.InlineKeyboardButton(
                f"🌐 Port: {port}", callback_data=f'portinfo_{script_owner_id}_{file_id}'))
    markup.add(types.InlineKeyboardButton("🔙 Back to Files", callback_data='check_files'))
    return markup


def create_admin_panel():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton('➕ Add Admin', callback_data='add_admin'),
        types.InlineKeyboardButton('➖ Remove Admin', callback_data='remove_admin')
    )
    markup.row(types.InlineKeyboardButton('📋 List Admins', callback_data='list_admins'))
    markup.row(
        types.InlineKeyboardButton('👥 User List', callback_data='user_list'),
        types.InlineKeyboardButton('🟢 Running Bots', callback_data='running_bots')
    )
    markup.row(
        types.InlineKeyboardButton('📁 All Files', callback_data='all_files'),
        types.InlineKeyboardButton('🔍 Search User', callback_data='search_user')
    )
    markup.row(
        types.InlineKeyboardButton('🚫 Ban User', callback_data='ban_user_init'),
        types.InlineKeyboardButton('✅ Unban User', callback_data='unban_user_init')
    )
    markup.row(
        types.InlineKeyboardButton('📋 Banned List', callback_data='banned_list'),
        types.InlineKeyboardButton('🔢 Set User Limit', callback_data='set_limit_init')
    )
    markup.row(
        types.InlineKeyboardButton('👁️ View User Files', callback_data='view_user_files_init'),
        types.InlineKeyboardButton('💀 Kill User Bots', callback_data='kill_user_bots_init')
    )
    markup.row(
        types.InlineKeyboardButton('🛑 Stop All Bots', callback_data='stop_all_bots'),
        types.InlineKeyboardButton('🧹 Clean Logs', callback_data='clean_logs')
    )
    markup.row(
        types.InlineKeyboardButton('🔧 Maintenance: ON' if not maintenance_mode else '🔧 Maintenance: OFF',
                                   callback_data='toggle_maintenance'),
        types.InlineKeyboardButton('✏️ Set Welcome', callback_data='set_welcome_init')
    )
    markup.row(
        types.InlineKeyboardButton('📦 Backup Now', callback_data='backup_now'),
        types.InlineKeyboardButton('📥 Download DB', callback_data='download_db')
    )
    markup.row(
        types.InlineKeyboardButton('📦 Backup Info', callback_data='backup_info'),
        types.InlineKeyboardButton('♻️ Restore', callback_data='restore_info')
    )
    markup.row(
        types.InlineKeyboardButton('🖥️ System Info', callback_data='system_info'),
        types.InlineKeyboardButton('⏱️ Uptime', callback_data='uptime')
    )
    markup.row(types.InlineKeyboardButton('🔙 Back to Main', callback_data='back_to_main'))
    return markup


def create_subscription_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton('➕ Add Subscription', callback_data='add_subscription'),
        types.InlineKeyboardButton('➖ Remove Subscription', callback_data='remove_subscription')
    )
    markup.row(types.InlineKeyboardButton('🔍 Check Subscription', callback_data='check_subscription'))
    markup.row(types.InlineKeyboardButton('🔙 Back to Main', callback_data='back_to_main'))
    return markup


def create_env_management_menu(owner_id, file_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton('➕ Add Var', callback_data=f'envadd_{owner_id}_{file_id}'),
        types.InlineKeyboardButton('📋 List Vars', callback_data=f'envlist_{owner_id}_{file_id}')
    )
    markup.row(types.InlineKeyboardButton('🔙 Back to Files', callback_data='check_files'))
    return markup

# =============================================================================
# SCRIPT RUNNER  (🔧 FIX #5: monitor thread has bounded lifetime)
# =============================================================================
def _early_crash_hint(log_path):
    """🔧 FIX #6: read first 1500 chars of log to detect immediate crashes."""
    try:
        if not os.path.exists(log_path):
            return ""
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read(1500)
    except Exception:
        return ""


def _notify_user(chat_id, text, parse_mode='Markdown'):
    try:
        bot.send_message(chat_id, text, parse_mode=parse_mode)
    except Exception:
        try:
            bot.send_message(chat_id, text)
        except Exception:
            pass


def run_script(script_path, script_owner_id, upload_folder, file_name, file_id, message_obj_for_reply,
               is_auto_restart=False):
    script_key = f"{script_owner_id}_{file_id}"
    logger.info(f"Starting Python: {script_path} (Key: {script_key})")
    log_file = None
    try:
        if not os.path.exists(script_path):
            bot.reply_to(message_obj_for_reply, f"❌ Script '{file_name}' not found!")
            remove_user_file_db(script_owner_id, file_id)
            return

        log_file_path = os.path.join(upload_folder, f"{os.path.splitext(file_name)[0]}.log")
        try:
            log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
        except Exception as e:
            bot.reply_to(message_obj_for_reply, f"❌ Log open failed: {e}")
            return

        startupinfo = None
        creationflags = 0
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE

        user_env = build_subprocess_env(upload_folder, script_owner_id, file_id)
        process = subprocess.Popen(
            [sys.executable, script_path],
            cwd=upload_folder,
            stdout=log_file, stderr=log_file, stdin=subprocess.DEVNULL,
            startupinfo=startupinfo, creationflags=creationflags,
            start_new_session=(os.name != 'nt'),
            encoding='utf-8', errors='ignore', env=user_env,
        )
        logger.info(f"Started PID {process.pid} for {script_key}")
        fi = find_file_record(script_owner_id, file_id)
        port = fi.get('port', 0) if fi else 0
        auto_restart_flag = fi.get('auto_restart', False) if fi else False
        chat_id = message_obj_for_reply.chat.id

        with SCRIPTS_LOCK:
            bot_scripts[script_key] = {
                'process': process, 'log_file': log_file,
                'file_name': file_name, 'file_id': file_id,
                'chat_id': chat_id,
                'script_owner_id': script_owner_id,
                'start_time': datetime.now(),
                'user_folder': upload_folder,
                'type': 'py', 'script_key': script_key,
                'port': port, 'auto_restart': auto_restart_flag,
                'restart_count': fi.get('restart_count', 0) if fi else 0,
                'log_path': log_file_path,
            }
            if port:
                USED_PORTS[script_key] = port

        prefix = "🔄 Auto-restarted" if is_auto_restart else "✅ Started"
        try:
            bot.reply_to(message_obj_for_reply,
                         f"{prefix} Python script '{file_name}'! (PID: {process.pid})")
        except Exception:
            pass

        threading.Thread(
            target=_monitor_process,
            args=(script_key, script_path, script_owner_id, upload_folder, file_name, file_id),
            daemon=True
        ).start()
    except Exception as e:
        if log_file and not log_file.closed:
            try:
                log_file.close()
            except Exception:
                pass
        logger.error(f"Python start error: {e}", exc_info=True)
        try:
            bot.reply_to(message_obj_for_reply, f"❌ Error: {str(e)}")
        except Exception:
            pass
        bot_scripts.pop(script_key, None)


def run_js_script(script_path, script_owner_id, upload_folder, file_name, file_id, message_obj_for_reply,
                  is_auto_restart=False):
    script_key = f"{script_owner_id}_{file_id}"
    logger.info(f"Starting JS: {script_path} (Key: {script_key})")
    log_file = None
    try:
        if not os.path.exists(script_path):
            bot.reply_to(message_obj_for_reply, f"❌ Script '{file_name}' not found!")
            remove_user_file_db(script_owner_id, file_id)
            return

        log_file_path = os.path.join(upload_folder, f"{os.path.splitext(file_name)[0]}.log")
        try:
            log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
        except Exception as e:
            bot.reply_to(message_obj_for_reply, f"❌ Log open failed: {e}")
            return

        startupinfo = None
        creationflags = 0
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE

        user_env = build_subprocess_env(upload_folder, script_owner_id, file_id)
        process = subprocess.Popen(
            ['node', script_path],
            cwd=upload_folder,
            stdout=log_file, stderr=log_file, stdin=subprocess.DEVNULL,
            startupinfo=startupinfo, creationflags=creationflags,
            start_new_session=(os.name != 'nt'),
            encoding='utf-8', errors='ignore', env=user_env,
        )
        logger.info(f"Started PID {process.pid} for {script_key}")
        fi = find_file_record(script_owner_id, file_id)
        port = fi.get('port', 0) if fi else 0
        auto_restart_flag = fi.get('auto_restart', False) if fi else False
        chat_id = message_obj_for_reply.chat.id

        with SCRIPTS_LOCK:
            bot_scripts[script_key] = {
                'process': process, 'log_file': log_file,
                'file_name': file_name, 'file_id': file_id,
                'chat_id': chat_id,
                'script_owner_id': script_owner_id,
                'start_time': datetime.now(),
                'user_folder': upload_folder,
                'type': 'js', 'script_key': script_key,
                'port': port, 'auto_restart': auto_restart_flag,
                'restart_count': fi.get('restart_count', 0) if fi else 0,
                'log_path': log_file_path,
            }
            if port:
                USED_PORTS[script_key] = port

        prefix = "🔄 Auto-restarted" if is_auto_restart else "✅ Started"
        try:
            bot.reply_to(message_obj_for_reply,
                         f"{prefix} JS script '{file_name}'! (PID: {process.pid})")
        except Exception:
            pass

        threading.Thread(
            target=_monitor_process,
            args=(script_key, script_path, script_owner_id, upload_folder, file_name, file_id),
            daemon=True
        ).start()
    except Exception as e:
        if log_file and not log_file.closed:
            try:
                log_file.close()
            except Exception:
                pass
        logger.error(f"JS start error: {e}", exc_info=True)
        try:
            bot.reply_to(message_obj_for_reply, f"❌ Error: {str(e)}")
        except Exception:
            pass
        bot_scripts.pop(script_key, None)


def _monitor_process(script_key, script_path, script_owner_id, upload_folder, file_name, file_id):
    """🔧 FIX #5: bounded wait so long-running scripts don't leak monitor threads.
    🔧 FIX #6: send full traceback on immediate crash."""
    info = bot_scripts.get(script_key)
    if not info or not info.get('process'):
        return
    process = info['process']
    chat_id = info['chat_id']
    stype = info['type']
    log_path = info.get('log_path') or os.path.join(
        upload_folder, f"{os.path.splitext(file_name)[0]}.log")

    start_time = time.time()
    try:
        # 🔧 FIX #5: use poll with timeout instead of unbounded wait()
        while True:
            try:
                rc = process.poll()
                if rc is not None:
                    break
            except Exception:
                break
            time.sleep(2)
    except Exception:
        pass

    runtime = time.time() - start_time
    logger.warning(f"Process {script_key} exited after {runtime:.1f}s (PID: {process.pid})")

    # Read tail of log for crash report
    last_lines = get_last_log_lines(log_path, 20)

    # Ignore stale monitor threads if this script key has since been reused.
    current_info = bot_scripts.get(script_key)
    if current_info and current_info.get('process') is not process:
        return

    with SCRIPTS_LOCK:
        manually_stopped = script_key in MANUALLY_STOPPED
    fi = find_file_record(script_owner_id, file_id)
    auto_restart_enabled = fi.get('auto_restart', False) if fi else False
    restart_count = fi.get('restart_count', 0) if fi else 0
    if restart_count and runtime >= STABLE_RUNTIME_RESET:
        update_restart_count(script_owner_id, file_id, 0)
        restart_count = 0

    _cleanup_script_entry(script_key, expected_process=process)
    if manually_stopped:
        logger.info("Process %s was intentionally stopped; auto-restart suppressed.", script_key)
        return

    # 🔧 FIX #6: for very short lifetimes, show the first lines too (where traceback appears)
    early_hint = ""
    if runtime < 10:
        first_chunk = _early_crash_hint(log_path)
        if first_chunk:
            early_hint = f"\n\n🔍 Script output (first lines):\n```\n{first_chunk[:800]}\n```"

    if not AUTO_RESTART_ENABLED or not auto_restart_enabled:
        if script_owner_id not in muted_users:
            crash_msg = (
                f"⚠️ Script crashed!\n\n"
                f"📄 `{file_name}`\n🆔 `{file_id}`\n👤 `{script_owner_id}`\n"
                f"⏱️ Ran for: `{runtime:.0f}s`\n\n"
                f"📜 Last log:\n```\n{last_lines[:1500]}\n```"
                f"{early_hint}"
            )
            _notify_user(chat_id, crash_msg)
        return

    if restart_count >= AUTO_RESTART_MAX_RETRIES:
        _notify_user(chat_id,
                     f"🛑 Auto-restart limit reached for `{file_name}`.\n"
                     f"Restarts: {restart_count}/{AUTO_RESTART_MAX_RETRIES}\n"
                     f"Enable auto-restart again from the control panel.\n\n"
                     f"📜 Last log:\n```\n{last_lines[:1000]}\n```")
        update_restart_count(script_owner_id, file_id, 0)
        return

    update_restart_count(script_owner_id, file_id, restart_count + 1)
    _notify_user(chat_id,
                 f"🔄 Auto-restarting `{file_name}`...\n"
                 f"Attempt {restart_count + 1}/{AUTO_RESTART_MAX_RETRIES}\n"
                 f"Cooldown: {AUTO_RESTART_COOLDOWN}s")

    time.sleep(AUTO_RESTART_COOLDOWN)
    with SCRIPTS_LOCK:
        if script_key in MANUALLY_STOPPED:
            logger.info("Auto-restart cancelled after stop request: %s", script_key)
            return
    if _polling_stop.is_set():
        return
    if not os.path.exists(script_path):
        logger.warning(f"Script file gone, not restarting: {script_path}")
        return

    class _FakeMsg:
        class _Chat:
            id = chat_id
        class _FromUser:
            id = script_owner_id
        chat = _Chat()
        from_user = _FromUser()
        message_id = 0

    try:
        if stype == 'py':
            run_script(script_path, script_owner_id, upload_folder, file_name, file_id,
                       _FakeMsg(), is_auto_restart=True)
        else:
            run_js_script(script_path, script_owner_id, upload_folder, file_name, file_id,
                          _FakeMsg(), is_auto_restart=True)
    except Exception as e:
        logger.error(f"Auto-restart failed: {e}", exc_info=True)

# =============================================================================
# FILE HANDLERS
# =============================================================================
def _is_within(base, target):
    base = os.path.realpath(base)
    target = os.path.realpath(target)
    try:
        return os.path.commonpath([base, target]) == base
    except ValueError:
        return False


def _flatten_single_root(root):
    """Drop macOS junk and unwrap archives that contain one top-level folder."""
    junk = os.path.join(root, '__MACOSX')
    if os.path.isdir(junk):
        shutil.rmtree(junk, ignore_errors=True)
    for _ in range(3):
        entries = [e for e in os.listdir(root) if e != '.DS_Store']
        if len(entries) == 1 and os.path.isdir(os.path.join(root, entries[0])):
            root = os.path.join(root, entries[0])
        else:
            break
    return root


def _extract_archive(archive_path, dest_dir, ext):
    max_bytes = MAX_ARCHIVE_UNCOMPRESSED_MB * 1024 * 1024
    os.makedirs(dest_dir, exist_ok=True)
    if ext == '.zip':
        with zipfile.ZipFile(archive_path, 'r') as zf:
            total = 0
            for member in zf.infolist():
                total += member.file_size
                if total > max_bytes:
                    raise Exception(f"Archive too large (> {MAX_ARCHIVE_UNCOMPRESSED_MB} MB uncompressed)")
                if not _is_within(dest_dir, os.path.join(dest_dir, member.filename)):
                    raise zipfile.BadZipFile(f"Unsafe path: {member.filename}")
            zf.extractall(dest_dir)
    elif ext in ('.tar.gz', '.tgz', '.tar'):
        with tarfile.open(archive_path, 'r:*') as tf:
            safe_members = []
            total = 0
            for m in tf.getmembers():
                if not _is_within(dest_dir, os.path.join(dest_dir, m.name)):
                    raise Exception(f"Unsafe path: {m.name}")
                if m.issym() or m.islnk() or not (m.isfile() or m.isdir()):
                    continue  # skip links / devices
                total += max(m.size, 0)
                if total > max_bytes:
                    raise Exception(f"Archive too large (> {MAX_ARCHIVE_UNCOMPRESSED_MB} MB uncompressed)")
                safe_members.append(m)
            try:
                tf.extractall(dest_dir, members=safe_members, filter='data')
            except TypeError:
                tf.extractall(dest_dir, members=safe_members)
    else:
        raise Exception(f"Unsupported archive: {ext}")


def handle_zip_file(downloaded_file_content, file_name_zip, message, ext='.zip'):
    user_id = message.from_user.id
    file_id = _new_file_id()
    upload_folder = get_upload_folder(user_id, file_id)
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp(prefix=f"user{user_id}zip")
        archive_path = os.path.join(temp_dir, file_name_zip)
        with open(archive_path, 'wb') as nf:
            nf.write(downloaded_file_content)

        extract_root = os.path.join(temp_dir, '_x')
        _extract_archive(archive_path, extract_root, ext)
        extract_root = _flatten_single_root(extract_root)
        if SECURITY_SCAN_ENABLED and user_id not in admin_ids:
            bad = security_scan_dir(extract_root)
            if bad:
                _alert_admins(f"🛑 Blocked archive from <code>{user_id}</code>: {_h(bad)}")
                raise Exception(f"Blocked by security scan: {bad}")
        extracted = os.listdir(extract_root)
        py_files = [f for f in extracted if f.lower().endswith('.py')]
        js_files = [f for f in extracted if f.lower().endswith('.js')]
        main_script_name, file_type = None, None
        for p in ['main.py', 'bot.py', 'app.py']:
            if p in py_files:
                main_script_name, file_type = p, 'py'
                break
        if not main_script_name:
            for p in ['index.js', 'main.js', 'bot.js', 'app.js']:
                if p in js_files:
                    main_script_name, file_type = p, 'js'
                    break
        if not main_script_name:
            if py_files:
                main_script_name, file_type = py_files[0], 'py'
            elif js_files:
                main_script_name, file_type = js_files[0], 'js'
        if not main_script_name:
            bot.reply_to(message, "❌ No `.py` or `.js` script found!")
            return

        for item in os.listdir(extract_root):
            src = os.path.join(extract_root, item)
            dst = os.path.join(upload_folder, item)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            elif os.path.exists(dst):
                os.remove(dst)
            shutil.move(src, dst)

        save_user_file(user_id, file_id, main_script_name, file_type, 0, False)
        main_path = os.path.join(upload_folder, main_script_name)
        bot.reply_to(message,
                     f"✅ Extracted (id `{file_id}`). Starting `{main_script_name}`...",
                     parse_mode='Markdown')

        # 🔧 FIX #2: run dep install in a worker thread, then start in another thread
        def _post_extract():
            if AUTO_INSTALL_DEPS:
                install_dependencies_if_needed(user_id, file_id, message.chat.id)
            if file_type == 'py':
                run_script(main_path, user_id, upload_folder, main_script_name, file_id, message)
            else:
                run_js_script(main_path, user_id, upload_folder, main_script_name, file_id, message)

        threading.Thread(target=_post_extract, daemon=True).start()
    except (zipfile.BadZipFile, Exception) as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")
        shutil.rmtree(upload_folder, ignore_errors=True)
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


def _start_script_async(file_path, owner_id, folder, file_name, file_id, message, file_type):
    """🔧 FIX #2: install deps first (in this worker thread), then start."""
    try:
        if AUTO_INSTALL_DEPS:
            install_dependencies_if_needed(owner_id, file_id, message.chat.id)
        if file_type == 'py':
            run_script(file_path, owner_id, folder, file_name, file_id, message)
        else:
            run_js_script(file_path, owner_id, folder, file_name, file_id, message)
    except Exception as e:
        logger.error(f"_start_script_async: {e}", exc_info=True)


def handle_py_file(file_path, script_owner_id, upload_folder, file_name, file_id, message):
    try:
        save_user_file(script_owner_id, file_id, file_name, 'py')
        threading.Thread(
            target=_start_script_async,
            args=(file_path, script_owner_id, upload_folder, file_name, file_id, message, 'py'),
            daemon=True,
        ).start()
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")


def handle_js_file(file_path, script_owner_id, upload_folder, file_name, file_id, message):
    try:
        save_user_file(script_owner_id, file_id, file_name, 'js')
        threading.Thread(
            target=_start_script_async,
            args=(file_path, script_owner_id, upload_folder, file_name, file_id, message, 'js'),
            daemon=True,
        ).start()
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")


def handle_config_file(file_path, script_owner_id, upload_folder, file_name, file_id, message):
    try:
        _, ext = classify_file(file_name)
        save_user_file(script_owner_id, file_id, file_name, ext.lstrip('.') or 'config')
        bot.reply_to(message, f"✅ Config saved: `{file_name}` (id `{file_id}`)", parse_mode='Markdown')
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")


def handle_script_update(message, doc):
    uid = message.from_user.id
    state = UPDATE_STATE.pop(uid, None)
    if not state:
        return
    owner_id, file_id = state['owner_id'], state['file_id']
    fi = find_file_record(owner_id, file_id)
    if not fi:
        return bot.reply_to(message, "❌ File record not found.")

    folder = get_upload_folder(owner_id, file_id)
    old_name = fi['file_name']
    new_name = sanitize_filename(doc.file_name)
    if not new_name:
        return bot.reply_to(message, "❌ Invalid filename.")

    sk = f"{owner_id}_{file_id}"
    new_ext = os.path.splitext(new_name)[1].lower()
    if new_ext not in SCRIPT_EXTS or new_ext.lstrip('.') != fi['file_type']:
        return bot.reply_to(message, f"❌ Update must be a `.{fi['file_type']}` script.", parse_mode='Markdown')
    try:
        tg_file = bot.get_file(doc.file_id)
        content = bot.download_file(tg_file.file_path)
    except Exception as e:
        return bot.reply_to(message, f"❌ Failed to download: {e}")
    if SECURITY_SCAN_ENABLED and uid not in admin_ids:
        bad = security_scan_bytes(new_name, content)
        if bad:
            _alert_admins(f"🛑 Blocked update from <code>{uid}</code>: {_h(bad)}")
            return bot.reply_to(message, f"🛑 Blocked by security scan: {bad}")

    with SCRIPTS_LOCK:
        MANUALLY_STOPPED.add(sk)
    info = bot_scripts.get(sk)
    if info:
        kill_process_tree(info)
    bot_scripts.pop(sk, None)
    USED_PORTS.pop(sk, None)

    fpath = os.path.join(folder, new_name)
    try:
        with open(fpath, 'wb') as f:
            f.write(content)
    except Exception as e:
        return bot.reply_to(message, f"❌ Failed to save new file: {e}")

    if new_name != old_name:
        old_path = os.path.join(folder, old_name)
        if os.path.exists(old_path):
            os.remove(old_path)
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            try:
                c.execute('UPDATE user_files SET file_name = ? WHERE user_id = ? AND file_id = ?',
                          (new_name, owner_id, file_id))
                conn.commit()
                for f in user_files.get(owner_id, []):
                    if f['file_id'] == file_id:
                        f['file_name'] = new_name
            except Exception as e:
                logger.error(f"update_rename_db: {e}")
            finally:
                conn.close()

    bot.reply_to(message, f"✅ Updated to `{new_name}`. Installing deps & restarting...", parse_mode='Markdown')

    def _post_update():
        with SCRIPTS_LOCK:
            MANUALLY_STOPPED.discard(sk)
        install_dependencies_if_needed(owner_id, file_id, message.chat.id)
        if fi['file_type'] == 'py':
            run_script(fpath, owner_id, folder, new_name, file_id, message)
        else:
            run_js_script(fpath, owner_id, folder, new_name, file_id, message)

    threading.Thread(target=_post_update, daemon=True).start()

# =============================================================================
# BACKUP SYSTEM
# =============================================================================
def _create_backup_zip() -> str:
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_name = f"hosting_backup_{timestamp}.zip"
    zip_path = os.path.join(BACKUP_DIR, zip_name)
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            if os.path.exists(DATABASE_PATH):
                zf.write(DATABASE_PATH, arcname='inf/bot_data.db')
            for root, dirs, files in os.walk(UPLOAD_BOTS_DIR):
                for file in files:
                    fp = os.path.join(root, file)
                    arc = os.path.relpath(fp, PERSISTENT_DIR)
                    zf.write(fp, arcname=arc)
            readme = (
                f"Hosting Bot Backup\n"
                f"====================\n"
                f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Owner ID: {OWNER_ID}\n"
                f"Users: {len(active_users)}\n"
                f"Admins: {len(admin_ids)}\n"
                f"Files: {sum(len(f) for f in user_files.values())}\n"
            )
            zf.writestr('README.txt', readme)
        logger.info(f"✅ Backup: {zip_path}")
        return zip_path
    except Exception as e:
        logger.error(f"Backup failed: {e}", exc_info=True)
        raise


def _cleanup_old_backups():
    try:
        backups = sorted(
            glob.glob(os.path.join(BACKUP_DIR, 'hosting_backup*.zip')),
            key=os.path.getmtime, reverse=True
        )
        for old in backups[AUTO_BACKUP_KEEP:]:
            try:
                os.remove(old)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"backup cleanup: {e}")


def _send_backup_to_admins(zip_path: str, notify_msg: str = None):
    if not os.path.exists(zip_path):
        return
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    if size_mb > 45:
        for admin_id in [OWNER_ID] + list(admin_ids):
            try:
                bot.send_message(admin_id,
                                 f"⚠️ Backup too large ({size_mb:.1f} MB)\n📁 `{zip_path}`",
                                 parse_mode='Markdown')
            except Exception:
                pass
        return

    caption = notify_msg or (
        f"📦 *Backup*\n\n"
        f"📅 `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
        f"👥 Users: `{len(active_users)}`\n"
        f"📁 Files: `{sum(len(f) for f in user_files.values())}`\n"
        f"📦 Size: `{size_mb:.2f} MB`"
    )
    for admin_id in [OWNER_ID] + list(admin_ids):
        try:
            with open(zip_path, 'rb') as f:
                bot.send_document(admin_id, f,
                                  visible_file_name=os.path.basename(zip_path),
                                  caption=caption, parse_mode='Markdown')
        except Exception as e:
            logger.error(f"Send backup to {admin_id}: {e}")


def _run_backup(auto: bool = False):
    try:
        zip_path = _create_backup_zip()
        _cleanup_old_backups()
        prefix = "🔄 Auto Backup" if auto else "✅ Manual Backup"
        msg = (
            f"{prefix}\n\n"
            f"📅 `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
            f"👥 Users: `{len(active_users)}`\n"
            f"📁 Files: `{sum(len(f) for f in user_files.values())}`\n"
            f"📦 Size: `{os.path.getsize(zip_path) / (1024*1024):.2f} MB`"
        )
        _send_backup_to_admins(zip_path, msg)
        return True
    except Exception as e:
        logger.error(f"Backup error: {e}", exc_info=True)
        return False


def _auto_backup_loop():
    if not AUTO_BACKUP_ENABLED:
        logger.info("Auto-backup disabled.")
        return
    logger.info(f"Auto-backup every {AUTO_BACKUP_INTERVAL_HOURS}h")
    _polling_stop.wait(60)
    while not _polling_stop.is_set():
        try:
            _polling_stop.wait(AUTO_BACKUP_INTERVAL_HOURS * 3600)
            if _polling_stop.is_set():
                break
            _run_backup(auto=True)
        except Exception as e:
            logger.error(f"Auto-backup loop: {e}")


def start_auto_backup_thread():
    threading.Thread(target=_auto_backup_loop, name="AutoBackup", daemon=True).start()

# =============================================================================
# RESTORE SYSTEM
# =============================================================================
def _validate_backup_zip(zip_path: str):
    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            has_db = any('bot_data.db' in n for n in names)
            has_uploads = any('upload_bots/' in n for n in names)
            if not has_db and not has_uploads:
                return False, "❌ This zip has no hosting data"
            parts = []
            if has_db:
                parts.append("DB")
            if has_uploads:
                parts.append("Uploads")
            return True, f"✅ Valid backup ({', '.join(parts)})"
    except zipfile.BadZipFile:
        return False, "❌ Invalid zip"
    except Exception as e:
        return False, f"❌ Error: {e}"


def _restore_from_zip(zip_path: str):
    try:
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        if os.path.exists(DATABASE_PATH):
            shutil.copy2(DATABASE_PATH, os.path.join(SAFETY_DIR, f'bot_data_{timestamp}.db'))

        temp_extract = tempfile.mkdtemp(prefix='restore_')
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                for member in zf.infolist():
                    mp = os.path.abspath(os.path.join(temp_extract, member.filename))
                    if not mp.startswith(os.path.abspath(temp_extract)):
                        raise Exception(f"Unsafe: {member.filename}")
                zf.extractall(temp_extract)

            for sk in list(bot_scripts.keys()):
                info = bot_scripts.get(sk)
                if info:
                    try:
                        kill_process_tree(info)
                    except Exception:
                        pass
            bot_scripts.clear()

            db_restored = False
            for src in [os.path.join(temp_extract, 'inf', 'bot_data.db'),
                        os.path.join(temp_extract, 'bot_data.db')]:
                if os.path.exists(src):
                    if os.path.exists(DATABASE_PATH):
                        os.remove(DATABASE_PATH)
                    shutil.copy2(src, DATABASE_PATH)
                    db_restored = True
                    break

            uploads_restored = False
            for src in [os.path.join(temp_extract, 'upload_bots'),
                        os.path.join(temp_extract, 'data', 'upload_bots')]:
                if os.path.isdir(src):
                    if os.path.exists(UPLOAD_BOTS_DIR):
                        safety_uploads = os.path.join(SAFETY_DIR, f'upload_bots_{timestamp}')
                        try:
                            shutil.move(UPLOAD_BOTS_DIR, safety_uploads)
                        except Exception:
                            shutil.rmtree(UPLOAD_BOTS_DIR, ignore_errors=True)
                    shutil.copytree(src, UPLOAD_BOTS_DIR)
                    uploads_restored = True
                    break

            if not db_restored and not uploads_restored:
                return False, "❌ Backup has nothing"

            parts = []
            if db_restored:
                parts.append("✅ Database")
            if uploads_restored:
                parts.append("✅ Uploads")
            return True, "\n".join(parts) + f"\n💾 Safety: `{SAFETY_DIR}/bot_data_{timestamp}.db`"
        finally:
            shutil.rmtree(temp_extract, ignore_errors=True)
    except Exception as e:
        logger.error(f"Restore failed: {e}", exc_info=True)
        return False, f"❌ {e}"


def _restore_db_only(db_path: str):
    try:
        if not os.path.exists(db_path):
            return False, "❌ File not found"
        with open(db_path, 'rb') as f:
            header = f.read(16)
            if not header.startswith(b'SQLite format 3'):
                return False, "❌ Not a valid SQLite DB"

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if os.path.exists(DATABASE_PATH):
            shutil.copy2(DATABASE_PATH, os.path.join(SAFETY_DIR, f'bot_data_{timestamp}.db'))
        if os.path.exists(DATABASE_PATH):
            os.remove(DATABASE_PATH)
        shutil.copy2(db_path, DATABASE_PATH)
        return True, f"✅ DB restored\n💾 Safety: `{SAFETY_DIR}/bot_data_{timestamp}.db`"
    except Exception as e:
        return False, f"❌ {e}"

# =============================================================================
# LOGIC FUNCTIONS
# =============================================================================
def _logic_send_welcome(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    user_name = message.from_user.first_name
    user_username = message.from_user.username

    if user_id in banned_users and user_id not in admin_ids:
        bot.send_message(chat_id, "🚫 You are banned from using this bot.")
        return
    if maintenance_mode and user_id not in admin_ids:
        bot.send_message(chat_id, MAINTENANCE_MSG)
        return
    if bot_locked and user_id not in admin_ids:
        bot.send_message(chat_id, "⚠️ Bot locked by admin.")
        return

    user_bio = "Could not fetch bio"
    photo_file_id = None
    try:
        user_bio = bot.get_chat(user_id).bio or "No bio"
    except Exception:
        pass
    try:
        p = bot.get_user_profile_photos(user_id, limit=1)
        if p.photos:
            photo_file_id = p.photos[0][-1].file_id
    except Exception:
        pass

    if user_id not in active_users:
        add_active_user(user_id)
        try:
            note = f"🎉 New user!\n👤 {user_name}\n✳️ @{user_username or 'N/A'}\n🆔 `{user_id}`\n📝 {user_bio}"
            bot.send_message(OWNER_ID, note, parse_mode='Markdown')
            if photo_file_id:
                bot.send_photo(OWNER_ID, photo_file_id, caption=f"Pic of {user_id}")
        except Exception:
            pass

    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
    expiry_info = ""

    if user_id == OWNER_ID:
        user_status = "👑 Owner"
    elif user_id in admin_ids:
        user_status = "🛡️ Admin"
    elif user_id in user_subscriptions:
        expiry_date = user_subscriptions[user_id].get('expiry')
        if expiry_date and expiry_date > datetime.now():
            user_status = "⭐ Premium"
            days_left = (expiry_date - datetime.now()).days
            expiry_info = f"\n⏳ Expires in: {days_left} days"
        else:
            user_status = "🆓 Free User (Expired)"
            remove_subscription_db(user_id)
    else:
        user_status = "🆓 Free User"

    mute_indicator = " 🔕" if user_id in muted_users else ""
    custom_welcome = CUSTOM_WELCOME_MSG.get('msg', '')

    if custom_welcome:
        welcome_msg_text = (
            f"{custom_welcome}\n\n"
            f"🆔 Your User ID: `{user_id}`\n"
            f"🔰 Status: {user_status}{expiry_info}{mute_indicator}\n"
            f"📁 Scripts: {current_files} / {limit_str}\n\n"
            f"👇 Use buttons or type commands."
        )
    else:
        welcome_msg_text = (
            f"〽️ Welcome, {user_name}!\n\n"
            f"🆔 Your User ID: `{user_id}`\n"
            f"✳️ Username: `@{user_username or 'Not set'}`\n"
            f"🔰 Status: {user_status}{expiry_info}{mute_indicator}\n"
            f"📁 Scripts: {current_files} / {limit_str}\n\n"
            f"🤖 Host & run Python (`.py`) or JS (`.js`) scripts.\n"
            f"   Upload single scripts, `.env`, `.json`, `.zip`, `.tar.gz` archives.\n"
            f"   Dependencies (requirements.txt / package.json) are auto-installed.\n\n"
            f"👇 Use buttons or type commands."
        )

    main_reply_markup = create_reply_keyboard_main_menu(user_id)
    try:
        if photo_file_id:
            bot.send_photo(chat_id, photo_file_id)
        bot.send_message(chat_id, welcome_msg_text,
                         reply_markup=main_reply_markup, parse_mode='Markdown')
    except Exception:
        try:
            bot.send_message(chat_id, welcome_msg_text,
                             reply_markup=main_reply_markup, parse_mode='Markdown')
        except Exception:
            pass


def _logic_updates_channel(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('📢 Updates Channel', url=UPDATE_CHANNEL))
    bot.reply_to(message, "Visit our Updates Channel:", reply_markup=markup)


def _logic_upload_file(message):
    user_id = message.from_user.id
    if user_id in banned_users and user_id not in admin_ids:
        bot.reply_to(message, "🚫 You are banned from using this bot.")
        return
    if maintenance_mode and user_id not in admin_ids:
        bot.reply_to(message, MAINTENANCE_MSG)
        return
    if bot_locked and user_id not in admin_ids:
        bot.reply_to(message, "⚠️ Bot locked.")
        return

    file_limit = get_user_file_limit(user_id)
    current_files = get_user_file_count(user_id)
    if current_files >= file_limit:
        limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
        bot.reply_to(message, f"⚠️ Script limit ({current_files}/{limit_str}) reached.")
        return

    bot.reply_to(message,
                 "📤 Send your file:\n"
                 "• `script.py` / `script.js` — runs automatically\n"
                 "• `archive.zip` / `.tar.gz` — extracts & runs main script\n"
                 "• `requirements.txt` / `package.json` — saved with script\n"
                 "• `.env`, `.json`, `.txt`, `.yaml` etc. — saved only\n\n"
                 "ℹ️ Dependencies are auto-installed.\n"
                 "ℹ️ Each upload gets its own folder.",
                 parse_mode='Markdown')


def _logic_check_files(message):
    user_id = message.from_user.id
    files = user_files.get(user_id, [])
    if not files:
        bot.reply_to(message, "📂 Your files:\n\n(No files uploaded yet)")
        return

    markup = types.InlineKeyboardMarkup(row_width=1)
    for f in sorted(files, key=lambda x: (x['file_name'].lower(), x['file_id'])):
        fid, fname, ftype = f['file_id'], f['file_name'], f['file_type']
        is_running = is_bot_running(user_id, fid)
        if ftype in ('py', 'js'):
            icon = "🟢 Running" if is_running else "🔴 Stopped"
        else:
            icon = "📄 Config"
        markup.add(types.InlineKeyboardButton(
            f"{fname} · {fid[:6]} ({ftype}) - {icon}",
            callback_data=f'file_{user_id}_{fid}'))
    bot.reply_to(message, "📂 Your files:", reply_markup=markup)


def _logic_bot_speed(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    start = time.time()
    wait_msg = bot.reply_to(message, "🏃 Testing speed...")
    try:
        bot.send_chat_action(chat_id, 'typing')
        rt = round((time.time() - start) * 1000, 2)
        status = "🔓 Unlocked" if not bot_locked else "🔒 Locked"
        lvl = get_user_status_str(user_id)
        mute_line = "🔕 Notifications: OFF (use /unmute)" if user_id in muted_users else "🔔 Notifications: ON (use /mute)"
        bot.edit_message_text(
            f"⚡ Bot Speed:\n\n⏱️ API: {rt} ms\n🚦 Status: {status}\n"
            f"👤 You: {lvl}\n⏳ Uptime: {get_uptime_str()}\n{mute_line}",
            chat_id, wait_msg.message_id)
    except Exception as e:
        logger.error(f"speed: {e}")
        try:
            bot.edit_message_text("❌ Error.", chat_id, wait_msg.message_id)
        except Exception:
            pass


def _logic_contact_owner(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(
        '📞 Contact Owner', url=f'https://t.me/{YOUR_USERNAME.replace("@", "")}'))
    bot.reply_to(message, "Click to contact Owner:", reply_markup=markup)


def _logic_subscriptions_panel(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    bot.reply_to(message, "💳 Subscription Management",
                 reply_markup=create_subscription_menu())


def _logic_statistics(message):
    user_id = message.from_user.id
    if user_id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin permissions required.")
        return
    total_users = len(active_users)
    total_files = sum(len(f) for f in user_files.values())
    running = 0
    my_running = 0
    for sk, info in list(bot_scripts.items()):
        try:
            s_owner = int(sk.split('_', 1)[0])
        except Exception:
            continue
        if is_bot_running(s_owner, info['file_id']):
            running += 1
            if s_owner == user_id:
                my_running += 1
    bot.reply_to(message,
                 f"📊 Bot Statistics:\n\n"
                 f"👥 Total Users: {total_users}\n"
                 f"📂 Total File Records: {total_files}\n"
                 f"🟢 Total Active Bots: {running}\n"
                 f"⏳ Uptime: {get_uptime_str()}\n"
                 f"🔒 Bot Status: {'🔴 Locked' if bot_locked else '🟢 Unlocked'}\n"
                 f"🤖 Your Running Bots: {my_running}\n"
                 f"🛡️ Total Admins: {len(admin_ids)}")


def _logic_broadcast_init(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    msg = bot.reply_to(message, "📢 Send message to broadcast.\n/cancel to abort.")
    bot.register_next_step_handler(msg, process_broadcast_message)


def _logic_toggle_lock_bot(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    global bot_locked
    bot_locked = not bot_locked
    bot.reply_to(message, f"🔒 Bot {'locked' if bot_locked else 'unlocked'}.")


def _logic_admin_panel(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    bot.reply_to(message, "👑 Admin Panel", reply_markup=create_admin_panel())


def _logic_run_all_scripts(message_or_call):
    """🔧 FIX #2: run deps+start in worker threads so we don't block polling."""
    if isinstance(message_or_call, telebot.types.Message):
        admin_user_id = message_or_call.from_user.id
        reply_func = lambda text, **kw: bot.reply_to(message_or_call, text, **kw)
        admin_msg = message_or_call
    elif isinstance(message_or_call, telebot.types.CallbackQuery):
        admin_user_id = message_or_call.from_user.id
        bot.answer_callback_query(message_or_call.id)
        reply_func = lambda text, **kw: bot.send_message(message_or_call.message.chat.id, text, **kw)
        admin_msg = message_or_call.message
    else:
        return

    if admin_user_id not in admin_ids:
        reply_func("⚠️ Admin required.")
        return

    reply_func("⏳ Starting all user scripts (with dependency check)...")
    started = 0
    users_processed = 0
    skipped = 0
    snapshot = {uid: list(files) for uid, files in user_files.items()}

    def _start_one(tid, fid, fname, ftype, folder, fpath):
        nonlocal started, skipped
        try:
            if AUTO_INSTALL_DEPS:
                install_dependencies_if_needed(tid, fid, admin_msg.chat.id)
            if ftype == 'py':
                run_script(fpath, tid, folder, fname, fid, admin_msg)
            else:
                run_js_script(fpath, tid, folder, fname, fid, admin_msg)
            started += 1
        except Exception:
            skipped += 1

    threads = []
    for tid, files in snapshot.items():
        if not files:
            continue
        users_processed += 1
        for f in files:
            fid, fname, ftype = f['file_id'], f['file_name'], f['file_type']
            if ftype not in ('py', 'js'):
                continue
            if is_bot_running(tid, fid):
                continue
            folder = get_upload_folder(tid, fid)
            fpath = os.path.join(folder, fname)
            if not os.path.exists(fpath):
                skipped += 1
                continue
            t = threading.Thread(target=_start_one, args=(tid, fid, fname, ftype, folder, fpath), daemon=True)
            t.start()
            threads.append(t)
            time.sleep(0.4)

    # wait a bit for the report
    deadline = time.time() + 30
    for t in threads:
        remain = max(0, deadline - time.time())
        t.join(timeout=remain)

    reply_func(f"✅ Done:\n▶️ Started: {started}\n👥 Users: {users_processed}\n⚠️ Skipped: {skipped}")

# =============================================================================
# ⚡ POWER PACK  (guard, security scan, redeem codes, watchdog, admin tools)
# NOTE: this block is registered BEFORE all other handlers on purpose, so the
#       guard (ban / maintenance / rate-limit) always runs first.
# =============================================================================
def _h(x):
    return _html.escape(str(x))


def _pdb(sql, args=(), fetch='none'):
    """Small thread-safe SQLite helper used by the Power Pack."""
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        try:
            c = conn.cursor()
            c.execute(sql, args)
            if fetch == 'all':
                res = c.fetchall()
            elif fetch == 'one':
                res = c.fetchone()
            else:
                res = c.rowcount
            conn.commit()
            return res
        finally:
            conn.close()


def init_power_db():
    try:
        _pdb('''CREATE TABLE IF NOT EXISTS redeem_codes (
                    code TEXT PRIMARY KEY, days INTEGER, created_by INTEGER,
                    created_at TEXT, used_by INTEGER, used_at TEXT)''')
        _pdb('''CREATE TABLE IF NOT EXISTS temp_bans (
                    user_id INTEGER PRIMARY KEY, until TEXT, reason TEXT)''')
        logger.info("⚡ Power Pack tables ready.")
    except Exception as e:
        logger.error(f"init_power_db: {e}", exc_info=True)


class _UserMsg:
    """Minimal message-like object so background jobs can reply to a user."""
    def __init__(self, uid):
        self.chat = type('Chat', (), {'id': uid})()
        self.from_user = type('User', (), {'id': uid})()
        self.message_id = 0


def _safe_send(chat_id, text, **kw):
    kw.setdefault('parse_mode', 'HTML')
    try:
        return bot.send_message(chat_id, text, **kw)
    except Exception as e:
        logger.debug(f"_safe_send({chat_id}): {e}")
        return None


def _alert_admins(text):
    for aid in list(admin_ids):
        _safe_send(aid, text)


def _skip_pending_once():
    v = _SKIP_PENDING_FLAG[0]
    _SKIP_PENDING_FLAG[0] = False
    return v


_SKIP_PENDING_FLAG = [True]


def _descendant_pids(pids):
    """All descendants of the given PIDs (so children of hosted scripts are never 'zombies')."""
    found = set()
    try:
        for pid in list(pids):
            try:
                for ch in psutil.Process(pid).children(recursive=True):
                    found.add(ch.pid)
            except Exception:
                pass
    except Exception:
        pass
    if not found:
        try:
            pm = _read_proc_parent_map()
            frontier = set(pids)
            while frontier:
                kids = {c for c, p in pm.items() if p in frontier and c not in found}
                if not kids:
                    break
                found |= kids
                frontier = kids
        except Exception:
            pass
    return found


def _proc_tree_rss_mb(info):
    try:
        p = psutil.Process(info['process'].pid)
        total = p.memory_info().rss
        for ch in p.children(recursive=True):
            try:
                total += ch.memory_info().rss
            except Exception:
                pass
        return total / (1024 * 1024)
    except Exception:
        return 0.0


def _user_running_keys(uid):
    keys = []
    for sk, info in list(bot_scripts.items()):
        if info.get('script_owner_id') == uid:
            keys.append(sk)
    return keys


def _stop_script_key(sk, reason_flag=True):
    info = bot_scripts.get(sk)
    if not info:
        return False
    if reason_flag:
        with SCRIPTS_LOCK:
            MANUALLY_STOPPED.add(sk)
    try:
        kill_process_tree(info)
    except Exception as e:
        logger.error(f"_stop_script_key kill: {e}")
    lf = info.get('log_file')
    try:
        if lf is not None and not lf.closed:
            lf.close()
    except Exception:
        pass
    bot_scripts.pop(sk, None)
    USED_PORTS.pop(sk, None)
    return True


# ---------------------------------------------------------------------------
# 🛡️ Security scan (heuristic — blocks obvious attacks on the host)
# ---------------------------------------------------------------------------
_SCAN_PATTERNS = [
    (re.compile(r'bot_data\.db', re.I), 'access to host database'),
    (re.compile(r'HOST_BOT_TOKEN|HOST_OWNER_ID|HOST_ADMIN_ID'), 'access to host credentials'),
    (re.compile(r'hosting_bot\.log', re.I), 'access to host logs'),
    (re.compile(r'pre_restore_backup', re.I), 'access to host backups'),
    (re.compile(r'upload_bots[\\/]', re.I), "access to other users' files"),
    (re.compile(r'stratum\+tcp|xmrig|minerd|cryptonight', re.I), 'crypto miner'),
    (re.compile(r':\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:'), 'fork bomb'),
    (re.compile(r'rm\s+-rf\s+/(\s|$|\*)'), 'destructive command'),
    (re.compile(r'/proc/\d+/(environ|mem)', re.I), 'process memory inspection'),
]
_SCAN_EXTS = ('.py', '.js', '.sh', '.bash')


def security_scan_bytes(name, content):
    if not SECURITY_SCAN_ENABLED:
        return None
    if not str(name).lower().endswith(_SCAN_EXTS):
        return None
    try:
        text = content[:2 * 1024 * 1024].decode('utf-8', errors='ignore')
    except Exception:
        return None
    for rx, reason in _SCAN_PATTERNS:
        if rx.search(text):
            return f"{reason} (in {name})"
    return None


def security_scan_dir(folder):
    if not SECURITY_SCAN_ENABLED:
        return None
    seen = 0
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in ('node_modules', '.git', '__pycache__', 'venv', '.venv')]
        for fn in files:
            if not fn.lower().endswith(_SCAN_EXTS):
                continue
            seen += 1
            if seen > 500:
                return None
            fp = os.path.join(root, fn)
            try:
                if os.path.islink(fp):
                    continue
                with open(fp, 'rb') as fh:
                    data = fh.read(2 * 1024 * 1024)
            except Exception:
                continue
            res = security_scan_bytes(fn, data)
            if res:
                return res
    return None


# ---------------------------------------------------------------------------
# 🚦 Guard: ban / maintenance / rate-limit (runs before every other handler)
# ---------------------------------------------------------------------------
_RL_HITS = {}
_RL_CB_HITS = {}
_RL_WARNED = {}
_ALL_CONTENT_TYPES = ['text', 'document', 'photo', 'video', 'audio', 'voice', 'sticker',
                      'animation', 'video_note', 'contact', 'location', 'poll']


def _rate_hit(store, uid, limit):
    if limit <= 0:
        return False
    now = time.time()
    dq = store.setdefault(uid, collections.deque())
    while dq and now - dq[0] > RATE_LIMIT_WINDOW:
        dq.popleft()
    dq.append(now)
    return len(dq) > limit


def _warn_gate(uid, kind, every=30):
    now = time.time()
    key = (uid, kind)
    if now - _RL_WARNED.get(key, 0) >= every:
        _RL_WARNED[key] = now
        return True
    return False


def _guard_reason(uid, store, limit):
    if uid in admin_ids:
        return None
    if uid in banned_users:
        return 'banned'
    if maintenance_mode:
        return 'maintenance'
    if _rate_hit(store, uid, limit):
        return 'rate'
    return None


def _guard_msg_filter(m):
    try:
        uid = m.from_user.id
    except Exception:
        return False
    reason = _guard_reason(uid, _RL_HITS, RATE_LIMIT_MSGS)
    m._guard_reason = reason
    return reason is not None


@bot.message_handler(func=_guard_msg_filter, content_types=_ALL_CONTENT_TYPES)
def _guard_message(m):
    reason = getattr(m, '_guard_reason', None)
    uid = m.from_user.id
    try:
        if reason == 'banned':
            if _warn_gate(uid, 'ban', 60):
                bot.send_message(m.chat.id, "🚫 You are banned from using this bot.")
        elif reason == 'maintenance':
            if _warn_gate(uid, 'maint', 60):
                bot.send_message(m.chat.id, MAINTENANCE_MSG)
        elif reason == 'rate':
            if _warn_gate(uid, 'rate', 10):
                bot.send_message(m.chat.id, "⏳ Slow down! Too many requests — wait a few seconds.")
    except Exception:
        pass


def _guard_cb_filter(c):
    try:
        uid = c.from_user.id
    except Exception:
        return False
    reason = _guard_reason(uid, _RL_CB_HITS, RATE_LIMIT_MSGS * 2 if RATE_LIMIT_MSGS > 0 else 0)
    c._guard_reason = reason
    return reason is not None


@bot.callback_query_handler(func=_guard_cb_filter)
def _guard_callback(c):
    reason = getattr(c, '_guard_reason', None)
    txt = {'banned': "🚫 You are banned.", 'maintenance': MAINTENANCE_MSG,
           'rate': "⏳ Too fast — slow down."}.get(reason, "⚠️ Blocked.")
    try:
        bot.answer_callback_query(c.id, txt, show_alert=(reason != 'rate'))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 👤 User commands
# ---------------------------------------------------------------------------
USER_COMMANDS_HELP = (
    "🤖 <b>Commands</b>\n\n"
    "/start — main menu\n"
    "/status — your plan, files &amp; usage\n"
    "/myfiles — list your files\n"
    "/stopall — stop all your running scripts\n"
    "/redeem <code>CODE</code> — activate a premium code\n"
    "/mute · /unmute — crash notifications\n"
    "/id — your ID &amp; status\n"
    "/ping — latency\n"
    "/cancel — cancel current action"
)

ADMIN_COMMANDS_HELP = (
    "\n\n🛡️ <b>Admin</b>\n"
    "/gencode <code>days [count]</code> — create premium codes\n"
    "/codes — unused codes\n"
    "/userinfo <code>id</code> — full user report\n"
    "/extend <code>id days</code> — add premium days\n"
    "/tempban <code>id hours [reason]</code> — temporary ban\n"
    "/say <code>id text</code> — message a user\n"
    "/health — server &amp; bot health\n"
    "/gc <code>[confirm]</code> — clean orphan folders\n"
    "/backup · /restore — backups"
)


@bot.message_handler(commands=['commands'])
def cmd_commands(m):
    txt = USER_COMMANDS_HELP
    if m.from_user.id in admin_ids:
        txt += ADMIN_COMMANDS_HELP
    bot.reply_to(m, txt, parse_mode='HTML')


@bot.message_handler(commands=['status', 'me'])
def cmd_status(m):
    uid = m.from_user.id
    files = [f for f in user_files.get(uid, []) if f['file_type'] in ('py', 'js')]
    running = [f for f in files if is_bot_running(uid, f['file_id'])]
    limit = get_user_file_limit(uid)
    limit_s = '∞' if limit == float('inf') else str(limit)
    now = datetime.now()
    sub = user_subscriptions.get(uid)
    plan_line = ""
    if sub and sub.get('expiry') and sub['expiry'] > now:
        left = sub['expiry'] - now
        plan_line = f"\n⏳ Premium left: <b>{left.days}d {left.seconds // 3600}h</b>"
    mem = 0.0
    for sk in _user_running_keys(uid):
        info = bot_scripts.get(sk)
        if info:
            mem += _proc_tree_rss_mb(info)
    mem_line = f"\n🧠 Memory in use: <b>{mem:.1f} MB</b>"
    if MAX_SCRIPT_MEMORY_MB > 0 and uid not in admin_ids:
        mem_line += f" (limit {MAX_SCRIPT_MEMORY_MB} MB per script)"
    muted = "🔕 muted" if uid in muted_users else "🔔 on"
    bot.reply_to(
        m,
        f"📊 <b>Your status</b>\n\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"🔰 Plan: <b>{_h(get_user_status_str(uid))}</b>{plan_line}\n"
        f"📁 Scripts: <b>{len(files)}/{limit_s}</b>\n"
        f"🟢 Running: <b>{len(running)}</b>{mem_line}\n"
        f"🔔 Crash alerts: {muted}\n"
        f"⏱️ Bot uptime: {_h(get_uptime_str())}",
        parse_mode='HTML')


@bot.message_handler(commands=['stopall'])
def cmd_stopall(m):
    uid = m.from_user.id
    n = 0
    for sk in _user_running_keys(uid):
        if _stop_script_key(sk):
            n += 1
    bot.reply_to(m, f"🛑 Stopped <b>{n}</b> running script(s)." if n else "ℹ️ You have no running scripts.",
                 parse_mode='HTML')


_REDEEM_FAILS = {}


@bot.message_handler(commands=['redeem'])
def cmd_redeem(m):
    uid = m.from_user.id
    parts = (m.text or '').split()
    if len(parts) < 2:
        bot.reply_to(m, "Usage: /redeem <code>DBD-XXXX-XXXX</code>", parse_mode='HTML')
        return
    now = time.time()
    fails = [t for t in _REDEEM_FAILS.get(uid, []) if now - t < 3600]
    _REDEEM_FAILS[uid] = fails
    if len(fails) >= 5:
        bot.reply_to(m, "⛔ Too many invalid attempts. Try again in an hour.")
        return
    code = parts[1].strip().upper()
    row = _pdb('SELECT days, used_by FROM redeem_codes WHERE code = ?', (code,), fetch='one')
    if not row or row[1] is not None:
        fails.append(now)
        bot.reply_to(m, "❌ Invalid or already used code.")
        return
    days = int(row[0])
    claimed = _pdb('UPDATE redeem_codes SET used_by = ?, used_at = ? WHERE code = ? AND used_by IS NULL',
                   (uid, datetime.now().isoformat(), code))
    if not claimed:
        bot.reply_to(m, "❌ Invalid or already used code.")
        return
    cur = user_subscriptions.get(uid, {}).get('expiry')
    base = cur if cur and cur > datetime.now() else datetime.now()
    new_exp = base + timedelta(days=days)
    save_subscription(uid, new_exp)
    bot.reply_to(m, f"🎉 <b>Premium activated!</b>\n+{days} days\n📅 Expires: <code>{new_exp:%Y-%m-%d %H:%M}</code>",
                 parse_mode='HTML')
    _safe_send(OWNER_ID, f"🎟️ Code <code>{_h(code)}</code> redeemed by <code>{uid}</code> (+{days}d)")


# ---------------------------------------------------------------------------
# 🛡️ Admin commands
# ---------------------------------------------------------------------------
def _admin_only(m):
    if m.from_user.id not in admin_ids:
        bot.reply_to(m, "⛔ Admins only.")
        return False
    return True


@bot.message_handler(commands=['gencode'])
def cmd_gencode(m):
    if not _admin_only(m):
        return
    parts = (m.text or '').split()
    try:
        days = int(parts[1])
        count = int(parts[2]) if len(parts) > 2 else 1
        if days < 1 or days > 3650 or count < 1 or count > 20:
            raise ValueError
    except Exception:
        bot.reply_to(m, "Usage: /gencode <code>days [count 1-20]</code>", parse_mode='HTML')
        return
    alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    codes = []
    for _ in range(count):
        code = 'DBD-' + ''.join(secrets.choice(alphabet) for _ in range(4)) + '-' + \
               ''.join(secrets.choice(alphabet) for _ in range(4))
        _pdb('INSERT OR IGNORE INTO redeem_codes (code, days, created_by, created_at) VALUES (?, ?, ?, ?)',
             (code, days, m.from_user.id, datetime.now().isoformat()))
        codes.append(code)
    body = "\n".join(f"<code>{c}</code>" for c in codes)
    bot.reply_to(m, f"🎟️ <b>{count} code(s) — {days} days each</b>\n\n{body}", parse_mode='HTML')


@bot.message_handler(commands=['codes'])
def cmd_codes(m):
    if not _admin_only(m):
        return
    rows = _pdb('SELECT code, days FROM redeem_codes WHERE used_by IS NULL ORDER BY created_at DESC LIMIT 40',
                fetch='all')
    if not rows:
        bot.reply_to(m, "ℹ️ No unused codes.")
        return
    body = "\n".join(f"<code>{c}</code> — {d}d" for c, d in rows)
    bot.reply_to(m, f"🎟️ <b>Unused codes ({len(rows)})</b>\n\n{body}", parse_mode='HTML')


@bot.message_handler(commands=['userinfo'])
def cmd_userinfo(m):
    if not _admin_only(m):
        return
    parts = (m.text or '').split()
    try:
        uid = int(parts[1])
    except Exception:
        bot.reply_to(m, "Usage: /userinfo <code>user_id</code>", parse_mode='HTML')
        return
    files = user_files.get(uid, [])
    limit = get_user_file_limit(uid)
    limit_s = '∞' if limit == float('inf') else str(limit)
    sub = user_subscriptions.get(uid, {}).get('expiry')
    lines = [
        f"👤 <b>User</b> <code>{uid}</code>",
        f"🔰 {_h(get_user_status_str(uid))}",
        f"📅 Premium until: {sub:%Y-%m-%d %H:%M}" if sub else "📅 Premium: none",
        f"📁 Files: {len(files)} (limit {limit_s})",
        f"🚫 Banned: {'yes' if uid in banned_users else 'no'} | 🔕 Muted: {'yes' if uid in muted_users else 'no'}",
        f"👁️ Known user: {'yes' if uid in active_users else 'no'}",
    ]
    for f in files[:15]:
        st = '🟢' if is_bot_running(uid, f['file_id']) else '🔴'
        lines.append(f"{st} <code>{_h(f['file_name'])}</code> · <code>{f['file_id']}</code>")
    if len(files) > 15:
        lines.append(f"… +{len(files) - 15} more")
    bot.reply_to(m, "\n".join(lines), parse_mode='HTML')


@bot.message_handler(commands=['extend'])
def cmd_extend(m):
    if not _admin_only(m):
        return
    parts = (m.text or '').split()
    try:
        uid, days = int(parts[1]), int(parts[2])
        if days == 0 or abs(days) > 3650:
            raise ValueError
    except Exception:
        bot.reply_to(m, "Usage: /extend <code>user_id days</code>", parse_mode='HTML')
        return
    cur = user_subscriptions.get(uid, {}).get('expiry')
    base = cur if cur and cur > datetime.now() else datetime.now()
    new_exp = base + timedelta(days=days)
    if new_exp <= datetime.now():
        remove_subscription_db(uid)
        bot.reply_to(m, f"✅ Premium removed for <code>{uid}</code>.", parse_mode='HTML')
        return
    save_subscription(uid, new_exp)
    bot.reply_to(m, f"✅ <code>{uid}</code> premium until <code>{new_exp:%Y-%m-%d %H:%M}</code>", parse_mode='HTML')
    _safe_send(uid, f"⭐ Your premium was extended by <b>{days}</b> day(s)!\n📅 Until: <code>{new_exp:%Y-%m-%d %H:%M}</code>")


@bot.message_handler(commands=['tempban'])
def cmd_tempban(m):
    if not _admin_only(m):
        return
    parts = (m.text or '').split(maxsplit=3)
    try:
        uid, hours = int(parts[1]), float(parts[2])
        if hours <= 0 or hours > 24 * 365:
            raise ValueError
    except Exception:
        bot.reply_to(m, "Usage: /tempban <code>user_id hours [reason]</code>", parse_mode='HTML')
        return
    if uid in admin_ids:
        bot.reply_to(m, "⛔ Cannot ban an admin.")
        return
    reason = parts[3] if len(parts) > 3 else 'temporary ban'
    until = datetime.now() + timedelta(hours=hours)
    ban_user_db(uid, f"{reason} (until {until:%Y-%m-%d %H:%M})")
    _pdb('INSERT OR REPLACE INTO temp_bans (user_id, until, reason) VALUES (?, ?, ?)',
         (uid, until.isoformat(), reason))
    killed = kill_all_user_bots(uid)
    bot.reply_to(m, f"⏳ <code>{uid}</code> banned for {hours:g}h (stopped {killed} script(s)).", parse_mode='HTML')
    _safe_send(uid, f"🚫 You are temporarily banned for {hours:g}h.\nReason: {_h(reason)}")


@bot.message_handler(commands=['say'])
def cmd_say(m):
    if not _admin_only(m):
        return
    parts = (m.text or '').split(maxsplit=2)
    try:
        uid = int(parts[1])
        text = parts[2].strip()
        if not text:
            raise ValueError
    except Exception:
        bot.reply_to(m, "Usage: /say <code>user_id message</code>", parse_mode='HTML')
        return
    ok = _safe_send(uid, f"📩 <b>Message from admin</b>\n\n{_h(text)}")
    bot.reply_to(m, "✅ Sent." if ok else "❌ Could not deliver (user blocked the bot?).")


def _fmt_bytes(n):
    n = float(n)
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or unit == 'TB':
            return f"{n:.1f} {unit}" if unit != 'B' else f"{int(n)} B"
        n /= 1024


def _dir_size(path):
    total = 0
    for root, _d, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return total


@bot.message_handler(commands=['health'])
def cmd_health(m):
    if not _admin_only(m):
        return
    try:
        cpu = psutil.cpu_percent(interval=0.3)
    except Exception:
        cpu = -1
    try:
        vm = psutil.virtual_memory()
        ram = f"{vm.percent:.0f}% of {_fmt_bytes(vm.total)}"
    except Exception:
        ram = "n/a"
    try:
        du = shutil.disk_usage(PERSISTENT_DIR)
        disk = f"{_fmt_bytes(du.used)} / {_fmt_bytes(du.total)}"
    except Exception:
        disk = "n/a"
    try:
        own_rss = _fmt_bytes(psutil.Process(os.getpid()).memory_info().rss)
    except Exception:
        own_rss = "n/a"
    running = sum(1 for sk in list(bot_scripts) if is_bot_running(*sk.split('_', 1)))
    total_files = sum(len(v) for v in user_files.values())
    try:
        db_size = _fmt_bytes(os.path.getsize(DATABASE_PATH))
    except Exception:
        db_size = "n/a"
    bot.reply_to(
        m,
        "🩺 <b>Health</b>\n\n"
        f"🖥️ CPU: {cpu}%\n🧠 RAM: {ram}\n💽 Disk: {disk}\n"
        f"🤖 Bot RSS: {own_rss} | Threads: {threading.active_count()}\n"
        f"🟢 Running scripts: {running}\n📁 Files: {total_files}\n"
        f"👥 Users: {len(active_users)} | 🚫 Banned: {len(banned_users)}\n"
        f"🗄️ DB: {db_size}\n⏱️ Uptime: {_h(get_uptime_str())}\n"
        f"🛡️ Scan: {'ON' if SECURITY_SCAN_ENABLED else 'OFF'} | "
        f"🧠 Mem limit: {MAX_SCRIPT_MEMORY_MB or 'off'} MB | "
        f"🚦 Rate: {RATE_LIMIT_MSGS}/{RATE_LIMIT_WINDOW}s",
        parse_mode='HTML')


@bot.message_handler(commands=['gc'])
def cmd_gc(m):
    if not _admin_only(m):
        return
    do_it = 'confirm' in (m.text or '').lower().split()
    orphans, freed = [], 0
    try:
        for uname in os.listdir(UPLOAD_BOTS_DIR):
            udir = os.path.join(UPLOAD_BOTS_DIR, uname)
            if not os.path.isdir(udir):
                continue
            try:
                uid = int(uname)
            except ValueError:
                continue
            known = {f['file_id'] for f in user_files.get(uid, [])}
            for fid in os.listdir(udir):
                fdir = os.path.join(udir, fid)
                if not os.path.isdir(fdir) or fid in known:
                    continue
                if f"{uid}_{fid}" in bot_scripts:
                    continue
                size = _dir_size(fdir)
                orphans.append((fdir, size))
                freed += size
                if do_it:
                    shutil.rmtree(fdir, ignore_errors=True)
    except Exception as e:
        bot.reply_to(m, f"❌ GC error: {_h(e)}")
        return
    if not orphans:
        bot.reply_to(m, "✨ Nothing to clean.")
    elif do_it:
        bot.reply_to(m, f"🧹 Removed <b>{len(orphans)}</b> orphan folder(s), freed <b>{_fmt_bytes(freed)}</b>.",
                     parse_mode='HTML')
    else:
        bot.reply_to(m, f"🧹 Found <b>{len(orphans)}</b> orphan folder(s) ({_fmt_bytes(freed)}).\n"
                        f"Run <code>/gc confirm</code> to delete them.", parse_mode='HTML')


# ---------------------------------------------------------------------------
# 🕒 Background jobs: memory watchdog, temp-ban expiry, subscription notices,
#                     daily admin report
# ---------------------------------------------------------------------------
_SUB_NOTIFIED = set()


def _watchdog_memory():
    if MAX_SCRIPT_MEMORY_MB <= 0:
        return
    for sk, info in list(bot_scripts.items()):
        owner = info.get('script_owner_id')
        if owner in admin_ids:
            continue
        mb = _proc_tree_rss_mb(info)
        if mb > MAX_SCRIPT_MEMORY_MB:
            fname = info.get('file_name', sk)
            logger.warning(f"Watchdog: {sk} used {mb:.0f} MB > {MAX_SCRIPT_MEMORY_MB} MB — stopping.")
            _stop_script_key(sk)
            _safe_send(info.get('chat_id') or owner,
                       f"🛑 <b>{_h(fname)}</b> was stopped: memory <b>{mb:.0f} MB</b> exceeded the "
                       f"<b>{MAX_SCRIPT_MEMORY_MB} MB</b> limit.\nFix the leak and start it again.")
            _alert_admins(f"⚠️ Watchdog stopped <code>{_h(fname)}</code> of <code>{owner}</code> "
                          f"({mb:.0f} MB).")


def _expire_tempbans():
    rows = _pdb('SELECT user_id, until FROM temp_bans', fetch='all') or []
    for uid, until in rows:
        try:
            end = datetime.fromisoformat(until)
        except Exception:
            end = datetime.min
        if end <= datetime.now():
            unban_user_db(uid)
            banned_users.discard(uid)
            _pdb('DELETE FROM temp_bans WHERE user_id = ?', (uid,))
            _safe_send(uid, "✅ Your temporary ban has ended. Welcome back!")


def _sub_notices():
    now = datetime.now()
    for uid, sub in list(user_subscriptions.items()):
        exp = sub.get('expiry')
        if not exp:
            continue
        if exp <= now:
            remove_subscription_db(uid)
            user_subscriptions.pop(uid, None)
            _safe_send(uid, f"⌛ Your premium has expired. Contact {_h(YOUR_USERNAME)} to renew "
                            f"or use /redeem with a code.")
        elif exp - now <= timedelta(hours=24) and (uid, exp.isoformat()) not in _SUB_NOTIFIED:
            _SUB_NOTIFIED.add((uid, exp.isoformat()))
            _safe_send(uid, f"⏰ Your premium expires in less than 24 hours "
                            f"(<code>{exp:%Y-%m-%d %H:%M}</code>). Renew via {_h(YOUR_USERNAME)}.")


def _send_daily_report():
    running = len(bot_scripts)
    total_files = sum(len(v) for v in user_files.values())
    subs = sum(1 for s in user_subscriptions.values() if s.get('expiry', datetime.min) > datetime.now())
    try:
        du = shutil.disk_usage(PERSISTENT_DIR)
        disk = f"{_fmt_bytes(du.used)} / {_fmt_bytes(du.total)}"
    except Exception:
        disk = "n/a"
    _safe_send(OWNER_ID,
               "📰 <b>Daily report</b>\n\n"
               f"👥 Users: {len(active_users)}\n⭐ Premium: {subs}\n📁 Files: {total_files}\n"
               f"🟢 Running now: {running}\n🚫 Banned: {len(banned_users)}\n💽 Disk: {disk}\n"
               f"⏱️ Uptime: {_h(get_uptime_str())}")


def _power_loop():
    last_slow = 0.0
    last_report = time.time()
    while not _polling_stop.is_set():
        _polling_stop.wait(max(5, WATCHDOG_INTERVAL))
        if _polling_stop.is_set():
            break
        try:
            _watchdog_memory()
        except Exception as e:
            logger.error(f"watchdog: {e}", exc_info=True)
        now = time.time()
        if now - last_slow >= 60:
            last_slow = now
            try:
                _expire_tempbans()
                _sub_notices()
            except Exception as e:
                logger.error(f"power slow tasks: {e}", exc_info=True)
        if ADMIN_DAILY_REPORT and now - last_report >= 86400:
            last_report = now
            try:
                _send_daily_report()
            except Exception as e:
                logger.error(f"daily report: {e}")


_power_thread = None


def start_power_threads():
    global _power_thread
    if _power_thread is not None and _power_thread.is_alive():
        return
    _power_thread = threading.Thread(target=_power_loop, name="PowerPack", daemon=True)
    _power_thread.start()
    logger.info("⚡ Power Pack background jobs started.")


def set_bot_commands():
    try:
        base = [
            types.BotCommand('start', 'Main menu'),
            types.BotCommand('status', 'Your plan, files and usage'),
            types.BotCommand('myfiles', 'List your files'),
            types.BotCommand('stopall', 'Stop all your scripts'),
            types.BotCommand('redeem', 'Activate a premium code'),
            types.BotCommand('commands', 'All commands'),
            types.BotCommand('ping', 'Latency'),
            types.BotCommand('id', 'Your ID'),
        ]
        bot.set_my_commands(base)
        admin_extra = base + [
            types.BotCommand('health', 'Server health'),
            types.BotCommand('gencode', 'Create premium codes'),
            types.BotCommand('codes', 'Unused codes'),
            types.BotCommand('userinfo', 'User report'),
            types.BotCommand('extend', 'Extend premium'),
            types.BotCommand('tempban', 'Temporary ban'),
            types.BotCommand('say', 'Message a user'),
            types.BotCommand('gc', 'Clean orphan folders'),
            types.BotCommand('backup', 'Create backup'),
        ]
        for aid in list(admin_ids):
            try:
                bot.set_my_commands(admin_extra, scope=types.BotCommandScopeChat(aid))
            except Exception:
                pass
    except Exception as e:
        logger.warning(f"set_my_commands: {e}")


# =============================================================================
# COMMAND HANDLERS
# =============================================================================
BUTTON_TEXT_TO_LOGIC = {
    "📢 Updates Channel": _logic_updates_channel,
    "📤 Upload File": _logic_upload_file,
    "📂 Check Files": _logic_check_files,
    "⚡ Bot Speed": _logic_bot_speed,
    "📞 Contact Owner": _logic_contact_owner,
    "📊 Statistics": _logic_statistics,
    "💳 Subscriptions": _logic_subscriptions_panel,
    "📢 Broadcast": _logic_broadcast_init,
    "🔒 Lock Bot": _logic_toggle_lock_bot,
    "🟢 Running All Code": _logic_run_all_scripts,
    "👑 Admin Panel": _logic_admin_panel,
}


@bot.message_handler(commands=['start', 'help'])
def command_send_welcome(message):
    _logic_send_welcome(message)


@bot.message_handler(func=lambda m: m.text in BUTTON_TEXT_TO_LOGIC)
def handle_button_text(message):
    fn = BUTTON_TEXT_TO_LOGIC.get(message.text)
    if fn:
        fn(message)


@bot.message_handler(commands=['ping'])
def ping(message):
    start = time.time()
    msg = bot.reply_to(message, "Pong!")
    latency = round((time.time() - start) * 1000, 2)
    bot.edit_message_text(f"Pong! Latency: {latency} ms", message.chat.id, msg.message_id)


@bot.message_handler(commands=['id'])
def my_id_command(message):
    uid = message.from_user.id
    status = get_user_status_str(uid)
    bot.reply_to(message,
                 f"🆔 Your ID: `{uid}`\n🔰 Status: {status}",
                 parse_mode='Markdown')


@bot.message_handler(commands=['backup'])
def backup_command(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    wait_msg = bot.reply_to(message, "⏳ Creating backup...")
    try:
        zip_path = _create_backup_zip()
        _cleanup_old_backups()
        size_mb = os.path.getsize(zip_path) / (1024 * 1024)
        if size_mb > 45:
            bot.edit_message_text(
                f"⚠️ Backup too large ({size_mb:.1f} MB)\n📁 `{zip_path}`",
                message.chat.id, wait_msg.message_id, parse_mode='Markdown')
            return
        bot.edit_message_text(f"✅ Backup ({size_mb:.2f} MB)\n📤 Sending...",
                              message.chat.id, wait_msg.message_id, parse_mode='Markdown')
        caption = (
            f"✅ Manual Backup\n\n"
            f"📅 `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
            f"👥 Users: `{len(active_users)}`\n"
            f"📁 Files: `{sum(len(f) for f in user_files.values())}`\n"
            f"📦 Size: `{size_mb:.2f} MB`"
        )
        with open(zip_path, 'rb') as f:
            bot.send_document(message.chat.id, f,
                              visible_file_name=os.path.basename(zip_path),
                              caption=caption, parse_mode='Markdown')
        bot.delete_message(message.chat.id, wait_msg.message_id)
    except Exception as e:
        logger.error(f"backup cmd: {e}", exc_info=True)
        bot.edit_message_text(f"❌ {e}", message.chat.id, wait_msg.message_id, parse_mode='Markdown')


@bot.message_handler(commands=['restore'])
def restore_command(message):
    user_id = message.from_user.id
    if user_id not in admin_ids:
        bot.reply_to(message, "⚠️ Admin required.")
        return
    RESTORE_STATE[user_id] = {"stage": "waiting_file"}
    bot.reply_to(message,
                 "♻️ Restore System\n\n"
                 "📤 Send your backup file:\n"
                 "• `.zip` → Full restore (DB + files)\n"
                 "• `.db` → Only database\n\n"
                 "⚠️ Safety backup is taken before restore.\n"
                 "❌ /cancel — to abort",
                 parse_mode='Markdown')


@bot.message_handler(commands=['cancel'])
def cancel_command(message):
    uid = message.from_user.id
    cancelled = False
    for s in (RESTORE_STATE, ENV_EDIT_STATE, RENAME_STATE, ADMIN_VIEW_STATE, UPDATE_STATE):
        if uid in s:
            del s[uid]
            cancelled = True
    bot.reply_to(message, "✅ Cancelled." if cancelled else "ℹ️ Nothing running.")


@bot.message_handler(commands=['myfiles'])
def myfiles_command(message):
    uid = message.from_user.id
    files = user_files.get(uid, [])
    if not files:
        bot.reply_to(message, "📂 You have no files uploaded yet.")
        return
    limit = get_user_file_limit(uid)
    limit_str = str(limit) if limit != float('inf') else "Unlimited"
    scripts = [f for f in files if f['file_type'] in ('py', 'js')]
    configs = [f for f in files if f['file_type'] not in ('py', 'js')]
    running = sum(1 for f in scripts if is_bot_running(uid, f['file_id']))
    lines = [
        f"📂 Your Files — {len(scripts)}/{limit_str} scripts\n",
        f"🟢 Running: {running} | 🔴 Stopped: {len(scripts) - running}",
        f"📄 Config files: {len(configs)}\n",
    ]
    for f in sorted(files, key=lambda x: x['file_name'].lower()):
        ftype = f['file_type']
        if ftype in ('py', 'js'):
            st = "🟢" if is_bot_running(uid, f['file_id']) else "🔴"
            lines.append(f"{st} `{f['file_name']}` · `{f['file_id'][:6]}` ({ftype})")
        else:
            lines.append(f"📄 `{f['file_name']}` · `{f['file_id'][:6]}` ({ftype})")
    bot.reply_to(message, "\n".join(lines), parse_mode='Markdown')


@bot.message_handler(commands=['mute'])
def mute_command(message):
    uid = message.from_user.id
    if uid in muted_users:
        bot.reply_to(message, "🔕 Already muted. Use /unmute to re-enable notifications.")
        return
    mute_user_db(uid)
    bot.reply_to(message, "🔕 Crash notifications muted.\nUse /unmute to turn them back on.", parse_mode='Markdown')


@bot.message_handler(commands=['unmute'])
def unmute_command(message):
    uid = message.from_user.id
    if uid not in muted_users:
        bot.reply_to(message, "🔔 Notifications are already on.")
        return
    unmute_user_db(uid)
    bot.reply_to(message, "🔔 Crash notifications re-enabled.", parse_mode='Markdown')


@bot.message_handler(commands=['setwelcome'])
def setwelcome_command(message):
    uid = message.from_user.id
    if uid != OWNER_ID:
        bot.reply_to(message, "⚠️ Owner only.")
        return
    args = message.text.split(None, 1)
    if len(args) < 2 or not args[1].strip():
        bot.reply_to(message,
                     "✏️ Usage: `/setwelcome Your welcome text here`\n"
                     "Use `/setwelcome clear` to reset to default.",
                     parse_mode='Markdown')
        return
    text = args[1].strip()
    if text.lower() == 'clear':
        CUSTOM_WELCOME_MSG.pop('msg', None)
        save_bot_setting('welcome_msg', '')
        bot.reply_to(message, "✅ Welcome message reset to default.")
    else:
        CUSTOM_WELCOME_MSG['msg'] = text
        save_bot_setting('welcome_msg', text)
        bot.reply_to(message, f"✅ Welcome message set:\n\n{text}")

# =============================================================================
# DOCUMENT HANDLER
# =============================================================================
@bot.message_handler(content_types=['document'])
def handle_file_upload_doc(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    doc = message.document

    if user_id in UPDATE_STATE and UPDATE_STATE[user_id].get('stage') == 'waiting':
        handle_script_update(message, doc)
        return

    if user_id in RESTORE_STATE and RESTORE_STATE[user_id].get('stage') == 'waiting_file':
        _handle_restore_upload(message, doc)
        return
    if user_id in banned_users and user_id not in admin_ids:
        bot.reply_to(message, "🚫 You are banned from using this bot.")
        return
    if maintenance_mode and user_id not in admin_ids:
        bot.reply_to(message, MAINTENANCE_MSG)
        return
    if bot_locked and user_id not in admin_ids:
        bot.reply_to(message, "⚠️ Bot locked.")
        return

    file_name = sanitize_filename(doc.file_name) if doc.file_name else ""
    if not file_name:
        bot.reply_to(message, "⚠️ Invalid file name.")
        return
    category, ext = classify_file(file_name)
    if category == 'unknown':
        bot.reply_to(message, f"⚠️ Unsupported: `{ext}`", parse_mode='Markdown')
        return
    if category == 'script':
        if get_user_file_count(user_id) >= get_user_file_limit(user_id):
            bot.reply_to(message, "⚠️ Script limit reached.")
            return
    if (doc.file_size or 0) > 20 * 1024 * 1024:
        bot.reply_to(message, "⚠️ File > 20 MB.")
        return

    try:
        if FORWARD_UPLOADS_TO_OWNER and user_id != OWNER_ID:
            try:
                bot.forward_message(OWNER_ID, chat_id, message.message_id)
                bot.send_message(OWNER_ID, f"⬆️ From {message.from_user.first_name} (`{user_id}`)",
                                 parse_mode='Markdown')
            except Exception:
                pass

        wait_msg = bot.reply_to(message, f"⏳ Downloading `{file_name}`...")
        tg_file = bot.get_file(doc.file_id)
        content = bot.download_file(tg_file.file_path)
        if SECURITY_SCAN_ENABLED and category == 'script' and user_id not in admin_ids:
            bad = security_scan_bytes(file_name, content)
            if bad:
                logger.warning(f"Security scan blocked {file_name} from {user_id}: {bad}")
                bot.edit_message_text(f"🛑 Blocked by security scan: {bad}", chat_id, wait_msg.message_id)
                _alert_admins(f"🛑 Blocked upload from <code>{user_id}</code>: {_h(bad)}")
                return
        bot.edit_message_text("✅ Downloaded. Processing...", chat_id, wait_msg.message_id)

        if category == 'archive':
            handle_zip_file(content, file_name, message, ext)
        else:
            file_id = _new_file_id()
            folder = get_upload_folder(user_id, file_id)
            fpath = os.path.join(folder, file_name)
            with open(fpath, 'wb') as f:
                f.write(content)
            if category == 'script':
                if ext == '.js':
                    handle_js_file(fpath, user_id, folder, file_name, file_id, message)
                else:
                    handle_py_file(fpath, user_id, folder, file_name, file_id, message)
            elif category == 'config':
                handle_config_file(fpath, user_id, folder, file_name, file_id, message)
    except telebot.apihelper.ApiTelegramException as e:
        if "file is too big" in str(e).lower():
            bot.reply_to(message, "❌ File too large.")
        else:
            bot.reply_to(message, f"❌ Telegram: {str(e)}")
    except Exception as e:
        logger.error(f"doc handler: {e}", exc_info=True)
        bot.reply_to(message, f"❌ {str(e)}")


def _handle_restore_upload(message, doc):
    user_id = message.from_user.id
    if not doc or not doc.file_name:
        bot.reply_to(message, "⚠️ No file name.")
        return
    fname = doc.file_name.lower()
    if not (fname.endswith('.zip') or fname.endswith('.db')):
        bot.reply_to(message, "⚠️ Send `.zip` or `.db` only.")
        return
    if doc.file_size > 45 * 1024 * 1024:
        bot.reply_to(message, "⚠️ File > 45 MB.")
        return

    wait_msg = bot.reply_to(message, f"⏳ Downloading `{doc.file_name}`...")
    try:
        tg_file = bot.get_file(doc.file_id)
        content = bot.download_file(tg_file.file_path)
        bot.edit_message_text("✅ Downloaded. Verifying...",
                              message.chat.id, wait_msg.message_id)

        temp_dir = tempfile.mkdtemp(prefix='restore_upload_')
        fpath = os.path.join(temp_dir, doc.file_name)
        with open(fpath, 'wb') as f:
            f.write(content)

        try:
            if fname.endswith('.zip'):
                ok, msg = _validate_backup_zip(fpath)
                if not ok:
                    bot.edit_message_text(msg, message.chat.id, wait_msg.message_id)
                    RESTORE_STATE.pop(user_id, None)
                    return
                bot.edit_message_text(f"{msg}\n\n♻️ Restoring...",
                                      message.chat.id, wait_msg.message_id)
                ok, result = _restore_from_zip(fpath)
            else:
                ok, result = _restore_db_only(fpath)

            if ok:
                final = (
                    f"✅ *Restore Complete!*\n\n"
                    f"{result}\n\n"
                    f"🔄 *Restart the bot now* to load new data.\n"
                    f"📦 Dependencies will be auto-installed when you start scripts."
                )
            else:
                final = f"❌ *Restore Failed*\n\n{result}"

            bot.edit_message_text(final, message.chat.id, wait_msg.message_id,
                                  parse_mode='Markdown')
            RESTORE_STATE.pop(user_id, None)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    except Exception as e:
        logger.error(f"restore upload: {e}", exc_info=True)
        bot.edit_message_text(f"❌ {e}", message.chat.id, wait_msg.message_id, parse_mode='Markdown')
        RESTORE_STATE.pop(user_id, None)

# =============================================================================
# INDIVIDUAL CALLBACK HANDLERS
# =============================================================================
def clear_log_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        folder = get_upload_folder(owner_id, file_id)
        log_path = os.path.join(folder, f"{os.path.splitext(fi['file_name'])[0]}.log")
        if os.path.exists(log_path):
            try:
                open(log_path, 'w').close()
                bot.answer_callback_query(call.id, "🧹 Log cleared.")
            except Exception as e:
                bot.answer_callback_query(call.id, f"❌ {e}", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "ℹ️ No log file exists.")
    except Exception as e:
        logger.error(f"clear_log: {e}", exc_info=True)


def rename_init_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        RENAME_STATE[call.from_user.id] = {
            'owner_id': owner_id, 'file_id': file_id,
            'old_name': fi['file_name'], 'stage': 'waiting'
        }
        msg = bot.send_message(call.message.chat.id,
                               f"✏️ Rename `{fi['file_name']}`\n\n"
                               f"Send the new filename (e.g. `mybot.py`).\n/cancel to abort.",
                               parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_rename_input)
    except Exception as e:
        logger.error(f"rename_init: {e}", exc_info=True)


def process_rename_input(message):
    uid = message.from_user.id
    state = RENAME_STATE.get(uid)
    if not state or state.get('stage') != 'waiting':
        return
    if message.text and message.text.lower() == '/cancel':
        del RENAME_STATE[uid]
        bot.reply_to(message, "✅ Cancelled.")
        return
    new_name = (message.text or '').strip()
    owner_id = state['owner_id']
    file_id = state['file_id']
    ok, result = rename_file_db(owner_id, file_id, new_name)
    del RENAME_STATE[uid]
    if ok:
        bot.reply_to(message, f"✅ Renamed to `{result}`", parse_mode='Markdown')
    else:
        bot.reply_to(message, f"❌ Rename failed: {result}")


def ban_user_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id,
                           "🚫 Enter User ID to ban:\n`ID reason` (reason optional)\n\n/cancel",
                           parse_mode='Markdown')
    bot.register_next_step_handler(msg, process_ban_user)


def process_ban_user(message):
    if message.from_user.id not in admin_ids:
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        parts = message.text.strip().split(None, 1)
        uid = int(parts[0])
        reason = parts[1] if len(parts) > 1 else ""
        if uid == OWNER_ID or uid in admin_ids:
            bot.reply_to(message, "⚠️ Cannot ban owner or admins.")
            return
        ban_user_db(uid, reason)
        killed = kill_all_user_bots(uid)
        bot.reply_to(message,
                     f"🚫 Banned `{uid}` {' — ' + reason if reason else ''}.\n"
                     f"🛑 Killed {killed} running bot(s).",
                     parse_mode='Markdown')
        try:
            bot.send_message(uid, "🚫 You have been banned from this bot.")
        except Exception:
            pass
    except (ValueError, IndexError):
        msg = bot.send_message(message.chat.id, "⚠️ Invalid. Send `ID` or `ID reason`.\n/cancel",
                               parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_ban_user)


def unban_user_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "✅ Enter User ID to unban:\n/cancel")
    bot.register_next_step_handler(msg, process_unban_user)


def process_unban_user(message):
    if message.from_user.id not in admin_ids:
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        if uid not in banned_users:
            bot.reply_to(message, "ℹ️ Not in ban list.")
            return
        unban_user_db(uid)
        bot.reply_to(message, f"✅ Unbanned `{uid}`.", parse_mode='Markdown')
        try:
            bot.send_message(uid, "✅ You have been unbanned. You can use the bot again.")
        except Exception:
            pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "⚠️ Invalid ID. /cancel")
        bot.register_next_step_handler(msg, process_unban_user)


def banned_list_callback(call):
    bot.answer_callback_query(call.id)
    if not banned_users:
        text = "🚫 Banned Users\n\n✅ No banned users."
    else:
        lines = [f"🚫 Banned Users ({len(banned_users)})\n"]
        for uid in sorted(banned_users)[:50]:
            lines.append(f"• `{uid}`")
        if len(banned_users) > 50:
            lines.append(f"\n...+{len(banned_users)-50}")
        text = "\n".join(lines)
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"banned_list: {e}")


def set_limit_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id,
                           "🔢 Set custom file limit:\nSend `ID limit` (e.g. `12345 10`)\nSend `ID reset` to remove override.\n/cancel",
                           parse_mode='Markdown')
    bot.register_next_step_handler(msg, process_set_limit)


def process_set_limit(message):
    if message.from_user.id not in admin_ids:
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        parts = message.text.strip().split()
        if len(parts) != 2:
            raise ValueError()
        uid = int(parts[0])
        if parts[1].lower() == 'reset':
            remove_custom_limit_db(uid)
            bot.reply_to(message, f"✅ Limit reset for `{uid}` (back to tier default).", parse_mode='Markdown')
            return
        limit = int(parts[1])
        if limit < 0:
            raise ValueError()
        set_custom_limit_db(uid, limit)
        bot.reply_to(message, f"✅ Set limit `{limit}` for `{uid}`.", parse_mode='Markdown')
    except ValueError:
        msg = bot.send_message(message.chat.id,
                               "⚠️ Use `ID limit` or `ID reset`.\n/cancel", parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_set_limit)


def view_user_files_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "👁️ Enter User ID to view their files:\n/cancel")
    bot.register_next_step_handler(msg, process_view_user_files)


def process_view_user_files(message):
    if message.from_user.id not in admin_ids:
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        files = user_files.get(uid, [])
        if not files:
            bot.reply_to(message, f"👁️ User `{uid}` has no files.", parse_mode='Markdown')
            return
        markup = types.InlineKeyboardMarkup(row_width=1)
        for f in sorted(files, key=lambda x: x['file_name'].lower()):
            fid, fname, ftype = f['file_id'], f['file_name'], f['file_type']
            is_running = is_bot_running(uid, fid)
            icon = ("🟢 Running" if is_running else "🔴 Stopped") if ftype in ('py', 'js') else "📄 Config"
            markup.add(types.InlineKeyboardButton(
                f"{fname} · {fid[:6]} ({ftype}) - {icon}",
                callback_data=f'file_{uid}_{fid}'))
        limit = get_user_file_limit(uid)
        limit_str = str(limit) if limit != float('inf') else "Unlimited"
        bot.reply_to(message,
                     f"👁️ Files of `{uid}` ({len(files)}/{limit_str}):",
                     reply_markup=markup, parse_mode='Markdown')
    except ValueError:
        msg = bot.send_message(message.chat.id, "⚠️ Invalid ID. /cancel")
        bot.register_next_step_handler(msg, process_view_user_files)


def kill_user_bots_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💀 Enter User ID to kill all their bots:\n/cancel")
    bot.register_next_step_handler(msg, process_kill_user_bots)


def process_kill_user_bots(message):
    if message.from_user.id not in admin_ids:
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        count = kill_all_user_bots(uid)
        bot.reply_to(message,
                     f"💀 Killed `{count}` bot(s) belonging to `{uid}`.", parse_mode='Markdown')
        if count > 0:
            try:
                bot.send_message(uid, "⚠️ All your running scripts were stopped by an admin.")
            except Exception:
                pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "⚠️ Invalid ID. /cancel")
        bot.register_next_step_handler(msg, process_kill_user_bots)


def toggle_maintenance_callback(call):
    global maintenance_mode
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ Admin required.", show_alert=True)
        return
    maintenance_mode = not maintenance_mode
    save_bot_setting('maintenance_mode', '1' if maintenance_mode else '0')
    state_str = "ON 🔧" if maintenance_mode else "OFF ✅"
    bot.answer_callback_query(call.id, f"Maintenance mode {state_str}")
    try:
        bot.edit_message_text("👑 Admin Panel",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel())
    except Exception:
        pass


def set_welcome_init_callback(call):
    if call.from_user.id != OWNER_ID:
        bot.answer_callback_query(call.id, "⚠️ Owner only.", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    current = CUSTOM_WELCOME_MSG.get('msg', '(default)')
    msg = bot.send_message(call.message.chat.id,
                           f"✏️ Set Welcome Message\n\n"
                           f"Current:\n`{current[:200]}`\n\n"
                           f"Send new welcome text or `clear` to reset.\n/cancel",
                           parse_mode='Markdown')
    bot.register_next_step_handler(msg, process_set_welcome)


def process_set_welcome(message):
    if message.from_user.id != OWNER_ID:
        return
    if message.text and message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    text = (message.text or '').strip()
    if text.lower() == 'clear':
        CUSTOM_WELCOME_MSG.pop('msg', None)
        save_bot_setting('welcome_msg', '')
        bot.reply_to(message, "✅ Welcome message reset to default.")
    else:
        if not text:
            msg = bot.send_message(message.chat.id, "⚠️ Empty. Send text or `clear`.\n/cancel")
            bot.register_next_step_handler(msg, process_set_welcome)
            return
        CUSTOM_WELCOME_MSG['msg'] = text
        save_bot_setting('welcome_msg', text)
        bot.reply_to(message, f"✅ Welcome message updated:\n\n{text[:300]}")


def install_deps_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        chat_id = call.message.chat.id
        bot.answer_callback_query(call.id, "📦 Installing dependencies... Please wait.")
        threading.Thread(
            target=install_dependencies_if_needed,
            args=(owner_id, file_id, chat_id),
            daemon=True,
        ).start()
    except Exception as e:
        logger.error(f"install_deps_cb: {e}")
        try:
            bot.answer_callback_query(call.id, "❌ Error installing.", show_alert=True)
        except Exception:
            pass


def update_script_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        UPDATE_STATE[call.from_user.id] = {'owner_id': owner_id, 'file_id': file_id, 'stage': 'waiting'}
        bot.send_message(call.message.chat.id,
                         f"🔄 Send the new file to replace `{fi['file_name']}`.\n"
                         f"The file ID and settings will remain the same.\n"
                         f"Send /cancel to abort.", parse_mode='Markdown')
    except Exception as e:
        logger.error(f"update_script_cb: {e}")


def autostart_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        if fi['file_type'] not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ Config only.", show_alert=True)
            return
        new_val = not fi.get('auto_start', False)
        update_auto_start(owner_id, file_id, new_val)
        bot.answer_callback_query(call.id, f"⚙️ Auto-start on boot {'enabled' if new_val else 'disabled'}")
        fname = fi['file_name']
        is_running = is_bot_running(owner_id, file_id)
        try:
            bot.edit_message_text(
                f"⚙️ `{fname}` ({fi['file_type']})\n🆔 `{file_id}`\n👤 `{owner_id}`\n"
                f"Status: {'🟢 Running' if is_running else '🔴 Stopped'}",
                call.message.chat.id, call.message.message_id,
                reply_markup=create_control_buttons(owner_id, file_id, fname, is_running,
                                                    fi.get('auto_restart', False), new_val, fi.get('port', 0)),
                parse_mode='Markdown')
        except Exception:
            pass
    except Exception as e:
        logger.error(f"autostart: {e}", exc_info=True)

# =============================================================================
# CALLBACK ROUTER
# =============================================================================
@bot.callback_query_handler(func=lambda c: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    data = call.data
    if bot_locked and user_id not in admin_ids and data not in ['back_to_main', 'speed']:
        bot.answer_callback_query(call.id, "⚠️ Bot locked.", show_alert=True)
        return
    try:
        if data == 'upload':
            upload_callback(call)
        elif data == 'check_files':
            check_files_callback(call)
        elif data.startswith('file_'):
            file_control_callback(call)
        elif data.startswith('start_'):
            start_bot_callback(call)
        elif data == 'stop_all_bots':
            admin_required_callback(call, stop_all_bots_callback)
        elif data.startswith('stop_'):
            stop_bot_callback(call)
        elif data.startswith('restart_'):
            restart_bot_callback(call)
        elif data.startswith('delete_'):
            delete_bot_callback(call)
        elif data.startswith('logs_'):
            logs_bot_callback(call)
        elif data.startswith('resources_'):
            resources_callback(call)
        elif data.startswith('autorestart_'):
            autorestart_callback(call)
        elif data.startswith('portinfo_'):
            portinfo_callback(call)
        elif data.startswith('envmanage_'):
            env_manage_callback(call)
        elif data.startswith('envadd_'):
            env_add_callback(call)
        elif data.startswith('envlist_'):
            env_list_callback(call)
        elif data.startswith('envdel_'):
            env_del_callback(call)
        elif data.startswith('filelist_'):
            file_list_callback(call)
        elif data.startswith('downloadfile_'):
            download_file_callback(call)
        elif data == 'speed':
            speed_callback(call)
        elif data == 'back_to_main':
            back_to_main_callback(call)
        elif data == 'stats':
            if user_id in admin_ids:
                stats_callback(call)
            else:
                bot.answer_callback_query(call.id, "⚠️ Admin only.", show_alert=True)
        elif data.startswith('confirm_broadcast_'):
            handle_confirm_broadcast(call)
        elif data == 'cancel_broadcast':
            handle_cancel_broadcast(call)
        elif data == 'subscription':
            admin_required_callback(call, subscription_management_callback)
        elif data == 'lock_bot':
            admin_required_callback(call, lock_bot_callback)
        elif data == 'unlock_bot':
            admin_required_callback(call, unlock_bot_callback)
        elif data == 'run_all_scripts':
            admin_required_callback(call, run_all_scripts_callback)
        elif data == 'broadcast':
            admin_required_callback(call, broadcast_init_callback)
        elif data == 'admin_panel':
            admin_required_callback(call, admin_panel_callback)
        elif data == 'add_admin':
            owner_required_callback(call, add_admin_init_callback)
        elif data == 'remove_admin':
            owner_required_callback(call, remove_admin_init_callback)
        elif data == 'list_admins':
            admin_required_callback(call, list_admins_callback)
        elif data == 'add_subscription':
            admin_required_callback(call, add_subscription_init_callback)
        elif data == 'remove_subscription':
            admin_required_callback(call, remove_subscription_init_callback)
        elif data == 'check_subscription':
            admin_required_callback(call, check_subscription_init_callback)
        elif data == 'user_list':
            admin_required_callback(call, user_list_callback)
        elif data == 'running_bots':
            admin_required_callback(call, running_bots_callback)
        elif data == 'all_files':
            admin_required_callback(call, all_files_callback)
        elif data == 'clean_logs':
            admin_required_callback(call, clean_logs_callback)
        elif data == 'uptime':
            admin_required_callback(call, uptime_callback)
        elif data == 'system_info':
            admin_required_callback(call, system_info_callback)
        elif data == 'search_user':
            admin_required_callback(call, search_user_init_callback)
        elif data == 'backup_now':
            admin_required_callback(call, backup_now_callback)
        elif data == 'download_db':
            admin_required_callback(call, download_db_callback)
        elif data == 'backup_info':
            admin_required_callback(call, backup_info_callback)
        elif data == 'restore_info':
            admin_required_callback(call, restore_info_callback)
        elif data.startswith('clearlog_'):
            clear_log_callback(call)
        elif data.startswith('rename_'):
            rename_init_callback(call)
        elif data == 'ban_user_init':
            admin_required_callback(call, ban_user_init_callback)
        elif data == 'unban_user_init':
            admin_required_callback(call, unban_user_init_callback)
        elif data == 'banned_list':
            admin_required_callback(call, banned_list_callback)
        elif data == 'set_limit_init':
            admin_required_callback(call, set_limit_init_callback)
        elif data == 'view_user_files_init':
            admin_required_callback(call, view_user_files_init_callback)
        elif data == 'kill_user_bots_init':
            admin_required_callback(call, kill_user_bots_init_callback)
        elif data == 'toggle_maintenance':
            admin_required_callback(call, toggle_maintenance_callback)
        elif data == 'set_welcome_init':
            owner_required_callback(call, set_welcome_init_callback)
        elif data.startswith('installdeps_'):
            install_deps_callback(call)
        elif data.startswith('update_'):
            update_script_callback(call)
        elif data.startswith('autostart_'):
            autostart_callback(call)
        else:
            bot.answer_callback_query(call.id, "Unknown.")
    except Exception as e:
        logger.error(f"callback '{data}': {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def admin_required_callback(call, fn):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ Admin required.", show_alert=True)
        return
    fn(call)


def owner_required_callback(call, fn):
    if call.from_user.id != OWNER_ID:
        bot.answer_callback_query(call.id, "⚠️ Owner required.", show_alert=True)
        return
    fn(call)


def _parse_owner_file_id(call):
    # Callback format: <action>_<numeric owner id>_<opaque file id>.
    parts = call.data.split('_', 2)
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2]:
        raise ValueError(f"Invalid file callback payload: {call.data!r}")
    return int(parts[1]), parts[2]


def _check_access(call, owner_id):
    req = call.from_user.id
    if not (req == owner_id or req in admin_ids):
        bot.answer_callback_query(call.id, "⚠️ Not yours.", show_alert=True)
        return False
    return True


def upload_callback(call):
    user_id = call.from_user.id
    if user_id in banned_users and user_id not in admin_ids:
        bot.answer_callback_query(call.id, "🚫 You are banned.", show_alert=True)
        return
    if maintenance_mode and user_id not in admin_ids:
        bot.answer_callback_query(call.id, MAINTENANCE_MSG, show_alert=True)
        return
    if get_user_file_count(user_id) >= get_user_file_limit(user_id):
        bot.answer_callback_query(call.id, "⚠️ Limit reached.", show_alert=True)
        return
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id,
                     "📤 Send your file:\n• `script.py` / `script.js`\n• `archive.zip` / `.tar.gz`\n• config files",
                     parse_mode='Markdown')


def check_files_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    files = user_files.get(user_id, [])
    if not files:
        bot.answer_callback_query(call.id, "⚠️ No files.", show_alert=True)
        try:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("🔙 Back", callback_data='back_to_main'))
            bot.edit_message_text("📂 Your files:\n\n(No files)",
                                  chat_id, call.message.message_id, reply_markup=markup)
        except Exception:
            pass
        return
    bot.answer_callback_query(call.id)
    markup = types.InlineKeyboardMarkup(row_width=1)
    for f in sorted(files, key=lambda x: (x['file_name'].lower(), x['file_id'])):
        fid, fname, ftype = f['file_id'], f['file_name'], f['file_type']
        is_running = is_bot_running(user_id, fid)
        icon = ("🟢 Running" if is_running else "🔴 Stopped") if ftype in ('py', 'js') else "📄 Config"
        markup.add(types.InlineKeyboardButton(
            f"{fname} · {fid[:6]} ({ftype}) - {icon}",
            callback_data=f'file_{user_id}_{fid}'))
    markup.add(types.InlineKeyboardButton("🔙 Back to Main", callback_data='back_to_main'))
    try:
        bot.edit_message_text("📂 Your files:", chat_id, call.message.message_id, reply_markup=markup)
    except telebot.apihelper.ApiTelegramException as e:
        if "message is not modified" not in str(e):
            logger.error(f"check_files: {e}")


def file_control_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            check_files_callback(call)
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            check_files_callback(call)
            return
        fname, ftype = fi['file_name'], fi['file_type']
        folder = get_upload_folder(owner_id, file_id)
        auto_restart = fi.get('auto_restart', False)
        auto_start = fi.get('auto_start', False)
        port = fi.get('port', 0)

        if ftype not in ('py', 'js'):
            bot.answer_callback_query(call.id)
            try:
                fp = os.path.join(folder, fname)
                size = os.path.getsize(fp) if os.path.exists(fp) else 0
                markup = types.InlineKeyboardMarkup(row_width=2)
                markup.row(
                    types.InlineKeyboardButton("🗑️ Delete", callback_data=f'delete_{owner_id}_{file_id}'),
                    types.InlineKeyboardButton("📥 Download", callback_data=f'downloadfile_{owner_id}_{file_id}')
                )
                markup.row(types.InlineKeyboardButton("🔙 Back", callback_data='check_files'))
                bot.edit_message_text(
                    f"📄 Config: `{fname}`\n🆔 `{file_id}`\n📦 {size} bytes\n👤 `{owner_id}`",
                    call.message.chat.id, call.message.message_id,
                    reply_markup=markup, parse_mode='Markdown')
            except Exception:
                pass
            return

        bot.answer_callback_query(call.id)
        is_running = is_bot_running(owner_id, file_id)
        st = '🟢 Running' if is_running else '🔴 Stopped'
        try:
            bot.edit_message_text(
                f"⚙️ `{fname}` ({ftype})\n🆔 `{file_id}`\n👤 `{owner_id}`\nStatus: {st}",
                call.message.chat.id, call.message.message_id,
                reply_markup=create_control_buttons(owner_id, file_id, fname, is_running, auto_restart, auto_start, port),
                parse_mode='Markdown')
        except telebot.apihelper.ApiTelegramException as e:
            if "message is not modified" not in str(e):
                raise
        except Exception as e:
            logger.error(f"file_control: {e}", exc_info=True)
            try:
                bot.answer_callback_query(call.id, "Error.", show_alert=True)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"file_control: {e}", exc_info=True)


def start_bot_callback(call):
    """🔧 FIX #2: deps + start in a worker thread."""
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname, ftype = fi['file_name'], fi['file_type']
        if ftype not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ Config can't start.", show_alert=True)
            return
        folder = get_upload_folder(owner_id, file_id)
        fpath = os.path.join(folder, fname)
        if not os.path.exists(fpath):
            bot.answer_callback_query(call.id, "⚠️ Missing file.", show_alert=True)
            remove_user_file_db(owner_id, file_id)
            return
        script_key = f"{owner_id}_{file_id}"
        with SCRIPTS_LOCK:
            if script_key in STARTING_SCRIPTS or is_bot_running(owner_id, file_id):
                bot.answer_callback_query(call.id, "⚠️ Already running or starting.", show_alert=True)
                return
            STARTING_SCRIPTS.add(script_key)
            MANUALLY_STOPPED.discard(script_key)

        bot.answer_callback_query(call.id, "⏳ Checking deps & Starting...")
        update_restart_count(owner_id, file_id, 0)

        def _go():
            try:
                if AUTO_INSTALL_DEPS:
                    install_dependencies_if_needed(owner_id, file_id, chat_id)
                with SCRIPTS_LOCK:
                    cancelled = script_key in MANUALLY_STOPPED
                if cancelled:
                    _notify_user(chat_id, f"⏹ Start cancelled for `{fname}`.")
                    return
                if ftype == 'py':
                    run_script(fpath, owner_id, folder, fname, file_id, call.message)
                else:
                    run_js_script(fpath, owner_id, folder, fname, file_id, call.message)
            finally:
                with SCRIPTS_LOCK:
                    STARTING_SCRIPTS.discard(script_key)
                time.sleep(1.0)
                try:
                    is_now = is_bot_running(owner_id, file_id)
                    st = '🟢 Running' if is_now else '🟡 Starting (or failed)'
                    fi2 = find_file_record(owner_id, file_id) or fi
                    bot.edit_message_text(
                        f"⚙️ `{fname}` ({ftype})\n🆔 `{file_id}`\n👤 `{owner_id}`\nStatus: {st}",
                        chat_id, call.message.message_id,
                        reply_markup=create_control_buttons(
                            owner_id, file_id, fname, is_now,
                            fi2.get('auto_restart', False),
                            fi2.get('auto_start', False),
                            fi2.get('port', 0)),
                        parse_mode='Markdown')
                except telebot.apihelper.ApiTelegramException as e:
                    if "message is not modified" not in str(e):
                        logger.error(f"start edit: {e}")
                except Exception as e:
                    logger.error(f"start edit: {e}")

        threading.Thread(target=_go, daemon=True).start()
    except Exception as e:
        logger.error(f"start_bot: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def stop_bot_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname, ftype = fi['file_name'], fi['file_type']
        sk = f"{owner_id}_{file_id}"
        with SCRIPTS_LOCK:
            MANUALLY_STOPPED.add(sk)
        current_info = bot_scripts.get(sk)
        current_process = current_info.get('process') if current_info else None
        process_alive = False
        if current_process is not None:
            try:
                process_alive = current_process.poll() is None
            except Exception:
                process_alive = True
        if not process_alive:
            bot.answer_callback_query(call.id, "⚠️ Already stopped.", show_alert=True)
            try:
                bot.edit_message_text(
                    f"⚙️ `{fname}` ({ftype})\n🆔 `{file_id}`\nStatus: 🔴 Stopped",
                    chat_id, call.message.message_id,
                    reply_markup=create_control_buttons(owner_id, file_id, fname, False,
                                                        fi.get('auto_restart', False), fi.get('auto_start', False), fi.get('port', 0)),
                    parse_mode='Markdown')
            except Exception:
                pass
            return

        bot.answer_callback_query(call.id, "⏳ Stopping...")
        info = bot_scripts.get(sk)
        if info:
            kill_process_tree(info)
            bot_scripts.pop(sk, None)
            USED_PORTS.pop(sk, None)
        try:
            bot.edit_message_text(
                f"⚙️ `{fname}` ({ftype})\n🆔 `{file_id}`\nStatus: 🔴 Stopped",
                chat_id, call.message.message_id,
                reply_markup=create_control_buttons(owner_id, file_id, fname, False,
                                                    fi.get('auto_restart', False), fi.get('auto_start', False), fi.get('port', 0)),
                parse_mode='Markdown')
        except telebot.apihelper.ApiTelegramException as e:
            if "message is not modified" not in str(e):
                raise
    except Exception as e:
        logger.error(f"stop_bot: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def restart_bot_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname, ftype = fi['file_name'], fi['file_type']
        if ftype not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ Can't restart.", show_alert=True)
            return
        folder = get_upload_folder(owner_id, file_id)
        fpath = os.path.join(folder, fname)
        sk = f"{owner_id}_{file_id}"
        if not os.path.exists(fpath):
            bot.answer_callback_query(call.id, "⚠️ Missing.", show_alert=True)
            remove_user_file_db(owner_id, file_id)
            bot_scripts.pop(sk, None)
            return

        bot.answer_callback_query(call.id, "⏳ Restarting...")
        with SCRIPTS_LOCK:
            MANUALLY_STOPPED.add(sk)
        if is_bot_running(owner_id, file_id):
            info = bot_scripts.get(sk)
            if info:
                kill_process_tree(info)
                bot_scripts.pop(sk, None)
            time.sleep(1.5)
        update_restart_count(owner_id, file_id, 0)
        with SCRIPTS_LOCK:
            MANUALLY_STOPPED.discard(sk)

        def _go():
            try:
                if AUTO_INSTALL_DEPS:
                    install_dependencies_if_needed(owner_id, file_id, chat_id)
                if ftype == 'py':
                    run_script(fpath, owner_id, folder, fname, file_id, call.message)
                else:
                    run_js_script(fpath, owner_id, folder, fname, file_id, call.message)
            finally:
                time.sleep(1.0)
                try:
                    is_now = is_bot_running(owner_id, file_id)
                    st = '🟢 Running' if is_now else '🟡 Starting (or failed)'
                    fi2 = find_file_record(owner_id, file_id) or fi
                    bot.edit_message_text(
                        f"⚙️ `{fname}` ({ftype})\n🆔 `{file_id}`\n👤 `{owner_id}`\nStatus: {st}",
                        chat_id, call.message.message_id,
                        reply_markup=create_control_buttons(
                            owner_id, file_id, fname, is_now,
                            fi2.get('auto_restart', False),
                            fi2.get('auto_start', False),
                            fi2.get('port', 0)),
                        parse_mode='Markdown')
                except Exception as e:
                    logger.error(f"restart edit: {e}")

        threading.Thread(target=_go, daemon=True).start()
    except Exception as e:
        logger.error(f"restart: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def delete_bot_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname = fi['file_name']
        bot.answer_callback_query(call.id, "🗑️ Deleting...")
        sk = f"{owner_id}_{file_id}"
        if is_bot_running(owner_id, file_id):
            info = bot_scripts.get(sk)
            if info:
                kill_process_tree(info)
                bot_scripts.pop(sk, None)
            time.sleep(0.5)
        folder = get_upload_folder(owner_id, file_id)
        if os.path.isdir(folder):
            shutil.rmtree(folder, ignore_errors=True)
        remove_user_file_db(owner_id, file_id)
        try:
            bot.edit_message_text(f"🗑️ Deleted `{fname}`.",
                                  chat_id, call.message.message_id, reply_markup=None, parse_mode='Markdown')
        except Exception:
            bot.send_message(chat_id, f"🗑️ Deleted `{fname}`.", parse_mode='Markdown')
    except Exception as e:
        logger.error(f"delete: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def logs_bot_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname = fi['file_name']
        if fi['file_type'] not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ No logs.", show_alert=True)
            return
        folder = get_upload_folder(owner_id, file_id)
        log_path = os.path.join(folder, f"{os.path.splitext(fname)[0]}.log")
        if not os.path.exists(log_path):
            bot.answer_callback_query(call.id, "⚠️ No log file.", show_alert=True)
            return

        bot.answer_callback_query(call.id, "📜 Loading...")
        try:
            size = os.path.getsize(log_path)
            if size == 0:
                bot.send_message(chat_id, "📜 Empty log.", parse_mode='Markdown')
                return

            if size > 3500:
                with open(log_path, 'rb') as f:
                    max_b = 5 * 1024 * 1024
                    if size > max_b:
                        f.seek(-max_b, os.SEEK_END)
                        log_bytes = b"(last 5 MB)\n...\n" + f.read()
                    else:
                        f.seek(0)
                        log_bytes = f.read()
                try:
                    preview = log_bytes.decode('utf-8', errors='ignore')
                except Exception:
                    preview = ""
                last_line = ""
                for ln in reversed(preview.splitlines()[-10:]):
                    if ln.strip():
                        last_line = ln.strip()[:120]
                        break
                cap = f"📜 `{fname}`\n🆔 `{file_id}`\n👤 `{owner_id}`\n📦 {size} bytes\n"
                if last_line:
                    cap += f"🔎 Last: `{last_line}`"
                log_filename = f"{os.path.splitext(fname)[0]}_{file_id}.log"
                with tempfile.NamedTemporaryFile(mode='wb', suffix='.log', delete=False) as tmp:
                    tmp.write(log_bytes)
                    tmp_path = tmp.name
                try:
                    with open(tmp_path, 'rb') as fdoc:
                        bot.send_document(chat_id, fdoc,
                                          visible_file_name=log_filename,
                                          caption=cap, parse_mode='Markdown')
                finally:
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
                return

            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            MAX = 3500
            if len(content) > MAX:
                content = content[-MAX:]
                nl = content.find('\n')
                if nl != -1 and nl < 200:
                    content = content[nl + 1:]
                content = "...(tail)\n" + content
            if not content.strip():
                content = "(empty)"
            safe = content.replace('`', "'")
            bot.send_message(chat_id, f"📜 `{fname}`:\n```\n{safe}\n```", parse_mode='Markdown')
        except Exception as e:
            logger.error(f"log send: {e}", exc_info=True)
            bot.send_message(chat_id, "❌ Error reading log.")
    except Exception as e:
        logger.error(f"logs: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def resources_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        chat_id = call.message.chat.id
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        fname, ftype = fi['file_name'], fi['file_type']
        if ftype not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ No resources for config.", show_alert=True)
            return
        script_key = f"{owner_id}_{file_id}"
        bot.answer_callback_query(call.id, "📊 Checking...")
        res = get_process_resource_usage(script_key)
        if not res:
            bot.send_message(chat_id,
                             f"📊 Resources for `{fname}`:\n\n🔴 Not running",
                             parse_mode='Markdown')
            return
        bot.send_message(chat_id,
                         f"📊 Resources for `{fname}`:\n\n"
                         f"🟡 CPU: {res['cpu']}%\n"
                         f"🔵 Memory: {res['mem_mb']} MB\n"
                         f"🧵 Threads: {res['threads']}\n"
                         f"⏱️ Uptime: {res['uptime']}\n"
                         f"🔧 PID: {res['pid']}\n"
                         f"📌 Status: {res['status']}",
                         parse_mode='Markdown')
    except Exception as e:
        logger.error(f"resources: {e}", exc_info=True)
        try:
            bot.answer_callback_query(call.id, "Error.", show_alert=True)
        except Exception:
            pass


def autorestart_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        if fi['file_type'] not in ('py', 'js'):
            bot.answer_callback_query(call.id, "ℹ️ Config only.", show_alert=True)
            return
        new_val = not fi.get('auto_restart', False)
        update_auto_restart(owner_id, file_id, new_val)
        bot.answer_callback_query(call.id,
                                  f"⚙️ Auto-restart {'enabled' if new_val else 'disabled'}")
        fname = fi['file_name']
        is_running = is_bot_running(owner_id, file_id)
        try:
            bot.edit_message_text(
                f"⚙️ `{fname}` ({fi['file_type']})\n🆔 `{file_id}`\n👤 `{owner_id}`\n"
                f"Status: {'🟢 Running' if is_running else '🔴 Stopped'}",
                call.message.chat.id, call.message.message_id,
                reply_markup=create_control_buttons(owner_id, file_id, fname, is_running,
                                                    new_val, fi.get('auto_start', False), fi.get('port', 0)),
                parse_mode='Markdown')
        except Exception:
            pass
    except Exception as e:
        logger.error(f"autorestart: {e}", exc_info=True)


def portinfo_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        port = fi.get('port', 0)
        bot.answer_callback_query(call.id)
        if port:
            bot.send_message(call.message.chat.id,
                             f"🌐 Port: `{port}`\n📄 `{fi['file_name']}`\n🆔 `{file_id}`",
                             parse_mode='Markdown')
        else:
            new_port = allocate_port()
            if new_port:
                update_file_port(owner_id, file_id, new_port)
                script_key = f"{owner_id}_{file_id}"
                USED_PORTS[script_key] = new_port
                bot.send_message(call.message.chat.id,
                                 f"🌐 Allocated port: `{new_port}`\n📄 `{fi['file_name']}`\n\n"
                                 f"Restart the script to use this port.",
                                 parse_mode='Markdown')
            else:
                bot.send_message(call.message.chat.id, "❌ No available ports.")
    except Exception as e:
        logger.error(f"portinfo: {e}", exc_info=True)


def env_manage_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        env_vars = load_script_env_from_db(owner_id, file_id)
        if env_vars:
            lines = [f"🔧 Environment Variables for `{fi['file_name']}`:\n"]
            for k in sorted(env_vars.keys()):
                v = env_vars[k]
                masked = v[:3] + "***" if len(v) > 3 else "***"
                lines.append(f"• `{k}` = `{masked}`")
                lines.append(f"   🗑️ [del:{k}]")
            text = "\n".join(lines)
        else:
            text = f"🔧 No env vars set for `{fi['file_name']}`.\nAdd one with the button below."
        markup = create_env_management_menu(owner_id, file_id)
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                                  reply_markup=markup, parse_mode='Markdown')
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=markup, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"env_manage: {e}", exc_info=True)


def env_add_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        bot.answer_callback_query(call.id)
        ENV_EDIT_STATE[call.from_user.id] = {'owner_id': owner_id, 'file_id': file_id, 'stage': 'add_env'}
        msg = bot.send_message(call.message.chat.id,
                               "🔧 Send env var in format:\n`KEY=VALUE`\n\n/cancel to abort",
                               parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_env_add)
    except Exception as e:
        logger.error(f"env_add: {e}", exc_info=True)


def process_env_add(message):
    uid = message.from_user.id
    if uid not in ENV_EDIT_STATE or ENV_EDIT_STATE[uid].get('stage') != 'add_env':
        return
    state = ENV_EDIT_STATE[uid]
    if message.text and message.text.lower() == '/cancel':
        del ENV_EDIT_STATE[uid]
        bot.reply_to(message, "✅ Cancelled.")
        return
    try:
        text = message.text.strip()
        if '=' not in text:
            raise ValueError()
        key, value = text.split('=', 1)
        key = key.strip()
        value = value.strip()
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key):
            raise ValueError()
        save_script_env_to_db(state['owner_id'], state['file_id'], key, value)
        del ENV_EDIT_STATE[uid]
        bot.reply_to(message, f"✅ Saved `{key}`", parse_mode='Markdown')
    except ValueError:
        msg = bot.send_message(message.chat.id,
                               "⚠️ Invalid format. Use `KEY=VALUE`\n/cancel",
                               parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_env_add)


def env_list_callback(call):
    env_manage_callback(call)


def env_del_callback(call):
    try:
        parts = call.data.split('_', 3)
        if len(parts) < 4:
            return
        owner_id = int(parts[1])
        file_id = parts[2]
        key = parts[3]
        if not _check_access(call, owner_id):
            return
        delete_script_env_key(owner_id, file_id, key)
        bot.answer_callback_query(call.id, f"🗑️ Deleted {key}")
        env_manage_callback(call)
    except Exception as e:
        logger.error(f"env_del: {e}", exc_info=True)


def _list_folder_files(folder, limit=60):
    out = []
    skip = {'__pycache__', 'node_modules', '.git', 'venv', '.venv'}
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in skip)
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            if os.path.islink(fp):
                continue
            try:
                size = os.path.getsize(fp)
            except OSError:
                continue
            out.append((os.path.relpath(fp, folder).replace(os.sep, '/'), size))
            if len(out) >= limit:
                return out
    return out


def file_list_callback(call):
    try:
        owner_id, file_id = _parse_owner_file_id(call)
        if not _check_access(call, owner_id):
            return
        fi = find_file_record(owner_id, file_id)
        if not fi:
            bot.answer_callback_query(call.id, "⚠️ Not found.", show_alert=True)
            return
        folder = get_upload_folder(owner_id, file_id)
        bot.answer_callback_query(call.id, "📁 Loading...")
        items = _list_folder_files(folder)
        if not items:
            bot.send_message(call.message.chat.id, "📁 Folder is empty.")
            return
        markup = types.InlineKeyboardMarkup(row_width=1)
        lines = [f"📁 Files in `{fi['file_name']}`:\n"]
        for idx, (item, size) in enumerate(items[:30]):
            size_str = f"{size / 1024:.1f} KB" if size > 1024 else f"{size} B"
            lines.append(f"• `{item}` ({size_str})")
            markup.add(types.InlineKeyboardButton(
                f"📥 {item}"[:60], callback_data=f'downloadfile_{owner_id}_{file_id}_{idx}'))
        markup.add(types.InlineKeyboardButton("🔙 Back", callback_data=f'file_{owner_id}_{file_id}'))
        bot.send_message(call.message.chat.id, "\n".join(lines), reply_markup=markup, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"file_list: {e}", exc_info=True)


def download_file_callback(call):
    try:
        parts = call.data.split('_', 3)
        if len(parts) < 4:
            return
        owner_id = int(parts[1])
        file_id = parts[2]
        idx = int(parts[3])
        if not _check_access(call, owner_id):
            return
        folder = get_upload_folder(owner_id, file_id)
        items = _list_folder_files(folder)
        if idx < 0 or idx >= len(items):
            bot.answer_callback_query(call.id, "⚠️ File not found.", show_alert=True)
            return
        item_name = items[idx][0]
        fp = os.path.join(folder, item_name)
        if not _is_within(folder, fp) or not os.path.isfile(fp):
            bot.answer_callback_query(call.id, "⚠️ File not found.", show_alert=True)
            return
        if os.path.getsize(fp) > 49 * 1024 * 1024:
            bot.answer_callback_query(call.id, "⚠️ File is larger than Telegram's 50 MB limit.", show_alert=True)
            return
        bot.answer_callback_query(call.id, "📥 Sending...")
        try:
            with open(fp, 'rb') as f:
                bot.send_document(call.message.chat.id, f, visible_file_name=os.path.basename(item_name))
        except Exception as e:
            bot.send_message(call.message.chat.id, f"❌ Error: {e}")
    except Exception as e:
        logger.error(f"download_file: {e}", exc_info=True)


def speed_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    start = time.time()
    try:
        bot.edit_message_text("🏃 Testing...", chat_id, call.message.message_id)
        bot.send_chat_action(chat_id, 'typing')
        rt = round((time.time() - start) * 1000, 2)
        status = "🔓 Unlocked" if not bot_locked else "🔒 Locked"
        lvl = get_user_status_str(user_id)
        bot.answer_callback_query(call.id)
        bot.edit_message_text(
            f"⚡ Bot Speed:\n\n⏱️ API: {rt} ms\n🚦 Status: {status}\n"
            f"👤 You: {lvl}\n⏳ Uptime: {get_uptime_str()}",
            chat_id, call.message.message_id,
            reply_markup=create_main_menu_inline(user_id))
    except Exception as e:
        logger.error(f"speed cb: {e}")


def back_to_main_callback(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    file_limit = get_user_file_limit(user_id)
    current = get_user_file_count(user_id)
    limit_str = str(file_limit) if file_limit != float('inf') else "Unlimited"
    expiry_info = ""
    if user_id == OWNER_ID:
        st = "👑 Owner"
    elif user_id in admin_ids:
        st = "🛡️ Admin"
    elif user_id in user_subscriptions:
        ed = user_subscriptions[user_id].get('expiry')
        if ed and ed > datetime.now():
            st = "⭐ Premium"
            dl = (ed - datetime.now()).days
            expiry_info = f"\n⏳ Expires in: {dl} days"
        else:
            st = "🆓 Free User (Expired)"
    else:
        st = "🆓 Free User"
    text = (f"〽️ Welcome back, {call.from_user.first_name}!\n\n"
            f"🆔 ID: `{user_id}`\n🔰 Status: {st}{expiry_info}\n"
            f"📁 Scripts: {current} / {limit_str}\n\n👇 Use buttons or commands.")
    try:
        bot.answer_callback_query(call.id)
        bot.edit_message_text(text, chat_id, call.message.message_id,
                              reply_markup=create_main_menu_inline(user_id), parse_mode='Markdown')
    except telebot.apihelper.ApiTelegramException as e:
        if "message is not modified" not in str(e):
            logger.error(f"back main: {e}")


def subscription_management_callback(call):
    bot.answer_callback_query(call.id)
    try:
        bot.edit_message_text("💳 Subscriptions:",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_subscription_menu())
    except Exception as e:
        logger.error(f"sub menu: {e}")


def stats_callback(call):
    bot.answer_callback_query(call.id)
    _logic_statistics(call.message)
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                      reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception:
        pass


def lock_bot_callback(call):
    global bot_locked
    bot_locked = True
    bot.answer_callback_query(call.id, "🔒 Locked.")
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                      reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception:
        pass


def unlock_bot_callback(call):
    global bot_locked
    bot_locked = False
    bot.answer_callback_query(call.id, "🔓 Unlocked.")
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                      reply_markup=create_main_menu_inline(call.from_user.id))
    except Exception:
        pass


def run_all_scripts_callback(call):
    _logic_run_all_scripts(call)


def broadcast_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "📢 Send message.\n/cancel to abort.")
    bot.register_next_step_handler(msg, process_broadcast_message)


def process_broadcast_message(message):
    uid = message.from_user.id
    if uid not in admin_ids:
        bot.reply_to(message, "⚠️ Not authorized.")
        return
    if message.text and message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    content = message.text
    if not content and not (message.photo or message.video or message.document
                            or message.sticker or message.voice or message.audio):
        msg = bot.send_message(message.chat.id, "📢 Send broadcast or /cancel.")
        bot.register_next_step_handler(msg, process_broadcast_message)
        return
    target = len(active_users)
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton("✅ Confirm",
                                   callback_data=f"confirm_broadcast_{message.message_id}"),
        types.InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast"))
    preview = content[:1000].strip() if content else "(media)"
    bot.reply_to(message,
                 f"⚠️ Confirm:\n\n```\n{preview}\n```\nTo {target} users. Sure?",
                 reply_markup=markup, parse_mode='Markdown')


def handle_confirm_broadcast(call):
    uid = call.from_user.id
    chat_id = call.message.chat.id
    if uid not in admin_ids:
        bot.answer_callback_query(call.id, "⚠️ Admin only.", show_alert=True)
        return
    try:
        orig = call.message.reply_to_message
        if not orig:
            raise ValueError("No original.")
        txt, pid, vid = None, None, None
        if orig.text:
            txt = orig.text
        elif orig.photo:
            pid = orig.photo[-1].file_id
        elif orig.video:
            vid = orig.video.file_id
        else:
            raise ValueError("No text/media.")
        bot.answer_callback_query(call.id, "🚀 Starting...")
        bot.edit_message_text(f"📢 Broadcasting to {len(active_users)} users...",
                              chat_id, call.message.message_id, reply_markup=None)
        threading.Thread(target=execute_broadcast, args=(
            txt, pid, vid,
            orig.caption if (pid or vid) else None, chat_id)).start()
    except Exception as e:
        logger.error(f"confirm bcast: {e}", exc_info=True)
        bot.edit_message_text("❌ Error.", chat_id, call.message.message_id, reply_markup=None)


def handle_cancel_broadcast(call):
    bot.answer_callback_query(call.id, "Cancelled.")
    bot.delete_message(call.message.chat.id, call.message.message_id)


def execute_broadcast(txt, pid, vid, caption, admin_chat_id):
    sent = failed = blocked = 0
    start = time.time()
    users = list(active_users)
    total = len(users)
    logger.info(f"Broadcast to {total}.")
    for i, uid in enumerate(users):
        try:
            if txt:
                bot.send_message(uid, txt, parse_mode='Markdown')
            elif pid:
                bot.send_photo(uid, pid, caption=caption, parse_mode='Markdown' if caption else None)
            elif vid:
                bot.send_video(uid, vid, caption=caption, parse_mode='Markdown' if caption else None)
            sent += 1
        except telebot.apihelper.ApiTelegramException as e:
            ed = str(e).lower()
            if any(s in ed for s in ["blocked", "deactivated", "chat not found", "kicked", "restricted"]):
                blocked += 1
            elif "flood" in ed or "too many" in ed:
                ra = 5
                m = re.search(r"retry after (\d+)", ed)
                if m:
                    ra = int(m.group(1)) + 1
                time.sleep(ra)
                try:
                    if txt:
                        bot.send_message(uid, txt, parse_mode='Markdown')
                    sent += 1
                except Exception:
                    failed += 1
            else:
                failed += 1
        except Exception:
            failed += 1
        if (i + 1) % 25 == 0 and i < total - 1:
            time.sleep(1.5)
        elif i % 5 == 0:
            time.sleep(0.2)
    dur = round(time.time() - start, 2)
    try:
        bot.send_message(admin_chat_id,
                         f"📢 Done!\n✅ Sent: {sent}\n❌ Failed: {failed}\n"
                         f"🚫 Blocked: {blocked}\n👥 Targets: {total}\n⏱️ {dur}s")
    except Exception:
        pass


def admin_panel_callback(call):
    bot.answer_callback_query(call.id)
    try:
        bot.edit_message_text("👑 Admin Panel",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel())
    except Exception as e:
        logger.error(f"admin panel: {e}")


def add_admin_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "👑 Enter User ID.\n/cancel")
    bot.register_next_step_handler(msg, process_add_admin_id)


def process_add_admin_id(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "⚠️ Owner only.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        nid = int(message.text.strip())
        if nid <= 0 or nid == OWNER_ID:
            raise ValueError()
        if nid in admin_ids:
            bot.reply_to(message, "⚠️ Already admin.")
            return
        add_admin_db(nid)
        bot.reply_to(message, f"✅ Promoted `{nid}`.", parse_mode='Markdown')
        try:
            bot.send_message(nid, "🎉 You are now an Admin.")
        except Exception:
            pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "👑 Invalid ID. /cancel")
        bot.register_next_step_handler(msg, process_add_admin_id)


def remove_admin_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "👑 Enter ID to demote.\n/cancel")
    bot.register_next_step_handler(msg, process_remove_admin_id)


def process_remove_admin_id(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "⚠️ Owner only.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        aid = int(message.text.strip())
        if aid == OWNER_ID:
            raise ValueError()
        if aid not in admin_ids:
            bot.reply_to(message, "⚠️ Not admin.")
            return
        if remove_admin_db(aid):
            bot.reply_to(message, f"✅ Demoted `{aid}`.", parse_mode='Markdown')
            try:
                bot.send_message(aid, "ℹ️ Removed as Admin.")
            except Exception:
                pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "👑 Invalid. /cancel")
        bot.register_next_step_handler(msg, process_remove_admin_id)


def list_admins_callback(call):
    bot.answer_callback_query(call.id)
    try:
        s = "\n".join(f"- `{a}` {'(Owner)' if a == OWNER_ID else ''}" for a in sorted(admin_ids))
        if not s:
            s = "(none)"
        bot.edit_message_text(f"👑 Admins:\n\n{s}",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"list admins: {e}")


def add_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 `ID days` (e.g., `12345 30`).\n/cancel", parse_mode='Markdown')
    bot.register_next_step_handler(msg, process_add_subscription_details)


def process_add_subscription_details(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Not authorized.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            raise ValueError()
        uid = int(parts[0])
        days = int(parts[1])
        if uid <= 0 or days <= 0:
            raise ValueError()
        cur_exp = user_subscriptions.get(uid, {}).get('expiry')
        start_dt = datetime.now()
        if cur_exp and cur_exp > start_dt:
            start_dt = cur_exp
        new_exp = start_dt + timedelta(days=days)
        save_subscription(uid, new_exp)
        bot.reply_to(message, f"✅ Sub `{uid}` +{days}d. Expiry: {new_exp:%Y-%m-%d}", parse_mode='Markdown')
        try:
            bot.send_message(uid, f"🎉 Sub activated for {days} days!")
        except Exception:
            pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "💳 `ID days` or /cancel.", parse_mode='Markdown')
        bot.register_next_step_handler(msg, process_add_subscription_details)


def remove_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 Enter ID.\n/cancel")
    bot.register_next_step_handler(msg, process_remove_subscription_id)


def process_remove_subscription_id(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Not authorized.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        if uid <= 0:
            raise ValueError()
        if uid not in user_subscriptions:
            bot.reply_to(message, "⚠️ No active sub.")
            return
        remove_subscription_db(uid)
        bot.reply_to(message, f"✅ Sub removed from `{uid}`.", parse_mode='Markdown')
        try:
            bot.send_message(uid, "ℹ️ Your subscription removed.")
        except Exception:
            pass
    except ValueError:
        msg = bot.send_message(message.chat.id, "💳 Valid ID /cancel.")
        bot.register_next_step_handler(msg, process_remove_subscription_id)


def check_subscription_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "💳 Enter ID.\n/cancel")
    bot.register_next_step_handler(msg, process_check_subscription_id)


def process_check_subscription_id(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Not authorized.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        if uid <= 0:
            raise ValueError()
        if uid in user_subscriptions:
            ed = user_subscriptions[uid].get('expiry')
            if ed:
                if ed > datetime.now():
                    dl = (ed - datetime.now()).days
                    bot.reply_to(message, f"✅ Active. Expiry: {ed:%Y-%m-%d} ({dl}d left).")
                else:
                    bot.reply_to(message, "⚠️ Expired.")
                    remove_subscription_db(uid)
            else:
                bot.reply_to(message, f"ℹ️ No sub for `{uid}`.", parse_mode='Markdown')
    except ValueError:
        msg = bot.send_message(message.chat.id, "💳 Valid ID /cancel.")
        bot.register_next_step_handler(msg, process_check_subscription_id)


def user_list_callback(call):
    bot.answer_callback_query(call.id)
    users = sorted(list(active_users))
    if not users:
        text = "👥 No users yet."
    else:
        lines = [f"👥 Total: {len(users)}\n"]
        for uid in users[:50]:
            tag = ""
            if uid == OWNER_ID:
                tag = " 👑"
            elif uid in admin_ids:
                tag = " 🛡️"
            elif uid in user_subscriptions:
                e = user_subscriptions[uid].get('expiry')
                if e and e > datetime.now():
                    tag = " ⭐"
            fcount = len(user_files.get(uid, []))
            lines.append(f"• `{uid}`{tag} — 📁 {fcount}")
        if len(users) > 50:
            lines.append(f"\n... +{len(users) - 50}")
        text = "\n".join(lines)
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"user_list: {e}")


def running_bots_callback(call):
    bot.answer_callback_query(call.id)
    running = []
    for sk, info in list(bot_scripts.items()):
        try:
            s_owner = int(sk.split('_', 1)[0])
        except Exception:
            continue
        if is_bot_running(s_owner, info['file_id']):
            uptime = datetime.now() - info['start_time']
            res = get_process_resource_usage(sk)
            cpu = res['cpu'] if res else 0
            mem = res['mem_mb'] if res else 0
            running.append({
                'owner': s_owner, 'file': info['file_name'],
                'pid': info['process'].pid,
                'uptime': str(uptime).split('.')[0],
                'cpu': cpu, 'mem': mem,
            })
    if not running:
        text = "🟢 No bots running."
    else:
        lines = [f"🟢 Running: {len(running)}\n"]
        for r in running[:30]:
            lines.append(
                f"• 👤 `{r['owner']}` — `{r['file']}`\n"
                f"   PID: `{r['pid']}` | ⏱️ {r['uptime']} | 🟡 {r['cpu']}% | 🔵 {r['mem']}MB")
        if len(running) > 30:
            lines.append(f"\n... +{len(running) - 30}")
        text = "\n".join(lines)
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"running_bots: {e}")


def all_files_callback(call):
    bot.answer_callback_query(call.id)
    total = sum(len(f) for f in user_files.values())
    if total == 0:
        text = "📁 No files."
    else:
        lines = [f"📁 Total: {total}\n"]
        c = 0
        for uid, files in sorted(user_files.items()):
            if c >= 30:
                break
            for f in files:
                if c >= 30:
                    break
                lines.append(f"• 👤 `{uid}` — `{f['file_name']}` ({f['file_type']})")
                c += 1
        if total > 30:
            lines.append(f"\n... +{total - 30}")
        text = "\n".join(lines)
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"all_files: {e}")


def stop_all_bots_callback(call):
    bot.answer_callback_query(call.id, "🛑 Stopping...")
    count = 0
    for sk in list(bot_scripts.keys()):
        info = bot_scripts.get(sk)
        if info:
            with SCRIPTS_LOCK:
                MANUALLY_STOPPED.add(sk)
            kill_process_tree(info)
            bot_scripts.pop(sk, None)
            count += 1
    USED_PORTS.clear()
    try:
        bot.edit_message_text(f"🛑 Stopped {count}.",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel())
    except Exception:
        pass


def clean_logs_callback(call):
    bot.answer_callback_query(call.id, "🧹 Cleaning...")
    count = 0
    try:
        for root, dirs, files in os.walk(UPLOAD_BOTS_DIR):
            for f in files:
                if f.endswith('.log'):
                    try:
                        os.remove(os.path.join(root, f))
                        count += 1
                    except Exception:
                        pass
    except Exception as e:
        logger.error(f"clean_logs: {e}")
    try:
        bot.edit_message_text(f"🧹 Cleaned {count} log(s).",
                              call.message.chat.id, call.message.message_id,
                              reply_markup=create_admin_panel())
    except Exception:
        pass


def uptime_callback(call):
    bot.answer_callback_query(call.id)
    try:
        bot.edit_message_text(
            f"⏱️ Uptime:\n\n🟢 Running: `{get_uptime_str()}`\n"
            f"🚀 Started: `{BOT_START_TIME.strftime('%Y-%m-%d %H:%M:%S')}`\n"
            f"🐍 Python: `{sys.version.split()[0]}`\n💻 `{sys.platform}`",
            call.message.chat.id, call.message.message_id,
            reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"uptime: {e}")


def system_info_callback(call):
    bot.answer_callback_query(call.id)
    try:
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        cpu_count = psutil.cpu_count() or 1
        cpu_percent = psutil.cpu_percent(interval=0.5)
        load_avg = "N/A"
        try:
            load1, load5, load15 = os.getloadavg()
            load_avg = f"{load1:.2f}, {load5:.2f}, {load15:.2f}"
        except Exception:
            pass
        total_scripts = sum(len(f) for f in user_files.values())
        running_count = sum(1 for sk in bot_scripts if is_bot_running(
            int(sk.split('_', 1)[0]), bot_scripts[sk]['file_id']))
        text = (
            f"🖥️ System Info:\n\n"
            f"🐍 Python: `{sys.version.split()[0]}`\n"
            f"💻 Platform: `{sys.platform}`\n"
            f"🔧 CPU Cores: `{cpu_count}`\n"
            f"🟡 CPU Usage: `{cpu_percent}%`\n"
            f"📦 Load Avg: `{load_avg}`\n\n"
            f"🔵 RAM Total: `{vm.total / (1024**3):.2f} GB`\n"
            f"🔵 RAM Used: `{vm.used / (1024**3):.2f} GB`\n"
            f"🔵 RAM Free: `{vm.available / (1024**3):.2f} GB`\n"
            f"🔵 RAM Usage: `{vm.percent}%`\n\n"
            f"💿 Disk Total: `{disk.total / (1024**3):.2f} GB`\n"
            f"💿 Disk Used: `{disk.used / (1024**3):.2f} GB`\n"
            f"💿 Disk Free: `{disk.free / (1024**3):.2f} GB`\n"
            f"💿 Disk Usage: `{disk.percent}%`\n\n"
            f"⏱️ Uptime: `{get_uptime_str()}`\n"
            f"👥 Users: `{len(active_users)}`\n"
            f"📁 Files: `{total_scripts}`\n"
            f"🟢 Running Bots: `{running_count}`\n"
            f"🔒 Status: `{'Locked' if bot_locked else 'Unlocked'}`"
        )
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                                  reply_markup=create_admin_panel(), parse_mode='Markdown')
        except Exception:
            bot.send_message(call.message.chat.id, text,
                             reply_markup=create_admin_panel(), parse_mode='Markdown')
    except Exception as e:
        logger.error(f"system_info: {e}", exc_info=True)


def search_user_init_callback(call):
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id, "🔍 Enter User ID.\n/cancel")
    bot.register_next_step_handler(msg, process_search_user)


def process_search_user(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⚠️ Not authorized.")
        return
    if message.text.lower() == '/cancel':
        bot.reply_to(message, "Cancelled.")
        return
    try:
        uid = int(message.text.strip())
        if uid <= 0:
            raise ValueError()
        st = get_user_status_str(uid)
        if uid in user_subscriptions:
            e = user_subscriptions[uid].get('expiry')
            if e and e > datetime.now():
                dl = (e - datetime.now()).days
                st = f"⭐ Premium ({dl}d)"
        files = user_files.get(uid, [])
        rc = sum(1 for f in files if f['file_type'] in ('py', 'js')
                 and is_bot_running(uid, f['file_id']))
        bot.reply_to(message,
                     f"🔍 User Info:\n\n🆔 `{uid}`\n🔰 {st}\n"
                     f"📁 Files: {len(files)}\n🟢 Running: {rc}\n"
                     f"📋 Active: {'✅' if uid in active_users else '❌'}",
                     parse_mode='Markdown')
    except ValueError:
        msg = bot.send_message(message.chat.id, "🔍 Valid ID /cancel.")
        bot.register_next_step_handler(msg, process_search_user)


def backup_now_callback(call):
    bot.answer_callback_query(call.id, "📦 Creating...")
    try:
        zip_path = _create_backup_zip()
        _cleanup_old_backups()
        size_mb = os.path.getsize(zip_path) / (1024 * 1024)
        if size_mb > 45:
            bot.send_message(call.message.chat.id,
                             f"⚠️ Too large ({size_mb:.1f} MB)\n📁 `{zip_path}`", parse_mode='Markdown')
            return
        caption = (
            f"✅ Full Backup\n\n"
            f"📅 `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
            f"👥 Users: `{len(active_users)}`\n"
            f"📁 Files: `{sum(len(f) for f in user_files.values())}`\n"
            f"📦 Size: `{size_mb:.2f} MB`"
        )
        with open(zip_path, 'rb') as f:
            bot.send_document(call.message.chat.id, f,
                              visible_file_name=os.path.basename(zip_path),
                              caption=caption, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"backup_now: {e}", exc_info=True)
        bot.send_message(call.message.chat.id, f"❌ {e}", parse_mode='Markdown')


def download_db_callback(call):
    bot.answer_callback_query(call.id, "📥 Preparing...")
    try:
        if not os.path.exists(DATABASE_PATH):
            bot.send_message(call.message.chat.id, "❌ DB not found.")
            return
        size_kb = os.path.getsize(DATABASE_PATH) / 1024
        caption = (
            f"📊 Database\n\n"
            f"📅 `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
            f"👥 Users: `{len(active_users)}`\n"
            f"🛡️ Admins: `{len(admin_ids)}`\n"
            f"📁 File Records: `{sum(len(f) for f in user_files.values())}`\n"
            f"📦 Size: `{size_kb:.2f} KB`"
        )
        db_name = f"bot_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        tmp = os.path.join(tempfile.gettempdir(), db_name)
        shutil.copy2(DATABASE_PATH, tmp)
        try:
            with open(tmp, 'rb') as f:
                bot.send_document(call.message.chat.id, f,
                                  visible_file_name=db_name, caption=caption, parse_mode='Markdown')
        finally:
            try:
                os.remove(tmp)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"download_db: {e}", exc_info=True)
        bot.send_message(call.message.chat.id, f"❌ {e}", parse_mode='Markdown')


def backup_info_callback(call):
    bot.answer_callback_query(call.id)
    try:
        backups = sorted(
            glob.glob(os.path.join(BACKUP_DIR, 'hosting_backup_*.zip')),
            key=os.path.getmtime, reverse=True)
        if not backups:
            text = "📦 Backup Info\n\n❌ No backups yet.\nPress '📦 Backup Now' to create."
        else:
            lines = ["📦 Backup Info\n"]
            lines.append(f"🔄 Auto: {'✅ ON' if AUTO_BACKUP_ENABLED else '❌ OFF'}")
            lines.append(f"⏱️ Every: `{AUTO_BACKUP_INTERVAL_HOURS}h`")
            lines.append(f"📁 Keep: `{AUTO_BACKUP_KEEP}`\n")
            lines.append(f"📚 Recent ({len(backups)}):\n")
            for bpath in backups[:5]:
                name = os.path.basename(bpath)
                size_mb = os.path.getsize(bpath) / (1024 * 1024)
                mtime = datetime.fromtimestamp(os.path.getmtime(bpath))
                lines.append(
                    f"• `{name[:32]}...`\n  📦 {size_mb:.2f} MB | 📅 {mtime.strftime('%m-%d %H:%M')}")
            if len(backups) > 5:
                lines.append(f"\n... +{len(backups) - 5}")
            text = "\n".join(lines)
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.row(
            types.InlineKeyboardButton("📦 Backup Now", callback_data="backup_now"),
            types.InlineKeyboardButton("📥 Download DB", callback_data="download_db"))
        markup.row(types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel"))
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                                  reply_markup=markup, parse_mode='Markdown')
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=markup, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"backup_info: {e}", exc_info=True)


def restore_info_callback(call):
    bot.answer_callback_query(call.id)
    text = (
        "♻️ Restore Guide\n\n"
        "Step 1: Send `/restore`\n"
        "Step 2: Send your backup file (.zip / .db)\n"
        "Step 3: Bot will auto-restore\n"
        "Step 4: Restart the server\n\n"
        f"📁 Safety Backup:\n`{SAFETY_DIR}/`\n\n"
        "⚠️ Safety backup is taken before restore.\n"
        "📦 Dependencies are auto-installed when you start scripts."
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel"))
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='Markdown')
    except Exception:
        bot.send_message(call.message.chat.id, text, reply_markup=markup, parse_mode='Markdown')

# =============================================================================
# CLEANUP + ZOMBIE
# =============================================================================
def cleanup():
    logger.warning("Shutting down. Cleaning child processes...")
    for sk in list(bot_scripts.keys()):
        info = bot_scripts.get(sk)
        if info:
            kill_process_tree(info)


atexit.register(cleanup)
_polling_thread = None
_polling_stop = threading.Event()


def cleanup_zombie_processes():
    try:
        current_pid = os.getpid()
        known_pids = set()
        for info in bot_scripts.values():
            proc = info.get('process')
            if proc and hasattr(proc, 'pid'):
                known_pids.add(proc.pid)
        if DEPS_INSTALLING:
            return
        known_pids |= _descendant_pids(known_pids)
        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd']):
            try:
                pid = proc.info['pid']
                if pid in (current_pid, os.getppid()):
                    continue
                if pid in known_pids:
                    continue
                cwd = proc.info.get('cwd') or ''
                if UPLOAD_BOTS_DIR in cwd:
                    logger.warning(f"Killing zombie {pid}")
                    try:
                        proc.terminate()
                        try:
                            proc.wait(timeout=2)
                        except psutil.TimeoutExpired:
                            proc.kill()
                    except Exception:
                        pass
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    except Exception as e:
        logger.error(f"zombie: {e}")


def start_zombie_cleanup_thread():
    def _loop():
        while not _polling_stop.is_set():
            _polling_stop.wait(300)
            if _polling_stop.is_set():
                break
            try:
                cleanup_zombie_processes()
            except Exception as e:
                logger.error(f"zombie loop: {e}")

    threading.Thread(target=_loop, name="ZombieCleanup", daemon=True).start()
    logger.info("🧹 Zombie cleanup thread started.")

# =============================================================================
# POLLING & AUTO-START ON BOOT
# =============================================================================
def auto_start_scripts_on_boot():
    logger.info("Checking for auto-start scripts on boot...")
    started = 0

    class FakeMsg:
        class Chat:
            id = OWNER_ID
        class FromUser:
            id = OWNER_ID
        chat = Chat()
        from_user = FromUser()
        message_id = 0

    def _start_one(uid, f):
        nonlocal started
        try:
            folder = get_upload_folder(uid, f['file_id'])
            fpath = os.path.join(folder, f['file_name'])
            if not os.path.exists(fpath):
                return
            if AUTO_INSTALL_DEPS:
                install_dependencies_if_needed(uid, f['file_id'], uid)
            if f['file_type'] == 'py':
                run_script(fpath, uid, folder, f['file_name'], f['file_id'], _UserMsg(uid))
            else:
                run_js_script(fpath, uid, folder, f['file_name'], f['file_id'], _UserMsg(uid))
            started += 1
        except Exception as e:
            logger.error(f"auto_start boot: {e}")

    threads = []
    for uid, files in list(user_files.items()):
        for f in files:
            if f.get('auto_start') and f['file_type'] in ('py', 'js'):
                t = threading.Thread(target=_start_one, args=(uid, f), daemon=True)
                t.start()
                threads.append(t)
                time.sleep(0.5)
    for t in threads:
        t.join(timeout=15)
    logger.info(f"Auto-started {started} scripts on boot.")


def _polling_loop():
    logger.info("🚀 Polling starting...")
    try:
        bot.remove_webhook()
        logger.info("✅ Webhook removed.")
    except Exception as e:
        logger.warning(f"remove_webhook: {e}")
    _polling_stop.wait(2)
    failures = 0
    max_backoff = 120
    while not _polling_stop.is_set():
        try:
            bot.infinity_polling(
                logger_level=logging.INFO,
                timeout=25,
                long_polling_timeout=20,
                skip_pending=_skip_pending_once(),
            )
            failures = 0
        except requests.exceptions.ReadTimeout:
            failures += 1
            wait = min(5 * failures, max_backoff)
            logger.warning(f"⏱️ ReadTimeout #{failures}. Retry {wait}s...")
            _polling_stop.wait(wait)
        except requests.exceptions.ConnectionError as ce:
            failures += 1
            wait = min(15 * failures, max_backoff)
            logger.error(f"🌐 ConnErr: {ce}. Retry {wait}s...")
            _polling_stop.wait(wait)
        except telebot.apihelper.ApiTelegramException as ae:
            s = str(ae).lower()
            if "webhook" in s or "409" in s:
                try:
                    bot.remove_webhook()
                except Exception:
                    pass
                _polling_stop.wait(3)
            elif "429" in s or "too many" in s:
                logger.warning("⚠️ Rate limited. 30s...")
                _polling_stop.wait(30)
            else:
                failures += 1
                wait = min(10 * failures, max_backoff)
                logger.error(f"API err: {ae}. Retry {wait}s...")
                _polling_stop.wait(wait)
        except Exception as e:
            failures += 1
            wait = min(30 * failures, max_backoff)
            logger.critical(f"💥 #{failures}: {e}. Retry {wait}s...", exc_info=True)
            _polling_stop.wait(wait)
    logger.warning("Polling stopped.")


def start_hosting_bot_in_thread():
    global _polling_thread
    if _polling_thread is not None and _polling_thread.is_alive():
        logger.info("Already running.")
        return _polling_thread
    _polling_stop.clear()
    _polling_thread = threading.Thread(target=_polling_loop, name="HostingBotPolling", daemon=True)
    _polling_thread.start()
    logger.info(f"✅ Started: {_polling_thread.name}")
    start_zombie_cleanup_thread()
    start_auto_backup_thread()
    start_power_threads()
    return _polling_thread


def stop_hosting_bot():
    global _polling_thread
    _polling_stop.set()
    if _polling_thread and _polling_thread.is_alive():
        _polling_thread.join(timeout=5)
    logger.info("Stop signalled.")

# =============================================================================
# MAIN
# =============================================================================
if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info("🤖 Hosting Bot — Ultimate Professional Edition (FINAL + POWER PACK)")
    logger.info(f"🐍 Python: {sys.version.split()[0]}")
    logger.info(f"🔧 Base Dir: {BASE_DIR}")
    logger.info(f"📁 Persistent Dir: {PERSISTENT_DIR}")
    logger.info(f"📁 Upload Dir: {UPLOAD_BOTS_DIR}")
    logger.info(f"📊 Data Dir: {IROTECH_DIR}")
    logger.info(f"💾 Backup Dir: {BACKUP_DIR}")
    logger.info(f"🔑 Owner ID: {OWNER_ID}")
    logger.info(f"🛡️ Admins: {admin_ids}")
    logger.info(f"🔄 Auto Backup: {'ON' if AUTO_BACKUP_ENABLED else 'OFF'} (every {AUTO_BACKUP_INTERVAL_HOURS}h)")
    logger.info(f"🔄 Auto Restart: {'ON' if AUTO_RESTART_ENABLED else 'OFF'} (max {AUTO_RESTART_MAX_RETRIES}, cooldown {AUTO_RESTART_COOLDOWN}s)")
    logger.info(f"📦 Auto Install Deps: {'ON' if AUTO_INSTALL_DEPS else 'OFF'}")
    logger.info(f"🌐 Port Range: {PORT_RANGE_START}-{PORT_RANGE_END}")
    logger.info("=" * 50)

    init_db()
    init_power_db()
    load_data()
    set_bot_commands()
    logger.info(f"⚡ Power Pack: scan={'ON' if SECURITY_SCAN_ENABLED else 'OFF'}, "
                f"mem-limit={MAX_SCRIPT_MEMORY_MB}MB, rate={RATE_LIMIT_MSGS}/{RATE_LIMIT_WINDOW}s, "
                f"limits free={FREE_USER_LIMIT} premium={SUBSCRIBED_USER_LIMIT}")

    auto_start_scripts_on_boot()

    start_hosting_bot_in_thread()
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        logger.info("Interrupted.")
    finally:
        stop_hosting_bot()
        cleanup()