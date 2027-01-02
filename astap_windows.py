"""Serialize local ASTAP runs and own their entire Windows process tree."""
import subprocess
import time
import uuid

from astap_queue import solver_turn

MUTEX = r'Global\Codex.ASTAP.Solver.v1'



def existing_astap():
    import ctypes as c
    from ctypes import wintypes as w

    class Entry(c.Structure):
        _fields_ = [('size', w.DWORD), ('usage', w.DWORD), ('pid', w.DWORD),
                    ('heap', c.c_size_t), ('module', w.DWORD), ('threads', w.DWORD),
                    ('parent', w.DWORD), ('priority', w.LONG), ('flags', w.DWORD),
                    ('name', w.WCHAR * 260)]

    kernel = c.WinDLL('kernel32', use_last_error=True)
    kernel.CreateToolhelp32Snapshot.restype = w.HANDLE
    kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [w.HANDLE, c.POINTER(Entry)]
    kernel.CloseHandle.argtypes = [w.HANDLE]
    snapshot = kernel.CreateToolhelp32Snapshot(2, 0)
    if snapshot == c.c_void_p(-1).value:
        raise c.WinError(c.get_last_error())
    try:
        entry = Entry()
        entry.size = c.sizeof(entry)
        if not kernel.Process32FirstW(snapshot, c.byref(entry)):
            raise c.WinError(c.get_last_error())
        while True:
            if entry.name.lower() in {'astap.exe','astap_cli.exe','astap_cli_old.exe'}:
                return True
            if not kernel.Process32NextW(snapshot, c.byref(entry)):
                if c.get_last_error() != 18:
                    raise c.WinError(c.get_last_error())
                return False
    finally:
        kernel.CloseHandle(snapshot)



def run_astap(args, cwd, timeout, cancel=None, notify=None):
    def check_cancel():
        if cancel is not None and cancel.is_set():
            raise InterruptedError("ASTAP wait cancelled")

    if notify:
        notify('Warte in der ASTAP-Warteschlange')
    with solver_turn("comet-tail", check_cancel):
        return _run_astap(args, cwd, timeout, cancel, notify)


def _run_astap(args, cwd, timeout, cancel=None, notify=None):
    import win32api
    import win32event
    import win32job
    import win32process

    mutex = win32event.CreateMutex(None, False, MUTEX)
    def cancelled():
        if cancel is not None and cancel.is_set():
            raise InterruptedError('ASTAP abgebrochen')
    acquired = False
    try:
        if notify:notify('Warte auf freien ASTAP-Platz')
        while True:
            cancelled()
            rc=win32event.WaitForSingleObject(mutex,500)
            if rc==258:continue
            if rc not in (0,128):raise OSError('ASTAP-Sperre nicht verfügbar')
            acquired=True
            if not existing_astap():break
            win32event.ReleaseMutex(mutex)
            acquired=False
            if cancel is not None:cancel.wait(1)
            else:time.sleep(1)
        cancelled()
        if notify:notify('ASTAP · '+('blind' if '-ra' not in args else '1°'))
        job = win32job.CreateJobObject(None, 'Codex.ASTAP.' + uuid.uuid4().hex)
        try:
            limits = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
            # KILL_ON_JOB_CLOSE applies even if the Python parent is killed.
            available = win32process.GetProcessAffinityMask(win32api.GetCurrentProcess())[0]
            first = available & -available
            rest = available ^ first
            limits['BasicLimitInformation']['Affinity'] = first | (rest & -rest)
            limits['BasicLimitInformation']['LimitFlags'] = 0x2000 | 0x10
            win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, limits)
            process, thread, _, _ = win32process.CreateProcess(
                args[0], subprocess.list2cmdline(args), None, None, False,
                subprocess.CREATE_NO_WINDOW | 4, None, str(cwd), win32process.STARTUPINFO())
            assigned = False
            try:
                win32job.AssignProcessToJobObject(job, process)
                assigned = True
                deadline = time.monotonic() + timeout
                def active():
                    return win32job.QueryInformationJobObject(
                        job, win32job.JobObjectBasicAccountingInformation)['ActiveProcesses']
                cancelled()
                win32process.ResumeThread(thread)
                while active():
                    cancelled()
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(args, timeout)
                    time.sleep(min(0.1, remaining))
                return win32process.GetExitCodeProcess(process)
            finally:
                try:
                    if assigned:
                        if active():
                            win32job.TerminateJobObject(job, 1)
                        while active():
                            time.sleep(0.05)
                    else:
                        win32api.TerminateProcess(process, 1)
                    win32event.WaitForSingleObject(process, win32event.INFINITE)
                finally:
                    thread.Close()
                    process.Close()
        finally:
            job.Close()
    finally:
        if acquired:
            win32event.ReleaseMutex(mutex)
        mutex.Close()
