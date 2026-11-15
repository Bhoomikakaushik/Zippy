"""Battery, CPU and RAM status on Windows, read through the Win32 API (ctypes, no extra package)."""
import ctypes
import time

from jarvis.config import CPU_SAMPLE_SECS


class PowerStatus(ctypes.Structure):
    _fields_ = [("ac", ctypes.c_ubyte), ("flag", ctypes.c_ubyte), ("percent", ctypes.c_ubyte),
                ("saver", ctypes.c_ubyte), ("seconds_left", ctypes.c_uint),
                ("seconds_full", ctypes.c_uint)]


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_uint), ("load", ctypes.c_uint),
                ("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong),
                ("total_page", ctypes.c_ulonglong), ("free_page", ctypes.c_ulonglong),
                ("total_virtual", ctypes.c_ulonglong), ("free_virtual", ctypes.c_ulonglong),
                ("free_extended", ctypes.c_ulonglong)]


def kernel32():
    return ctypes.windll.kernel32


def battery():
    s = PowerStatus()
    kernel32().GetSystemPowerStatus(ctypes.byref(s))
    if s.flag == 128 or s.percent == 255:
        return "This computer has no battery."
    text = f"Battery is at {s.percent} percent"
    if s.ac == 1:
        return text + (", and charging." if s.percent < 100 else ", fully charged.")
    if s.seconds_left != 0xFFFFFFFF:
        hours, minutes = divmod(s.seconds_left // 60, 60)
        return text + f", about {hours} hours {minutes} minutes left."
    return text + ", on battery power."


def cpu():
    idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
    k = kernel32()
    k.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    first = idle.value, kernel.value + user.value
    time.sleep(CPU_SAMPLE_SECS)
    k.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    idle_diff, total_diff = idle.value - first[0], kernel.value + user.value - first[1]
    return f"CPU usage is {round(100 * (total_diff - idle_diff) / max(total_diff, 1))} percent."


def ram():
    s = MemoryStatus()
    s.length = ctypes.sizeof(s)
    kernel32().GlobalMemoryStatusEx(ctypes.byref(s))
    gb = 1024 ** 3
    return (f"Memory usage is {s.load} percent, "
            f"{(s.total - s.free) / gb:.1f} of {s.total / gb:.1f} gigabytes in use.")


def report(topic):
    """topic: "battery", "cpu", "ram" or "status" (all three). Returns the sentence to say."""
    if topic == "status":
        return " ".join((battery(), cpu(), ram()))
    return {"battery": battery, "cpu": cpu, "ram": ram}[topic]()