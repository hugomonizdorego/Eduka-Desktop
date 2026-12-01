#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The windows of the desktop, read straight from the X server (1.2.2).

Eduka-Panel asked wmctrl, xprop and xwininfo about the windows every second
(the taskbar, covering windows, Smart hide): four to six programs started
each time. That took 15-35 ms on a fast computer and 100-200 ms on an old
school laptop, and the panel could not react to a click meanwhile; the
start menu felt slow because of it. Here one XCB connection answers the
same questions in well under a millisecond, inside the process.

XCB (libxcb1, always installed with X11) reports a window that closed
meanwhile as an empty answer; Xlib would end the program. Everything
returns None, '' or an empty list when the X server cannot be asked, and
the callers keep their old way (wmctrl, xprop) for that case.
"""
import ctypes, ctypes.util, os, struct, threading

ATOM_ANY = 0
ATOM_ATOM = 4
ATOM_CARDINAL = 6
ATOM_STRING = 31
ATOM_WINDOW = 33
ATOM_WM_NAME = 39
ATOM_WM_CLASS = 67


class _Cookie(ctypes.Structure):
    _fields_ = [('sequence', ctypes.c_uint)]


class _ScreenIter(ctypes.Structure):
    _fields_ = [('data', ctypes.POINTER(ctypes.c_uint32)), ('rem', ctypes.c_int), ('index', ctypes.c_int)]


class _AtomReply(ctypes.Structure):
    _fields_ = [('response_type', ctypes.c_uint8), ('pad0', ctypes.c_uint8), ('sequence', ctypes.c_uint16),
                ('length', ctypes.c_uint32), ('atom', ctypes.c_uint32)]


class _AtomNameReply(ctypes.Structure):
    _fields_ = [('response_type', ctypes.c_uint8), ('pad0', ctypes.c_uint8), ('sequence', ctypes.c_uint16),
                ('length', ctypes.c_uint32), ('name_len', ctypes.c_uint16), ('pad1', ctypes.c_uint8 * 22)]


class _PropertyReply(ctypes.Structure):
    _fields_ = [('response_type', ctypes.c_uint8), ('format', ctypes.c_uint8), ('sequence', ctypes.c_uint16),
                ('length', ctypes.c_uint32), ('type', ctypes.c_uint32), ('bytes_after', ctypes.c_uint32),
                ('value_len', ctypes.c_uint32), ('pad0', ctypes.c_uint8 * 12)]


class _GeometryReply(ctypes.Structure):
    _fields_ = [('response_type', ctypes.c_uint8), ('depth', ctypes.c_uint8), ('sequence', ctypes.c_uint16),
                ('length', ctypes.c_uint32), ('root', ctypes.c_uint32), ('x', ctypes.c_int16), ('y', ctypes.c_int16),
                ('width', ctypes.c_uint16), ('height', ctypes.c_uint16), ('border_width', ctypes.c_uint16),
                ('pad0', ctypes.c_uint8 * 2)]


class _TranslateReply(ctypes.Structure):
    _fields_ = [('response_type', ctypes.c_uint8), ('same_screen', ctypes.c_uint8), ('sequence', ctypes.c_uint16),
                ('length', ctypes.c_uint32), ('child', ctypes.c_uint32), ('dst_x', ctypes.c_int16),
                ('dst_y', ctypes.c_int16)]


class X11:
    """One XCB connection of this process. Use X11.get(); None without X."""
    _instance = None
    _tried = False
    _lock = threading.Lock()

    @classmethod
    def get(cls):
        with cls._lock:
            if not cls._tried:
                cls._tried = True
                inst = cls()
                cls._instance = inst if inst.ok else None
            return cls._instance

    def __init__(self):
        self.conn = None; self.root = 0; self.lib = None; self.libc = None
        self._atoms = {}; self._names = {}; self._lock = threading.Lock()
        if not os.environ.get('DISPLAY') or os.environ.get('EDUKA_NO_XCB'):
            return
        c = ctypes
        try:
            lib = c.CDLL(ctypes.util.find_library('xcb') or 'libxcb.so.1')
            libc = c.CDLL(ctypes.util.find_library('c') or 'libc.so.6')
        except OSError:
            return
        err = c.POINTER(c.c_void_p)
        try:
            libc.free.argtypes = [c.c_void_p]; libc.free.restype = None
            lib.xcb_connect.restype = c.c_void_p; lib.xcb_connect.argtypes = [c.c_char_p, c.POINTER(c.c_int)]
            lib.xcb_connection_has_error.restype = c.c_int; lib.xcb_connection_has_error.argtypes = [c.c_void_p]
            lib.xcb_disconnect.restype = None; lib.xcb_disconnect.argtypes = [c.c_void_p]
            lib.xcb_get_setup.restype = c.c_void_p; lib.xcb_get_setup.argtypes = [c.c_void_p]
            lib.xcb_setup_roots_iterator.restype = _ScreenIter; lib.xcb_setup_roots_iterator.argtypes = [c.c_void_p]
            lib.xcb_screen_next.restype = None; lib.xcb_screen_next.argtypes = [c.POINTER(_ScreenIter)]
            lib.xcb_intern_atom.restype = _Cookie
            lib.xcb_intern_atom.argtypes = [c.c_void_p, c.c_uint8, c.c_uint16, c.c_char_p]
            lib.xcb_intern_atom_reply.restype = c.POINTER(_AtomReply)
            lib.xcb_intern_atom_reply.argtypes = [c.c_void_p, _Cookie, err]
            lib.xcb_get_atom_name.restype = _Cookie; lib.xcb_get_atom_name.argtypes = [c.c_void_p, c.c_uint32]
            lib.xcb_get_atom_name_reply.restype = c.POINTER(_AtomNameReply)
            lib.xcb_get_atom_name_reply.argtypes = [c.c_void_p, _Cookie, err]
            lib.xcb_get_atom_name_name.restype = c.c_void_p
            lib.xcb_get_atom_name_name.argtypes = [c.POINTER(_AtomNameReply)]
            lib.xcb_get_property.restype = _Cookie
            lib.xcb_get_property.argtypes = [c.c_void_p, c.c_uint8, c.c_uint32, c.c_uint32, c.c_uint32, c.c_uint32,
                                             c.c_uint32]
            lib.xcb_get_property_reply.restype = c.POINTER(_PropertyReply)
            lib.xcb_get_property_reply.argtypes = [c.c_void_p, _Cookie, err]
            lib.xcb_get_property_value.restype = c.c_void_p
            lib.xcb_get_property_value.argtypes = [c.POINTER(_PropertyReply)]
            lib.xcb_get_property_value_length.restype = c.c_int
            lib.xcb_get_property_value_length.argtypes = [c.POINTER(_PropertyReply)]
            lib.xcb_get_geometry.restype = _Cookie; lib.xcb_get_geometry.argtypes = [c.c_void_p, c.c_uint32]
            lib.xcb_get_geometry_reply.restype = c.POINTER(_GeometryReply)
            lib.xcb_get_geometry_reply.argtypes = [c.c_void_p, _Cookie, err]
            lib.xcb_translate_coordinates.restype = _Cookie
            lib.xcb_translate_coordinates.argtypes = [c.c_void_p, c.c_uint32, c.c_uint32, c.c_int16, c.c_int16]
            lib.xcb_translate_coordinates_reply.restype = c.POINTER(_TranslateReply)
            lib.xcb_translate_coordinates_reply.argtypes = [c.c_void_p, _Cookie, err]
            lib.xcb_send_event.restype = _Cookie
            lib.xcb_send_event.argtypes = [c.c_void_p, c.c_uint8, c.c_uint32, c.c_uint32, c.c_char_p]
            lib.xcb_flush.restype = c.c_int; lib.xcb_flush.argtypes = [c.c_void_p]
        except AttributeError:
            return
        screen = c.c_int(0)
        conn = lib.xcb_connect(None, c.byref(screen))
        if not conn:
            return
        if lib.xcb_connection_has_error(conn):
            lib.xcb_disconnect(conn); return
        self.lib, self.libc, self.conn = lib, libc, conn
        it = lib.xcb_setup_roots_iterator(lib.xcb_get_setup(conn))
        for _i in range(max(0, screen.value)):
            lib.xcb_screen_next(c.byref(it))
        self.root = int(it.data[0]) if it.data else 0

    @property
    def ok(self):
        return bool(self.conn and self.root)

    def alive(self):
        return bool(self.conn) and not self.lib.xcb_connection_has_error(self.conn)

    # ------------------------------------------------------------ low level
    def _reply(self, request, reply, *args):
        """The reply pointer (the caller frees it) or None."""
        if not self.alive():
            return None
        e = ctypes.c_void_p()
        r = reply(self.conn, request(self.conn, *args), ctypes.byref(e))
        if e.value:
            self.libc.free(e.value)
        return r or None

    def _free(self, pointer):
        if pointer:
            self.libc.free(ctypes.cast(pointer, ctypes.c_void_p).value)

    def atom(self, name):
        a = self._atoms.get(name)
        if a is None:
            raw = name.encode()
            with self._lock:
                r = self._reply(self.lib.xcb_intern_atom, self.lib.xcb_intern_atom_reply, 0, len(raw), raw)
                a = int(r.contents.atom) if r else 0
                self._free(r)
            if a:
                self._atoms[name] = a; self._names[a] = name
        return a

    def atom_name(self, atom):
        name = self._names.get(atom)
        if name is None:
            with self._lock:
                r = self._reply(self.lib.xcb_get_atom_name, self.lib.xcb_get_atom_name_reply, int(atom))
                if not r:
                    return ''
                try:
                    n = int(r.contents.name_len)
                    name = ctypes.string_at(self.lib.xcb_get_atom_name_name(r), n).decode('utf-8', 'replace')
                finally:
                    self._free(r)
            self._names[atom] = name; self._atoms.setdefault(name, atom)
        return name

    def prop(self, wid, name, kind=ATOM_ANY, longs=4096):
        """(format, raw bytes) of a property, or (0, b'') when it is not there."""
        atom = name if isinstance(name, int) else self.atom(name)
        if not atom or not wid:
            return 0, b''
        with self._lock:
            r = self._reply(self.lib.xcb_get_property, self.lib.xcb_get_property_reply,
                            0, int(wid), atom, kind, 0, longs)
            if not r:
                return 0, b''
            try:
                size = self.lib.xcb_get_property_value_length(r)
                fmt = int(r.contents.format)
                data = ctypes.string_at(self.lib.xcb_get_property_value(r), size) if size > 0 else b''
            finally:
                self._free(r)
        return fmt, data

    def cardinals(self, wid, name):
        fmt, data = self.prop(wid, name)
        if fmt != 32 or not data:
            return []
        n = len(data) // 4
        return list((ctypes.c_uint32 * n).from_buffer_copy(data[:n * 4]))

    # ------------------------------------------------------------ the desktop
    def active_window(self):
        v = self.cardinals(self.root, '_NET_ACTIVE_WINDOW')
        return v[0] if v else 0

    def client_list(self, stacking=False):
        return self.cardinals(self.root, '_NET_CLIENT_LIST_STACKING' if stacking else '_NET_CLIENT_LIST')

    def current_desktop(self):
        v = self.cardinals(self.root, '_NET_CURRENT_DESKTOP')
        return v[0] if v else 0

    # ------------------------------------------------------------ one window
    def wm_class(self, wid):
        """'instance.Class' like wmctrl -lx ('' when there is none)."""
        _fmt, data = self.prop(wid, ATOM_WM_CLASS, ATOM_STRING)
        parts = [p.decode('utf-8', 'replace') for p in data.split(b'\0')]
        parts = (parts + ['', ''])[:2]
        return '.'.join(parts) if any(parts) else ''

    def title(self, wid):
        _fmt, data = self.prop(wid, '_NET_WM_NAME', self.atom('UTF8_STRING'))
        if data:
            return data.decode('utf-8', 'replace').rstrip('\0')
        _fmt, data = self.prop(wid, ATOM_WM_NAME)
        return data.decode('latin-1', 'replace').rstrip('\0')

    def desktop(self, wid):
        """The workspace of a window: -1 on all of them, None when unknown."""
        v = self.cardinals(wid, '_NET_WM_DESKTOP')
        if not v:
            return None
        return -1 if v[0] == 0xFFFFFFFF else int(v[0])

    def pid(self, wid):
        v = self.cardinals(wid, '_NET_WM_PID')
        return int(v[0]) if v else 0

    def atom_list(self, wid, name):
        """Names of an atom list (_NET_WM_STATE, _NET_WM_WINDOW_TYPE, …)."""
        return {self.atom_name(a) for a in self.cardinals(wid, name) if a}

    def geometry(self, wid):
        """(x, y, width, height) of the window itself on the screen, in real
        pixels, or None when it is gone."""
        with self._lock:
            g = self._reply(self.lib.xcb_get_geometry, self.lib.xcb_get_geometry_reply, int(wid))
            if not g:
                return None
            try:
                w, h = int(g.contents.width), int(g.contents.height)
            finally:
                self._free(g)
            t = self._reply(self.lib.xcb_translate_coordinates, self.lib.xcb_translate_coordinates_reply,
                            int(wid), self.root, 0, 0)
            if not t:
                return None
            try:
                x, y = int(t.contents.dst_x), int(t.contents.dst_y)
            finally:
                self._free(t)
        return x, y, w, h

    def frame_rect(self, wid):
        """The window with its title bar and border (_NET_FRAME_EXTENTS)."""
        g = self.geometry(wid)
        if g is None:
            return None
        x, y, w, h = g
        ext = self.cardinals(wid, '_NET_FRAME_EXTENTS')
        if len(ext) >= 4:
            left, right, top, bottom = ext[:4]
            x -= left; y -= top; w += left + right; h += top + bottom
        return x, y, w, h

    def request_state(self, wid, add, first, second=''):
        """Ask the window manager to add (True) or remove (False) states of
        a window, e.g. '_NET_WM_STATE_ABOVE' (EWMH _NET_WM_STATE message)."""
        if not wid or not self.alive():
            return False
        atoms = (self.atom('_NET_WM_STATE'), self.atom(first), self.atom(second) if second else 0)
        if not atoms[0] or not atoms[1]:
            return False
        # xcb_client_message_event_t: type 33, format 32, sequence, window,
        # message type, then five 32-bit values (action, two states, source 1).
        event = struct.pack('=BBHII5I', 33, 32, 0, int(wid), atoms[0], 1 if add else 0, atoms[1], atoms[2], 1, 0)
        with self._lock:
            self.lib.xcb_send_event(self.conn, 0, self.root, 0x80000 | 0x100000, event)
            self.lib.xcb_flush(self.conn)
        return True

    def windows(self):
        """Every managed window like wmctrl -lx: [(id 0x…, desktop text,
        'instance.Class', title)]."""
        out = []
        for wid in self.client_list():
            d = self.desktop(wid)
            out.append((hex(wid), '-1' if d is None or d < 0 else str(d), self.wm_class(wid), self.title(wid)))
        return out


def get():
    """The connection of this process, or None (no X server, no libxcb)."""
    try:
        return X11.get()
    except Exception:
        return None


def window_id(value):
    """An X window id from '0x…', a decimal text or a number; 0 when invalid."""
    try:
        if isinstance(value, int):
            return value
        text = str(value or '').strip().lower()
        return int(text, 16 if text.startswith('0x') else 10) if text else 0
    except ValueError:
        return 0


if __name__ == '__main__':
    import time
    x = get()
    if x is None:
        raise SystemExit('no X server')
    t = time.perf_counter()
    rows = x.windows()
    dt = (time.perf_counter() - t) * 1000
    for row in rows:
        print(row, x.atom_list(window_id(row[0]), '_NET_WM_STATE'), x.frame_rect(window_id(row[0])))
    print('active', hex(x.active_window()), '%.2f ms for %d windows' % (dt, len(rows)))
