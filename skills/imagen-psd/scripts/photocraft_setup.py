#!/usr/bin/env python3
"""Discover PhotoCraft and start a local, authenticated visible MCP bridge."""
import argparse
import csv
import importlib.util
import json
import os
import platform
import queue
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

RELEASES = 'https://github.com/storytold/photocraft/releases/latest'
GUIDE = 'https://github.com/storytold/photocraft/blob/main/docs/mcp.md'
CONFIG_NAMES = ('imagen-psd', 'photocraft-layered-rebuild')

def candidates(system, env, home):
    app, cli = [], []
    if system == 'Darwin':
        for root in ('/Applications', str(Path(home) / 'Applications')):
            base = Path(root) / 'PhotoCraft.app' / 'Contents' / 'MacOS'
            app += [str(base / 'PhotoCraft'), str(base / 'photocraft')]
            cli += [str(base / 'photocraft-cli')]
    elif system == 'Windows':
        import ntpath
        for root in (env.get('LOCALAPPDATA'), env.get('ProgramFiles'), env.get('ProgramFiles(x86)')):
            if root:
                base = ntpath.join(root, 'Programs', 'ArtCraft', 'PhotoCraft') if root == env.get('LOCALAPPDATA') else ntpath.join(root, 'ArtCraft', 'PhotoCraft')
                app += [ntpath.join(base, x) for x in ('PhotoCraft.exe', 'photocraft.exe')]
                cli += [ntpath.join(base, 'photocraft-cli.exe')]
    return app, cli

def default_config_candidates(system, env, home):
    if system == 'Darwin':
        base = Path(home) / 'Library' / 'Application Support'
    elif system == 'Windows':
        base = Path(env.get('APPDATA', home))
    else:
        base = Path(home) / '.config'
    return [base / name / 'config.json' for name in CONFIG_NAMES]

def default_config(system, env, home):
    paths = default_config_candidates(system, env, home)
    for path in paths:
        if path.exists():
            return path
    return paths[0]

def check_dependencies():
    py_ver = '.'.join(str(x) for x in sys.version_info[:3])
    py_ok = sys.version_info >= (3, 9)
    pillow_ok = importlib.util.find_spec('PIL') is not None
    return {'python': py_ver, 'python_ok': py_ok, 'pillow': pillow_ok}

def install_missing_python_deps(deps):
    installed = []
    if not deps.get('pillow'):
        p = subprocess.run([sys.executable, '-m', 'pip', 'install', 'Pillow'], text=True, encoding='utf-8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
        if p.returncode != 0:
            raise RuntimeError('自动安装 Pillow 失败: ' + p.stdout.strip()[-300:])
        installed.append('Pillow')
    return installed

def run_text(args):
    p = subprocess.run(args, text=True, encoding='utf-8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
    if p.returncode:
        raise RuntimeError('command failed: ' + Path(args[0]).name)
    return p.stdout

def version(path):
    text = run_text([path, '--version']).strip()
    found = re.search(r'\b\d+\.\d+\.\d+(?:[-+][\w.-]+)?', text)
    return found.group(0) if found else None

def resolve_file(explicit, config_value, env_value, paths, command):
    # An explicit override is authoritative; never silently substitute another app.
    override = explicit or env_value or config_value
    if override:
        return str(Path(override).expanduser().resolve()) if Path(override).expanduser().is_file() else None
    for candidate in paths + [shutil.which(command)]:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate).resolve())
    return None

