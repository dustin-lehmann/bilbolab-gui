"""
Test of the shutdown callbacks (bilbolab_gui/utils/exit.py). Each case runs in a process of its own, which sends
itself a real signal where the case needs one.

    python tests/test_exit.py
    python tests/test_exit.py /path/to/other/exit.py     # also check that it cooperates with another copy

Every case runs twice: as it is, and with the signal module reduced to what Windows has (no SIGHUP, SIGALRM,
setitimer, ...). That checks the code paths for Windows; the delivery of signals there is not simulated.
"""
import os
import subprocess
import sys
import textwrap
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PACKAGE_EXIT = os.path.join(ROOT, 'bilbolab_gui', 'utils', 'exit.py')
OTHER_EXIT = sys.argv[1] if len(sys.argv) > 1 else PACKAGE_EXIT   # a second copy, loaded under another name

WINDOWS_SIGNALS = """
import signal
for name in ('SIGHUP', 'SIGALRM', 'SIGUSR1', 'SIGUSR2', 'SIGQUIT', 'SIGKILL', 'SIGPIPE', 'SIGCHLD', 'setitimer',
             'getitimer', 'ITIMER_REAL', 'alarm', 'pause', 'siginterrupt'):
    if hasattr(signal, name):
        delattr(signal, name)
"""

PRELUDE = f"""
import importlib.util, os, signal, sys, threading, time
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module; spec.loader.exec_module(module)
    return module
def note(text):
    print(text, flush=True)
PACKAGE, OTHER = {PACKAGE_EXIT!r}, {OTHER_EXIT!r}
"""

WARNING = ('[exit] The program has its own handler for SIGINT and it is left in place. Registered shutdown '
           'callbacks run on a normal exit, or when that handler calls run_exit_callbacks().')

CASES = {
    'Ctrl-C runs the callbacks, highest priority first': ("""
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('low'), priority=1)
        ex.register_exit_callback(lambda: note('high'), priority=10)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2); note('not reached')
    """, ['high', 'low'], 0),

    'SIGTERM as well': ("""
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('cleanup'))
        os.kill(os.getpid(), signal.SIGTERM); time.sleep(2); note('not reached')
    """, ['cleanup'], 0),

    'two copies share one list (package imported first)': ("""
        package = load('exit_package', PACKAGE)
        other = load('exit_other', OTHER)
        package.register_exit_callback(lambda: note('gui closed'), priority=1)
        other.register_exit_callback(lambda: note('robot safe'), priority=100)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, ['robot safe', 'gui closed'], 0),

    'two copies share one list (other copy imported first)': ("""
        other = load('exit_other', OTHER)
        package = load('exit_package', PACKAGE)
        other.register_exit_callback(lambda: note('robot safe'), priority=100)
        package.register_exit_callback(lambda: note('gui closed'), priority=1)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, ['robot safe', 'gui closed'], 0),

    'importing installs nothing': ("""
        ex = load('exit_a', PACKAGE)
        note('default' if signal.getsignal(signal.SIGINT) is signal.default_int_handler else 'replaced')
    """, ['default'], 0),

    'a handler of the program is not replaced': ("""
        def own(signum, frame):
            note('own handler'); os._exit(0)
        signal.signal(signal.SIGINT, own)
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('gui closed'))
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, [WARNING, 'own handler'], 0),

    'a handler of the program can run the callbacks': ("""
        ex = load('exit_a', PACKAGE)
        def own(signum, frame):
            note('robot safe'); ex.run_exit_callbacks(); os._exit(0)
        signal.signal(signal.SIGINT, own)
        ex.register_exit_callback(lambda: note('gui closed'))
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, [WARNING, 'robot safe', 'gui closed'], 0),

    'an error is reported and the next callback still runs': ("""
        ex = load('exit_a', PACKAGE)
        def broken(): raise ValueError('motor driver gone')
        ex.register_exit_callback(broken, priority=2)
        ex.register_exit_callback(lambda: note('next'), priority=1)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, ['[exit] broken failed: ValueError: motor driver gone', 'next'], 0),

    'a slow callback is cut off after its time': ("""
        ex = load('exit_a', PACKAGE)
        ex.CALLBACK_TIMEOUT = 0.5
        def slow(): time.sleep(30)
        ex.register_exit_callback(slow, priority=2)
        ex.register_exit_callback(lambda: note('next'), priority=1)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(5)
    """, ['[exit] slow did not finish within 0.5 s; going on without it', 'next'], 0),

    'all callbacks together are limited too': ("""
        ex = load('exit_a', PACKAGE)
        ex.CALLBACK_TIMEOUT, ex.TOTAL_TIMEOUT = 0.6, 1.0
        def slow(): time.sleep(30)
        ex.register_exit_callback(slow, priority=3)
        ex.register_exit_callback(slow, priority=2)
        ex.register_exit_callback(lambda: note('last'), priority=1)
        os.kill(os.getpid(), signal.SIGINT); time.sleep(5)
    """, ['[exit] slow did not finish within 0.6 s; going on without it',
          '[exit] slow did not finish within 0.4 s; going on without it',
          '[exit] no time left (1 s for all): <lambda> was not called'], 0),

    'a normal end runs them and keeps the exit code': ("""
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('cleanup'))
        sys.exit(3)
    """, ['cleanup'], 3),

    'exit_program from another thread': ("""
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('cleanup'))
        threading.Thread(target=lambda: ex.exit_program(5)).start(); time.sleep(5)
    """, ['cleanup'], 5),

    'they run only once': ("""
        ex = load('exit_a', PACKAGE)
        ex.register_exit_callback(lambda: note('cleanup'))
        ex.run_exit_callbacks()
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, ['cleanup'], 0),

    'the callback of a deleted object is not called': ("""
        ex = load('exit_a', PACKAGE)
        class Robot:
            def stop(self): note('stopped')
        robot = Robot(); ex.register_exit_callback(robot.stop); del robot
        ex.register_exit_callback(lambda: note('other'))
        os.kill(os.getpid(), signal.SIGINT); time.sleep(2)
    """, ['other'], 0),
}


def run(code, windows=False):
    script = (WINDOWS_SIGNALS if windows else '') + PRELUDE + textwrap.dedent(code)
    t0 = time.time()
    result = subprocess.run([sys.executable, '-c', script], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, timeout=30)
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    return lines, result.returncode, time.time() - t0


failures = []
for windows in (False, True):
    for title, (code, expected, code_expected) in CASES.items():
        title = f"{'[windows signals] ' if windows else ''}{title}"
        lines, returncode, seconds = run(code, windows)
        ok = lines == expected and returncode == code_expected
        print(f"{'ok  ' if ok else 'FAIL'} {title}  ({seconds:.1f} s)")
        if not ok:
            print(f"     expected {expected} and exit code {code_expected}")
            print(f"     got      {lines} and exit code {returncode}")
            failures.append(title)

print('\nexit test', 'passed' if not failures else f'FAILED: {len(failures)}')
sys.exit(1 if failures else 0)
