#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""This computer at a glance (1.2.2): the card at the top of
Eduka-Settings → All Settings and its "Copy details" text.

The maker and model, processor, memory, storage, graphics, battery and the
system are read from /proc, /sys and /etc (and statvfs of the root file
system). No program is started and nothing needs administrator rights, so
it is quick; Eduka-Settings still reads it beside the window, not before.
"""
import os, platform, re, socket
from pathlib import Path

DMI = Path('/sys/class/dmi/id')
POWER = Path('/sys/class/power_supply')
# What firmware writes when the maker filled in nothing.
JUNK = re.compile(r'^(to be filled.*|system (product name|manufacturer|version|serial number)|default string|'
                  r'not applicable|not specified|none|o\.?e\.?m\.?|n/?a|x\.x+|0+|1\.0|123456789|0123456789|'
                  r'invalid|unknown|type1productconfigid|sku|product name|base board.*|chassis.*|'
                  r'all series|motherboard|desktop|notebook|laptop|pc)$', re.I)
SHORT_VENDOR = (('hewlett-packard', 'HP'), ('hp', 'HP'), ('asustek', 'ASUS'), ('dell', 'Dell'), ('lenovo', 'Lenovo'),
                ('acer', 'Acer'), ('micro-star', 'MSI'), ('gigabyte', 'Gigabyte'), ('toshiba', 'Toshiba'),
                ('samsung', 'Samsung'), ('fujitsu', 'Fujitsu'), ('sony', 'Sony'), ('apple', 'Apple'),
                ('microsoft', 'Microsoft'), ('huawei', 'Huawei'), ('xiaomi', 'Xiaomi'), ('google', 'Google'),
                ('intel', 'Intel'), ('asrock', 'ASRock'), ('medion', 'Medion'), ('chuwi', 'Chuwi'),
                ('innotek', 'VirtualBox'), ('qemu', 'QEMU'), ('vmware', 'VMware'))
KIND_ICONS = {'laptop': ('computer-laptop', 'computer'), 'convertible': ('computer-laptop', 'tablet'),
              'detachable': ('tablet', 'computer-laptop'), 'tablet': ('tablet', 'computer'),
              'server': ('network-server', 'computer'), 'vm': ('computer', 'video-display')}


def _read(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='ignore').strip()
    except OSError:
        return ''


def _int(path):
    try:
        return int(_read(path))
    except ValueError:
        return None


def _clean(text):
    text = re.sub(r'\s+', ' ', str(text or '')).strip()
    return '' if not text or JUNK.match(text) else text


def size_text(n):
    """Bytes in GB (or MB / TB) as people read them."""
    if n is None:
        return ''
    for unit, div in (('TB', 1e12), ('GB', 1e9), ('MB', 1e6)):
        if n >= div:
            v = n / div
            return f'{v:.0f} {unit}' if v >= 100 or unit == 'MB' else f'{v:.1f} {unit}'.replace('.0 ', ' ')
    return f'{n} B'


# ---------------------------------------------------------------- pieces
def vendor_name(text):
    low = text.lower()
    for key, short in SHORT_VENDOR:
        if low.startswith(key):
            return short
    return re.sub(r'\b(inc|corp|corporation|co|ltd|limited|gmbh|technology|computer|international)\b\.?,?', '',
                  text, flags=re.I).strip(' ,.') or text


def model():
    """'Lenovo ThinkPad T480', 'HP ProBook 450 G5' or '' when the firmware does not say."""
    vendor = _clean(_read(DMI/'sys_vendor'))
    name = _clean(_read(DMI/'product_name'))
    version = _clean(_read(DMI/'product_version'))
    if vendor.lower().startswith('lenovo') and version and not version.lower().startswith('lenovo'):
        name = version                     # Lenovo: 20L5CTO1WW / ThinkPad T480
    if not name:
        vendor = vendor or _clean(_read(DMI/'board_vendor'))
        name = _clean(_read(DMI/'board_name'))
    vendor = vendor_name(vendor) if vendor else ''
    if vendor and name.lower().startswith(vendor.lower()):
        vendor = ''
    return f'{vendor} {name}'.strip()


def processor():
    """{'name', 'cores', 'threads', 'ghz'}."""
    text = _read('/proc/cpuinfo')
    name = ''
    for key in ('model name', 'Hardware', 'Processor', 'cpu model'):
        m = re.search(rf'^{key}\s*:\s*(.+)$', text, re.M)
        if m and _clean(m.group(1)):
            name = m.group(1); break
    name = re.sub(r'\((R|TM|tm|r)\)|®|™', '', name)
    name = re.sub(r'\b(CPU|Processor)\b', '', name)
    name = re.sub(r'\s*@\s*[\d.]+\s*GHz', '', name)
    name = re.sub(r'\s+', ' ', name).strip() or platform.machine()
    threads = os.cpu_count() or 1
    pairs = set(re.findall(r'^physical id\s*:\s*(\d+)$\n(?:.*\n)*?^core id\s*:\s*(\d+)$', text, re.M))
    cores = len(pairs) or threads
    khz = _int('/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq')
    return {'name': name, 'cores': cores, 'threads': threads, 'ghz': round(khz / 1e6, 1) if khz else None}


def memory():
    """(total bytes, available bytes) of the main memory."""
    text = _read('/proc/meminfo')
    def kb(key):
        m = re.search(rf'^{key}:\s*(\d+)', text, re.M)
        return int(m.group(1)) * 1024 if m else None
    return kb('MemTotal'), kb('MemAvailable')


def _disk_of(dev):
    """The whole disk of a block device number (a partition's parent)."""
    try:
        path = Path(os.path.realpath(f'/sys/dev/block/{os.major(dev)}:{os.minor(dev)}'))
    except OSError:
        return None
    if (path/'partition').exists():
        path = path.parent
    slaves = list((path/'slaves').glob('*')) if (path/'slaves').is_dir() else []
    if slaves:                              # LVM or encryption: the disk below it
        inner = Path(os.path.realpath(slaves[0]))
        path = inner.parent if (inner/'partition').exists() else inner
    return path if (path/'queue').is_dir() else None


def storage():
    """{'total', 'free', 'kind', 'model'} of the disk with the system."""
    out = {'total': None, 'free': None, 'kind': '', 'model': ''}
    try:
        st = os.statvfs('/')
        out['total'] = st.f_blocks * st.f_frsize
        out['free'] = st.f_bavail * st.f_frsize
        disk = _disk_of(os.stat('/').st_dev)
    except OSError:
        disk = None
    if disk is not None:
        name = disk.name
        rot = _read(disk/'queue'/'rotational')
        out['kind'] = ('NVMe' if name.startswith('nvme') else 'eMMC' if name.startswith('mmcblk')
                       else 'SSD' if rot == '0' else 'HDD' if rot == '1' else '')
        out['model'] = _clean(_read(disk/'device'/'model'))
    return out


def graphics():
    """'Intel (i915)', 'Intel + NVIDIA (nouveau)'..."""
    try:
        import eduka_gpu
        cards = eduka_gpu.gpus()
    except Exception:
        return ''
    parts = []
    for c in cards:
        text = c['vendor'] + (f" ({c['driver']})" if c['driver'] else '')
        if text not in parts:
            parts.append(text)
    return ' + '.join(parts)


def battery():
    """{'level', 'status', 'health'} of the first battery, or None."""
    for d in sorted(POWER.glob('*')):
        if _read(d/'type') != 'Battery' or _read(d/'scope').lower() == 'device':
            continue                        # a mouse or headset reports its battery too
        level = _int(d/'capacity')
        full = _int(d/'energy_full') or _int(d/'charge_full')
        design = _int(d/'energy_full_design') or _int(d/'charge_full_design')
        health = int(round(100 * full / design)) if full and design else None
        return {'level': level, 'status': _read(d/'status'), 'health': min(100, health) if health else None}
    return None


# The stamp an image build tool may add to the name of the system, in
# parentheses or brackets with a date: "Edukasaun OS (Tool 2026-12-03 11:45)".
_BUILD_STAMP = re.compile(r'\s*[(\[][^)\]]*\b\d{4}-\d{2}-\d{2}\b[^)\]]*[)\]]')


def clean_system_name(name):
    """1.2.3: the name without the stamp of the tool that built the image
    (it made the system look like a build of that tool)."""
    return re.sub(r'\s{2,}', ' ', _BUILD_STAMP.sub('', str(name or ''))).strip()


def system_name():
    text = _read('/etc/os-release')
    for key in ('PRETTY_NAME', 'NAME'):
        m = re.search(rf'^{key}="?([^"\n]+)"?$', text, re.M)
        if m and clean_system_name(m.group(1)):
            return clean_system_name(m.group(1))
    return 'Linux'


def uptime_minutes():
    try:
        return int(float(_read('/proc/uptime').split()[0]) // 60)
    except (ValueError, IndexError):
        return None


def summary():
    """Everything above in one dict; never raises."""
    info = {'model': '', 'kind': 'desktop'}
    for key, func in (('model', model), ('cpu', processor), ('memory', memory), ('storage', storage),
                      ('graphics', graphics), ('battery', battery), ('system', system_name),
                      ('uptime', uptime_minutes)):
        try:
            info[key] = func()
        except Exception:
            info.setdefault(key, None)
    try:
        import eduka_device
        info['kind'] = eduka_device.kind()
        info['vm'] = eduka_device.virtual_machine() if info['kind'] == 'vm' else ''
    except Exception:
        info['vm'] = ''
    info['kernel'] = platform.release()
    info['arch'] = platform.machine()
    info['firmware'] = 'UEFI' if Path('/sys/firmware/efi').is_dir() else 'BIOS'
    info['hostname'] = socket.gethostname()
    return info


def kind_icon(kind):
    return KIND_ICONS.get(kind, ('computer', 'video-display'))


KIND_TEXT = {'laptop': 'Laptop', 'desktop': 'Desktop computer', 'convertible': 'Convertible laptop',
             'detachable': 'Tablet with keyboard', 'tablet': 'Tablet', 'all-in-one': 'All-in-one computer',
             'server': 'Server', 'vm': 'Virtual machine'}


def facts(info, tr=lambda s: s):
    """[(key, label, value, icon)] for the card, in reading order; facts
    the computer does not have are left out."""
    rows = []
    cpu = info.get('cpu') or {}
    if cpu:
        bits = [cpu.get('name', '')]
        cores, threads = cpu.get('cores'), cpu.get('threads')
        if cores and threads and cores != threads:
            bits.append(tr('{c} cores, {t} threads').replace('{c}', str(cores)).replace('{t}', str(threads)))
        elif threads:
            bits.append(tr('{n} cores').replace('{n}', str(threads)))
        if cpu.get('ghz'):
            bits.append(tr('up to {n} GHz').replace('{n}', f"{cpu['ghz']:g}"))
        rows.append(('cpu', tr('Processor'), ' · '.join(b for b in bits if b), 'cpu'))
    total, avail = info.get('memory') or (None, None)
    if total:
        text = size_text(total)
        if avail:
            text += ' (' + tr('{n} free').replace('{n}', size_text(avail)) + ')'
        rows.append(('memory', tr('Memory (RAM)'), text, 'media-flash'))
    st = info.get('storage') or {}
    if st.get('total'):
        text = size_text(st['total']) + (' ' + st['kind'] if st.get('kind') else '')
        if st.get('free') is not None:
            text += ' (' + tr('{n} free').replace('{n}', size_text(st['free'])) + ')'
        rows.append(('storage', tr('Storage'), text, 'drive-harddisk'))
    if info.get('graphics'):
        rows.append(('graphics', tr('Graphics'), info['graphics'], 'video-display'))
    if info.get('screen'):
        rows.append(('screen', tr('Screen'), info['screen'], 'video-display'))
    bat = info.get('battery')
    if bat and bat.get('level') is not None:
        text = f"{bat['level']} %"
        if bat.get('health'):
            text += ' · ' + tr('health {n} %').replace('{n}', str(bat['health']))
        rows.append(('battery', tr('Battery'), text, 'battery'))
    if info.get('desktop'):
        rows.append(('desktop', tr('Desktop'), info['desktop'], 'preferences-desktop'))
    sys_bits = [info.get('system') or 'Linux', f"Linux {info.get('kernel', '')} ({info.get('arch', '')})",
                info.get('firmware', '')]
    rows.append(('system', tr('System'), ' · '.join(b for b in sys_bits if b), 'system-software-install'))
    mins = info.get('uptime')
    up = ''
    if mins is not None:
        up = (tr('{h} h {m} min').replace('{h}', str(mins // 60)).replace('{m}', str(mins % 60)) if mins >= 60
              else tr('{m} min').replace('{m}', str(mins)))
    rows.append(('name', tr('Computer name'), info.get('hostname', '') + (' · ' + tr('on for {t}').replace('{t}', up) if up else ''),
                 'network-workgroup'))
    return rows


def title(info, tr=lambda s: s):
    """The heading of the card: the model, else the kind of computer."""
    kind = tr(KIND_TEXT.get(info.get('kind'), 'Computer'))
    name = info.get('model') or ''
    if info.get('kind') == 'vm':
        return kind + (f" ({info['vm']})" if info.get('vm') else '')
    return name or kind


def text(info, tr=lambda s: s, extra=()):
    """The plain text of "Copy details" (for a teacher, a shop or a forum)."""
    head = title(info, tr)
    if info.get('model') and info.get('kind') != 'vm':
        head += ' — ' + tr(KIND_TEXT.get(info.get('kind'), 'Computer'))
    lines = [head]
    for _key, label, value, _icon in facts(info, tr):
        lines.append(f'{label}: {value}')
    lines += list(extra)
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    print(text(summary()))
