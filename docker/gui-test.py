"""可重复的 GUI 封装回归；真实浏览器和外层 wrapper 生命周期另行验收。"""
import json
import importlib.util
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import threading


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def alive(pid):
    try:
        state = Path(f'/proc/{pid}/stat').read_text().split(') ')[1].split()[0]
        return state != 'Z'
    except FileNotFoundError:
        return False


def session(mode, root, ports=None, iteration=0):
    port, vnc = ports or (free_port(), free_port())
    while port == vnc:
        vnc = free_port()
    geometry = '1200x768' if mode == 'geometry-min' else '1440x900'
    width, height = map(int, geometry.split('x'))
    outdir = root / ('output with space' + str(iteration))
    display = ':' + str(100 + os.getpid() % 8000)
    lock = Path('/tmp/.X' + display[1:] + '-lock')
    endpoint = Path('/tmp/.X11-unix/X' + display[1:])
    argv = ['fastqc-gui', '--outdir', str(outdir),
            '--display', display, '--port', str(port), '--vnc-port', str(vnc), '--startup-timeout', '30',
            '--geometry', geometry]
    env = os.environ.copy()
    held = None
    sentinel = None
    if mode == 'port-occupied':
        held = socket.socket()
        held.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        held.bind(('127.0.0.1', port))
        held.listen()
    if mode == 'endpoint-occupied':
        sentinel = root / 'sentinel'
        sentinel.write_text('do not delete')
        lock.symlink_to(sentinel)
    if mode == 'wm-start-fail':
        bindir = root / 'bin'
        bindir.mkdir()
        mock = bindir / 'openbox'
        mock.write_text('#!/bin/sh\nexit 19\n')
        mock.chmod(0o700)
        env['PATH'] = str(bindir) + ':' + env['PATH']
    log = root / (mode + '-' + str(iteration) + '.log')
    with log.open('w') as output:
        child = subprocess.Popen(argv, stdout=output, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    deadline = time.monotonic() + 45
    ready = False
    injected = False
    session_root = None
    try:
        while time.monotonic() < deadline:
            text = log.read_text()
            for line in text.splitlines():
                if 'starting; logs: ' in line:
                    session_root = Path(line.split('starting; logs: ')[1])
            ready = 'fastqc-gui: ready;' in text
            if not injected and mode in ('early', 'early-term') and session_root and (session_root / 'processes.json').exists():
                child.send_signal(signal.SIGTERM if mode == 'early-term' else signal.SIGINT)
                injected = True
            elif not injected and ready and mode in ('session', 'term', 'hup', 'restart', 'geometry-min'):
                if ready:
                    if mode == 'restart':
                        # 正常浏览器页面读取由服务端先关闭，留下真实 TIME_WAIT。
                        with socket.create_connection(('127.0.0.1', port), timeout=3) as client:
                            client.sendall(b'GET /vnc.html HTTP/1.0\r\nHost: localhost\r\n\r\n')
                            page = b''
                            while True:
                                chunk = client.recv(65536)
                                if not chunk:
                                    break
                                page += chunk
                        assert b'noVNC' in page
                        states = [line.split()[3] for line in Path('/proc/net/tcp').read_text().splitlines()[1:]
                                  if int(line.split()[1].split(':')[1], 16) == port]
                        assert '06' in states, 'restart fixture must exercise actual TIME_WAIT'
                    child.send_signal(signal.SIGHUP if mode == 'hup' else signal.SIGINT if mode == 'session' else signal.SIGTERM)
                    injected = True
            elif not injected and ready and mode == 'wm-stop-fail':
                pids = json.loads((session_root / 'processes.json').read_text())
                os.kill(pids['wm'], signal.SIGTERM)
                injected = True
            elif not injected and ready and mode == 'xvfb-forced':
                pids = json.loads((session_root / 'processes.json').read_text())
                os.kill(pids['xvfb'], signal.SIGSTOP)
                child.send_signal(signal.SIGTERM)
                injected = True
            if child.poll() is not None:
                break
            time.sleep(0.025)
        assert child.poll() is not None, 'deadline exceeded: ' + log.read_text()
        text = log.read_text()
        print(text, flush=True)
        expected = 130 if mode in ('session', 'early') else 143 if mode in ('term', 'early-term', 'xvfb-forced', 'hup', 'restart', 'geometry-min') else 1
        assert child.returncode == expected, (child.returncode, expected)
        assert 'stopped; owned process groups' in text
        if mode in ('wm-start-fail', 'port-occupied', 'endpoint-occupied', 'early', 'early-term'):
            assert not ready, text
        else:
            assert ready and text.index('starting;') < text.index('ready;'), text
        if mode.startswith('wm-'):
            assert 'wm exited' in text
        if session_root:
            assert session_root.stat().st_mode & 0o777 == 0o700
            procfile = session_root / 'processes.json'
            if procfile.exists():
                pids = json.loads(procfile.read_text())
                assert not any(alive(pid) for pid in pids.values()), pids
            # fontconfig 会在私有 cache 内显式 mkdir(0755)。安全边界是不可遍历的
            # 0700 会话根及各 XDG 根，不把第三方内部目录模式误报为公开泄漏。
            for name in ('home', 'config', 'cache', 'runtime', 'tmp', 'web'):
                item = session_root / name
                if item.exists():
                    assert item.stat().st_mode & 0o077 == 0, str(item)
            if ready:
                geom = json.loads((session_root / 'geometry.json').read_text())
                assert int(geom['WIDTH']) == width - 32 and int(geom['HEIGHT']) == height - 88
                assert int(geom['WIDTH']) * int(geom['HEIGHT']) > width * height * 0.8
                assert 0 <= int(geom['X']) <= 40 and 32 <= int(geom['Y']) <= 88
                assert int(geom['X']) + int(geom['WIDTH']) <= width
                assert int(geom['Y']) + int(geom['HEIGHT']) <= height
        if sentinel:
            assert lock.is_symlink() and sentinel.read_text() == 'do not delete'
        else:
            assert not os.path.lexists(lock) and not os.path.lexists(endpoint)
        print(mode + ': lifecycle, private paths, geometry and cleanup PASS')
        return port, vnc
    finally:
        if child.poll() is None:
            child.send_signal(signal.SIGTERM)
            try:
                child.wait(timeout=6)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
        if held:
            held.close()
        if sentinel and lock.is_symlink() and lock.resolve() == sentinel:
            lock.unlink()


if __name__ == '__main__':
    import tempfile
    mode = sys.argv[1]
    if mode == 'ordinary-user':
        if os.geteuid() == 0:
            os.setgroups([])
            os.setgid(23456)
            os.setuid(23456)
        assert os.geteuid() != 0
        print('ordinary-user uid=' + str(os.geteuid()), flush=True)
        mode = 'session'
    root = Path(tempfile.mkdtemp(prefix='fastqc-gui-test-'))
    if mode == 'rfb-negative':
        spec = importlib.util.spec_from_file_location('rfb', '/usr/local/libexec/fastqc/rfb-probe.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with socket.socket() as server:
            server.bind(('127.0.0.1', 0))
            server.listen()
            port = server.getsockname()[1]
            def fake():
                with server.accept()[0] as client:
                    client.sendall(b'RFB 003.008\n')
                    time.sleep(0.4)
            thread = threading.Thread(target=fake)
            thread.start()
            start = time.monotonic()
            try:
                module.probe(port, 1440, 900, timeout=0.2)
            except (OSError, ValueError):
                assert time.monotonic() - start < 1
            else:
                raise AssertionError('greeting-only server was treated as ready')
            thread.join()
        print('incomplete RFB handshake fails within deadline PASS')
    elif mode == 'restart':
        ports = session(mode, root, iteration=0)
        session(mode, root, ports=ports, iteration=1)
        print('same HTTP/VNC ports and display immediate restart after real HTTP TIME_WAIT PASS')
    elif mode == 'geometry-invalid':
        for geometry in ('1024x768', '1199x768', '1200x767', '3841x900', '1440x2161'):
            start = time.monotonic()
            result = subprocess.run(['fastqc-gui', '--geometry', geometry, '--outdir', str(root/'must-not-exist')], capture_output=True, text=True, timeout=5)
            assert result.returncode == 2 and 'desktop bounds: width 1200..3840' in result.stderr
            assert 'starting;' not in result.stdout and not (root/'must-not-exist').exists()
            assert time.monotonic() - start < 5
        print('invalid desktop bounds rejected before session creation PASS')
    else:
        session(mode, root)