def inspect(args):
    system = platform.system()
    if system not in ('Darwin', 'Windows'):
        return {'status': 'unsupported', 'system': system, 'message': '目前仅提供 macOS 和 Windows 流程。'}
    config_path = Path(args.config).expanduser() if args.config else default_config(system, os.environ, Path.home())
    config = {}
    if config_path.exists():
        try:
            config = json.loads(config_path.read_text(encoding='utf-8'))
            if not isinstance(config, dict):
                raise ValueError('config must be an object')
        except (ValueError, OSError) as e:
            return {'status': 'invalid_config', 'message': str(e), 'config': str(config_path)}
    deps = check_dependencies()
    if getattr(args, 'install_deps', False) and not deps['pillow']:
        installed = install_missing_python_deps(deps)
        deps = check_dependencies()
        deps['auto_installed'] = installed
    apps, clis = candidates(system, os.environ, Path.home())
    app = resolve_file(args.app, config.get('app'), os.getenv('PHOTOCRAFT_APP'), apps, 'photocraft')
    cli = resolve_file(args.cli, config.get('cli'), os.getenv('PHOTOCRAFT_CLI'), clis, 'photocraft-cli')
    result = {'status': 'missing', 'system': system, 'architecture': platform.machine(), 'app': app, 'cli': cli,
              'dependencies': deps, 'install_url': RELEASES, 'guide_url': GUIDE, 'config': str(config_path)}
    if not deps['pillow']:
        result['missing_python_deps'] = ['Pillow']
        result['install_deps_command'] = f'{sys.executable} -m pip install Pillow'
    if not app or not cli:
        result['message'] = '未找到桌面程序或配套 CLI；请从官方发布页按系统与架构安装，或显式提供路径。'
        return result
    try:
        av, cv = version(app), version(cli)
        if not av or not cv:
            result.update(status='unknown_version', message='不能确认程序版本；请检查可执行文件。')
            return result
        result.update(app_version=av, cli_version=cv)
        if av != cv:
            result.update(status='version_mismatch', message='桌面程序和 CLI 版本不同，请使用同版本配套程序。')
            return result
        ah, ch = run_text([app, '--help']), run_text([cli, 'mcp', '--help'])
        required_a = ('--control', '--control-token-file', '--automation-read-root', '--automation-write-root')
        required_c = ('--bridge', '--control-token-file')
        if not all(x in ah for x in required_a) or not all(x in ch for x in required_c):
            result.update(status='unsupported_bridge', message='本版本没有检测到所需桥接参数，查阅对应版本官方指南。')
            return result
        result.update(status='available', separate_instance_flag='--new-instance' in ah)
    except (OSError, subprocess.SubprocessError, RuntimeError) as e:
        result.update(status='error', message=str(e))
    return result

def secure_directory():
    directory = Path(tempfile.mkdtemp(prefix='photocraft-bridge-'))
    if platform.system() == 'Windows':
        # Restrict inherited permissions before the app creates its token.
        try:
            output = run_text(['whoami', '/user', '/fo', 'csv', '/nh'])
            sid = next((v for row in csv.reader(output.splitlines()) for v in row if re.fullmatch(r'S-1-[0-9-]+', v)), None)
            if not sid:
                raise RuntimeError('无法确定当前用户 SID')
            subprocess.run(['icacls', str(directory), '/inheritance:r', '/grant:r', '*' + sid + ':(OI)(CI)F', '*S-1-5-18:(OI)(CI)F'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except Exception:
            shutil.rmtree(directory, ignore_errors=True)
            raise
    else:
        os.chmod(directory, 0o700)
    return directory

def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]

class MCP:
    def __init__(self, command):
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', bufsize=1)
        self.lines = queue.Queue()
        def reader():
            for line in self.process.stdout:
                self.lines.put(line)
            self.lines.put(None)
        threading.Thread(target=reader, daemon=True).start()
        self.counter = 0
    def send(self, obj):
        self.process.stdin.write(json.dumps(obj, ensure_ascii=False) + '\n')
        self.process.stdin.flush()
    def call(self, method, params, timeout=15):
        self.counter += 1
        ident = self.counter
        self.send({'jsonrpc': '2.0', 'id': ident, 'method': method, 'params': params})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=max(.01, deadline - time.monotonic()))
            except queue.Empty:
                break
            if line is None:
                raise RuntimeError('MCP 进程退出')
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get('id') == ident:
                if 'error' in obj:
                    raise RuntimeError(str(obj['error']))
                return obj.get('result', {})
        raise RuntimeError('MCP 响应超时；不能据此认定写操作未执行。')
    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()

def start(args, info):
    readroot, writeroot = Path(args.read_root).expanduser().resolve(), Path(args.write_root).expanduser().resolve()
    if not readroot.is_dir() or not writeroot.is_dir():
        raise ValueError('读写目录必须是已存在的文件夹。')
    directory = secure_directory()
    token = directory / 'control-token'
    port = free_port()
    cmd = [info['app']]
    if info['system'] == 'Windows' and info['separate_instance_flag']:
        cmd.append('--new-instance')
    cmd += ['--control', str(port), '--control-token-file', str(token), '--automation-read-root', str(readroot), '--automation-write-root', str(writeroot)]
    flags = {'stdin': subprocess.DEVNULL, 'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL}
    if info['system'] == 'Windows':
        flags['creationflags'] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        flags['start_new_session'] = True
    app = subprocess.Popen(cmd, **flags)
    bridge = [info['cli'], 'mcp', '--bridge', '127.0.0.1:' + str(port), '--control-token-file', str(token)]
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        if app.poll() is not None:
            raise RuntimeError('新窗口启动后退出；请检查已有实例，未关闭任何已有窗口。')
        if token.is_file():
            try:
                with socket.create_connection(('127.0.0.1', port), timeout=.3):
                    break
            except OSError:
                pass
        time.sleep(.2)
    else:
        raise RuntimeError('启动超时；窗口可能仍在运行，请检查后再试。')
    session = MCP(bridge)
    try:
        session.call('initialize', {'protocolVersion': '2024-11-05', 'capabilities': {}, 'clientInfo': {'name': 'photocraft-setup', 'version': '1.0'}})
        session.send({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        tools = session.call('tools/list', {})
        names = [x['name'] for x in tools.get('tools', [])]
        if 'ui_inspect' not in names:
            raise RuntimeError('当前 MCP 不提供 ui_inspect，无法证明连接到可见窗口。')
        state = session.call('tools/call', {'name': 'ui_inspect', 'arguments': {}})
        if state.get('isError'):
            raise RuntimeError('ui_inspect 失败，无法验证可见窗口。')
        try:
            snapshot = json.loads(next(c['text'] for c in state.get('content', []) if c.get('type') == 'text'))
            if not isinstance(snapshot.get('session'), dict) or not isinstance(snapshot.get('window'), dict):
                raise ValueError('缺少窗口或会话信息')
        except (StopIteration, KeyError, ValueError, TypeError):
            raise RuntimeError('ui_inspect 未返回可识别的窗口和会话状态。')
    finally:
        session.close()
    return {'status': 'ready', 'system': info['system'], 'app_version': info['app_version'], 'cli_version': info['cli_version'],
            'pid': app.pid, 'session_dir': str(directory), 'connection': {'command': bridge[0], 'args': bridge[1:]},
            'verified': ['MCP 初始化', 'ui_inspect 成功'],
            'place': '未测试：实际操作前在临时测试文档中验证；拒绝时使用复制粘贴回退。'}

def main():
    parser = argparse.ArgumentParser(description='检测环境与 PhotoCraft，可选安装缺失的 Python 依赖，或启动受控可见 MCP 会话。')
    parser.add_argument('--app'); parser.add_argument('--cli'); parser.add_argument('--config')
    sub = parser.add_subparsers(dest='action', required=True)
    chk = sub.add_parser('check')
    chk.add_argument('--install-deps', action='store_true', help='检测到缺少 Pillow 等 Python 依赖时自动调用 pip 安装')
    launch = sub.add_parser('start'); launch.add_argument('--read-root', required=True); launch.add_argument('--write-root', required=True)
    args = parser.parse_args()
    try:
        info = inspect(args)
        if args.action == 'start' and info['status'] == 'available':
            info = start(args, info)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
        info = {'status': 'error', 'message': str(e)}
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0 if info['status'] in ('available', 'ready') else 1

if __name__ == '__main__':
    sys.exit(main())
