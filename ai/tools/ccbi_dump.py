#!/usr/bin/env python3
"""
ccbi_dump.py - Dump .ccbi (CocosBuilder compiled binary) files in human-readable format.

Parses the binary format used by Cocos2d-x CCBReader and outputs
node hierarchy, properties, member variable assignments, and animation sequences.

Reference: cocos2d/cocos/editor-support/cocosbuilder/CCBReader.cpp
           cocos2d/cocos/editor-support/cocosbuilder/CCNodeLoader.cpp

Usage:
    python ai/tools/ccbi_dump.py Resources/TitleScene.ccbi
    python ai/tools/ccbi_dump.py Resources/*.ccbi
"""

import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

# --- Constants (from CCBReader.h) ---

CCB_VERSION = 5

PROPERTY_TYPE_NAMES = {
    0: "POSITION", 1: "SIZE", 2: "POINT", 3: "POINT_LOCK", 4: "SCALE_LOCK",
    5: "DEGREES", 6: "INTEGER", 7: "FLOAT", 8: "FLOAT_VAR", 9: "CHECK",
    10: "SPRITEFRAME", 11: "TEXTURE", 12: "BYTE", 13: "COLOR3",
    14: "COLOR4F_VAR", 15: "FLIP", 16: "BLEND_MODE", 17: "FNT_FILE",
    18: "TEXT", 19: "FONT_TTF", 20: "INTEGER_LABELED", 21: "BLOCK",
    22: "ANIMATION", 23: "CCB_FILE", 24: "STRING", 25: "BLOCK_CONTROL",
    26: "FLOAT_SCALE", 27: "FLOAT_XY",
}

FLOAT_TYPE_0 = 0
FLOAT_TYPE_1 = 1
FLOAT_TYPE_MINUS1 = 2
FLOAT_TYPE_05 = 3
FLOAT_TYPE_INTEGER = 4
FLOAT_TYPE_FULL = 5

PLATFORM_NAMES = {0: "ALL", 1: "IOS", 2: "MAC"}
TARGET_NAMES = {0: "NONE", 1: "DOCUMENT_ROOT", 2: "OWNER"}

POSITION_TYPE_NAMES = {
    0: "RELATIVE_BOTTOM_LEFT", 1: "RELATIVE_TOP_LEFT",
    2: "RELATIVE_TOP_RIGHT", 3: "RELATIVE_BOTTOM_RIGHT",
    4: "PERCENT", 5: "MULTIPLY_RESOLUTION",
}

SIZE_TYPE_NAMES = {
    0: "ABSOLUTE", 1: "PERCENT", 2: "RELATIVE_CONTAINER",
    3: "HORIZONTAL_PERCENT", 4: "VERTICAL_PERCENT", 5: "MULTIPLY_RESOLUTION",
}

SCALE_TYPE_NAMES = {0: "ABSOLUTE", 1: "MULTIPLY_RESOLUTION"}

EASING_TYPE_NAMES = {
    0: "INSTANT", 1: "LINEAR",
    2: "CUBIC_IN", 3: "CUBIC_OUT", 4: "CUBIC_INOUT",
    5: "ELASTIC_IN", 6: "ELASTIC_OUT", 7: "ELASTIC_INOUT",
    8: "BOUNCE_IN", 9: "BOUNCE_OUT", 10: "BOUNCE_INOUT",
    11: "BACK_IN", 12: "BACK_OUT", 13: "BACK_INOUT",
}

EASING_HAS_OPT = {2, 3, 4, 5, 6, 7}  # CUBIC_* and ELASTIC_*


# --- Data classes ---

@dataclass
class CCBProperty:
    type_id: int
    name: str
    platform: int
    value: object

@dataclass
class CCBKeyframe:
    time: float
    easing_type: int
    easing_opt: float
    value: object

@dataclass
class CCBAnimatedProp:
    name: str
    type_id: int
    keyframes: list

@dataclass
class CCBSequenceNodeAnim:
    seq_id: int
    props: list

@dataclass
class CCBNode:
    class_name: str
    member_var_type: int = 0
    member_var_name: str = ""
    animated_sequences: list = field(default_factory=list)
    properties: list = field(default_factory=list)
    children: list = field(default_factory=list)

@dataclass
class CCBSequence:
    duration: float
    name: str
    seq_id: int
    chained_seq_id: int
    callback_keyframes: list = field(default_factory=list)
    sound_keyframes: list = field(default_factory=list)


# --- Binary reader ---

class CCBBinaryReader:
    def __init__(self, data: bytes):
        self._data = data
        self._current_byte = 0
        self._current_bit = 0

    @property
    def position(self):
        return self._current_byte

    def get_bit(self) -> bool:
        byte = self._data[self._current_byte]
        bit = bool(byte & (1 << self._current_bit))
        self._current_bit += 1
        if self._current_bit >= 8:
            self._current_bit = 0
            self._current_byte += 1
        return bit

    def align_bits(self):
        if self._current_bit:
            self._current_bit = 0
            self._current_byte += 1

    def read_byte(self) -> int:
        b = self._data[self._current_byte]
        self._current_byte += 1
        return b

    def read_bool(self) -> bool:
        return self.read_byte() != 0

    def read_int(self, signed: bool) -> int:
        # Bit-level variable-length integer encoding (CCBReader::readInt)
        num_bits = 0
        while not self.get_bit():
            num_bits += 1

        current = 0
        for a in range(num_bits - 1, -1, -1):
            if self.get_bit():
                current |= 1 << a
        current |= 1 << num_bits

        self.align_bits()

        if signed:
            s = current % 2
            if s:
                return current // 2
            else:
                return -(current // 2)
        else:
            return current - 1

    def read_float(self) -> float:
        float_type = self.read_byte()
        if float_type == FLOAT_TYPE_0:
            return 0.0
        elif float_type == FLOAT_TYPE_1:
            return 1.0
        elif float_type == FLOAT_TYPE_MINUS1:
            return -1.0
        elif float_type == FLOAT_TYPE_05:
            return 0.5
        elif float_type == FLOAT_TYPE_INTEGER:
            return float(self.read_int(True))
        else:  # FULL - IEEE 754
            f = struct.unpack_from('<f', self._data, self._current_byte)[0]
            self._current_byte += 4
            return f

    def read_utf8(self) -> str:
        b0 = self.read_byte()
        b1 = self.read_byte()
        num_bytes = (b0 << 8) | b1  # big-endian length
        s = self._data[self._current_byte:self._current_byte + num_bytes].decode('utf-8', errors='replace')
        self._current_byte += num_bytes
        return s

    def read_bytes(self, n: int) -> bytes:
        result = self._data[self._current_byte:self._current_byte + n]
        self._current_byte += n
        return result


# --- CCBI Parser ---

class CCBIParser:
    def __init__(self, data: bytes):
        self._reader = CCBBinaryReader(data)
        self._string_cache: list[str] = []
        self.js_controlled = False
        self.sequences: list[CCBSequence] = []
        self.auto_play_seq_id = -1
        self.root_node: CCBNode | None = None

    def read_cached_string(self) -> str:
        idx = self._reader.read_int(False)
        return self._string_cache[idx]

    def parse(self):
        self._read_header()
        self._read_string_cache()
        self._read_sequences()
        self.root_node = self._read_node_graph()

    def _read_header(self):
        magic = self._reader.read_bytes(4)
        # ccbi magic: the bytes are 'c','c','b','i' stored as-is
        if magic not in (b'ccbi', b'ibcc'):
            raise ValueError(f"Invalid magic bytes: {magic!r} (expected b'ccbi')")

        version = self._reader.read_int(False)
        if version != CCB_VERSION:
            raise ValueError(f"Unsupported ccbi version: {version} (expected {CCB_VERSION})")

        self.js_controlled = self._reader.read_bool()

    def _read_string_cache(self):
        num_strings = self._reader.read_int(False)
        for _ in range(num_strings):
            self._string_cache.append(self._reader.read_utf8())

    def _read_sequences(self):
        num_seqs = self._reader.read_int(False)
        for _ in range(num_seqs):
            duration = self._reader.read_float()
            name = self.read_cached_string()
            seq_id = self._reader.read_int(False)
            chained_seq_id = self._reader.read_int(True)

            callback_kfs = self._read_callback_keyframes()
            sound_kfs = self._read_sound_keyframes()

            self.sequences.append(CCBSequence(
                duration=duration, name=name, seq_id=seq_id,
                chained_seq_id=chained_seq_id,
                callback_keyframes=callback_kfs, sound_keyframes=sound_kfs,
            ))

        self.auto_play_seq_id = self._reader.read_int(True)

    def _read_callback_keyframes(self) -> list:
        num = self._reader.read_int(False)
        keyframes = []
        for _ in range(num):
            time = self._reader.read_float()
            name = self.read_cached_string()
            cb_type = self._reader.read_int(False)
            keyframes.append({"time": time, "name": name, "type": cb_type})
        return keyframes

    def _read_sound_keyframes(self) -> list:
        num = self._reader.read_int(False)
        keyframes = []
        for _ in range(num):
            time = self._reader.read_float()
            sound_file = self.read_cached_string()
            pitch = self._reader.read_float()
            pan = self._reader.read_float()
            gain = self._reader.read_float()
            keyframes.append({
                "time": time, "file": sound_file,
                "pitch": pitch, "pan": pan, "gain": gain,
            })
        return keyframes

    def _read_node_graph(self) -> CCBNode:
        class_name = self.read_cached_string()

        js_name = ""
        if self.js_controlled:
            js_name = self.read_cached_string()

        member_var_type = self._reader.read_int(False)
        member_var_name = ""
        if member_var_type != 0:  # NONE
            member_var_name = self.read_cached_string()

        node = CCBNode(
            class_name=class_name,
            member_var_type=member_var_type,
            member_var_name=member_var_name,
        )

        # Read animated properties
        num_anim_seqs = self._reader.read_int(False)
        for _ in range(num_anim_seqs):
            seq_id = self._reader.read_int(False)
            num_props = self._reader.read_int(False)
            props = []
            for _ in range(num_props):
                prop_name = self.read_cached_string()
                prop_type = self._reader.read_int(False)
                num_keyframes = self._reader.read_int(False)
                keyframes = []
                for _ in range(num_keyframes):
                    kf = self._read_keyframe(prop_type)
                    keyframes.append(kf)
                props.append(CCBAnimatedProp(name=prop_name, type_id=prop_type, keyframes=keyframes))
            node.animated_sequences.append(CCBSequenceNodeAnim(seq_id=seq_id, props=props))

        # Read properties
        num_regular = self._reader.read_int(False)
        num_extra = self._reader.read_int(False)
        total = num_regular + num_extra

        for i in range(total):
            type_id = self._reader.read_int(False)
            name = self.read_cached_string()
            platform = self._reader.read_byte()
            value = self._read_property_value(type_id)
            node.properties.append(CCBProperty(type_id=type_id, name=name, platform=platform, value=value))

        # Read children
        num_children = self._reader.read_int(False)
        for _ in range(num_children):
            child = self._read_node_graph()
            node.children.append(child)

        return node

    def _read_keyframe(self, prop_type: int) -> CCBKeyframe:
        time = self._reader.read_float()
        easing_type = self._reader.read_int(False)
        easing_opt = 0.0
        if easing_type in EASING_HAS_OPT:
            easing_opt = self._reader.read_float()

        value = self._read_keyframe_value(prop_type)
        return CCBKeyframe(time=time, easing_type=easing_type, easing_opt=easing_opt, value=value)

    def _read_keyframe_value(self, prop_type: int):
        """Read keyframe value based on property type."""
        if prop_type == 9:  # CHECK
            return self._reader.read_bool()
        elif prop_type == 12:  # BYTE
            return self._reader.read_byte()
        elif prop_type == 13:  # COLOR3
            r = self._reader.read_byte()
            g = self._reader.read_byte()
            b = self._reader.read_byte()
            return (r, g, b)
        elif prop_type == 5:  # DEGREES
            return self._reader.read_float()
        elif prop_type in (4, 0, 27):  # SCALE_LOCK, POSITION, FLOAT_XY
            a = self._reader.read_float()
            b = self._reader.read_float()
            return (a, b)
        elif prop_type == 10:  # SPRITEFRAME
            sheet = self.read_cached_string()
            file = self.read_cached_string()
            return (sheet, file)
        else:
            return None

    def _read_property_value(self, type_id: int):
        """Read property value based on PropertyType enum."""
        if type_id == 0:  # POSITION
            x = self._reader.read_float()
            y = self._reader.read_float()
            pos_type = self._reader.read_int(False)
            return {"x": x, "y": y, "type": pos_type}

        elif type_id == 1:  # SIZE
            w = self._reader.read_float()
            h = self._reader.read_float()
            size_type = self._reader.read_int(False)
            return {"w": w, "h": h, "type": size_type}

        elif type_id == 2:  # POINT
            x = self._reader.read_float()
            y = self._reader.read_float()
            return {"x": x, "y": y}

        elif type_id == 3:  # POINT_LOCK
            x = self._reader.read_float()
            y = self._reader.read_float()
            return {"x": x, "y": y}

        elif type_id == 4:  # SCALE_LOCK
            x = self._reader.read_float()
            y = self._reader.read_float()
            scale_type = self._reader.read_int(False)
            return {"x": x, "y": y, "type": scale_type}

        elif type_id == 5:  # DEGREES
            return self._reader.read_float()

        elif type_id == 6:  # INTEGER
            return self._reader.read_int(True)

        elif type_id == 7:  # FLOAT
            return self._reader.read_float()

        elif type_id == 8:  # FLOAT_VAR
            f = self._reader.read_float()
            f_var = self._reader.read_float()
            return {"value": f, "variance": f_var}

        elif type_id == 9:  # CHECK
            return self._reader.read_bool()

        elif type_id == 10:  # SPRITEFRAME
            sheet = self.read_cached_string()
            file = self.read_cached_string()
            return {"sheet": sheet, "file": file}

        elif type_id == 11:  # TEXTURE
            return self.read_cached_string()

        elif type_id == 12:  # BYTE
            return self._reader.read_byte()

        elif type_id == 13:  # COLOR3
            r = self._reader.read_byte()
            g = self._reader.read_byte()
            b = self._reader.read_byte()
            return {"r": r, "g": g, "b": b}

        elif type_id == 14:  # COLOR4F_VAR
            r = self._reader.read_float()
            g = self._reader.read_float()
            b = self._reader.read_float()
            a = self._reader.read_float()
            r_var = self._reader.read_float()
            g_var = self._reader.read_float()
            b_var = self._reader.read_float()
            a_var = self._reader.read_float()
            return {
                "color": (r, g, b, a),
                "variance": (r_var, g_var, b_var, a_var),
            }

        elif type_id == 15:  # FLIP
            flip_x = self._reader.read_bool()
            flip_y = self._reader.read_bool()
            return {"flipX": flip_x, "flipY": flip_y}

        elif type_id == 16:  # BLEND_MODE
            src = self._reader.read_int(False)
            dst = self._reader.read_int(False)
            return {"src": src, "dst": dst}

        elif type_id == 17:  # FNT_FILE
            return self.read_cached_string()

        elif type_id == 18:  # TEXT
            return self.read_cached_string()

        elif type_id == 19:  # FONT_TTF
            return self.read_cached_string()

        elif type_id == 20:  # INTEGER_LABELED
            return self._reader.read_int(True)

        elif type_id == 21:  # BLOCK
            selector = self.read_cached_string()
            target_type = self._reader.read_int(False)
            return {"selector": selector, "target": target_type}

        elif type_id == 22:  # ANIMATION
            anim_file = self.read_cached_string()
            anim_name = self.read_cached_string()
            return {"file": anim_file, "name": anim_name}

        elif type_id == 23:  # CCB_FILE
            return self.read_cached_string()

        elif type_id == 24:  # STRING
            return self.read_cached_string()

        elif type_id == 25:  # BLOCK_CONTROL
            selector = self.read_cached_string()
            target_type = self._reader.read_int(False)
            control_events = self._reader.read_int(False)
            return {"selector": selector, "target": target_type, "events": control_events}

        elif type_id == 26:  # FLOAT_SCALE
            f = self._reader.read_float()
            scale_type = self._reader.read_int(False)
            return {"value": f, "type": scale_type}

        elif type_id == 27:  # FLOAT_XY
            x = self._reader.read_float()
            y = self._reader.read_float()
            return {"x": x, "y": y}

        else:
            raise ValueError(f"Unknown property type: {type_id}")


# --- Formatter ---

def _fmt_float(f: float) -> str:
    if f == int(f):
        return str(int(f))
    return f"{f:.4g}"


def _format_property_value(prop: CCBProperty) -> str:
    t = prop.type_id
    v = prop.value
    type_name = PROPERTY_TYPE_NAMES.get(t, f"UNKNOWN({t})")
    platform_str = PLATFORM_NAMES.get(prop.platform, f"?({prop.platform})")

    if t == 0:  # POSITION
        pos_type_name = POSITION_TYPE_NAMES.get(v["type"], f"?({v['type']})")
        val = f"({_fmt_float(v['x'])}, {_fmt_float(v['y'])}) type={pos_type_name}"
    elif t == 1:  # SIZE
        size_type_name = SIZE_TYPE_NAMES.get(v["type"], f"?({v['type']})")
        w_str = f"{_fmt_float(v['w'])}%" if v["type"] == 1 else _fmt_float(v['w'])
        h_str = f"{_fmt_float(v['h'])}%" if v["type"] == 1 else _fmt_float(v['h'])
        val = f"({w_str}, {h_str}) type={size_type_name}"
    elif t in (2, 3):  # POINT, POINT_LOCK
        val = f"({_fmt_float(v['x'])}, {_fmt_float(v['y'])})"
    elif t == 4:  # SCALE_LOCK
        scale_type_name = SCALE_TYPE_NAMES.get(v["type"], f"?({v['type']})")
        val = f"({_fmt_float(v['x'])}, {_fmt_float(v['y'])}) type={scale_type_name}"
    elif t == 5:  # DEGREES
        val = f"{_fmt_float(v)}"
    elif t == 6:  # INTEGER
        val = f"{v}"
    elif t == 7:  # FLOAT
        val = f"{_fmt_float(v)}"
    elif t == 8:  # FLOAT_VAR
        val = f"{_fmt_float(v['value'])}, variance={_fmt_float(v['variance'])}"
    elif t == 9:  # CHECK
        val = f"{v}"
    elif t == 10:  # SPRITEFRAME
        if v["sheet"]:
            val = f"\"{v['file']}\" (sheet: \"{v['sheet']}\")"
        else:
            val = f"\"{v['file']}\""
    elif t == 11:  # TEXTURE
        val = f"\"{v}\""
    elif t == 12:  # BYTE
        val = f"{v}"
    elif t == 13:  # COLOR3
        val = f"({v['r']}, {v['g']}, {v['b']})"
    elif t == 14:  # COLOR4F_VAR
        val = f"({_fmt_float(v['color'][0])}, {_fmt_float(v['color'][1])}, {_fmt_float(v['color'][2])}, {_fmt_float(v['color'][3])})"
        val += f" var=({_fmt_float(v['variance'][0])}, {_fmt_float(v['variance'][1])}, {_fmt_float(v['variance'][2])}, {_fmt_float(v['variance'][3])})"
    elif t == 15:  # FLIP
        val = f"flipX={v['flipX']}, flipY={v['flipY']}"
    elif t == 16:  # BLEND_MODE
        val = f"src={v['src']}, dst={v['dst']}"
    elif t == 17:  # FNT_FILE
        val = f"\"{v}\""
    elif t == 18:  # TEXT
        val = f"\"{v}\""
    elif t == 19:  # FONT_TTF
        val = f"\"{v}\""
    elif t == 20:  # INTEGER_LABELED
        val = f"{v}"
    elif t == 21:  # BLOCK
        target_name = TARGET_NAMES.get(v["target"], f"?({v['target']})")
        val = f"\"{v['selector']}\" target={target_name}"
    elif t == 22:  # ANIMATION
        val = f"file=\"{v['file']}\", name=\"{v['name']}\""
    elif t == 23:  # CCB_FILE
        val = f"\"{v}\""
    elif t == 24:  # STRING
        val = f"\"{v}\""
    elif t == 25:  # BLOCK_CONTROL
        target_name = TARGET_NAMES.get(v["target"], f"?({v['target']})")
        val = f"\"{v['selector']}\" target={target_name} events={v['events']}"
    elif t == 26:  # FLOAT_SCALE
        scale_type_name = SCALE_TYPE_NAMES.get(v["type"], f"?({v['type']})")
        val = f"{_fmt_float(v['value'])} type={scale_type_name}"
    elif t == 27:  # FLOAT_XY
        val = f"({_fmt_float(v['x'])}, {_fmt_float(v['y'])})"
    else:
        val = repr(v)

    platform_suffix = f", platform: {platform_str}" if prop.platform != 0 else ""
    return f"{prop.name} = {val} ({type_name}{platform_suffix})"


def _format_keyframe(kf: CCBKeyframe, prop_type: int) -> str:
    easing_name = EASING_TYPE_NAMES.get(kf.easing_type, f"?({kf.easing_type})")
    easing_str = easing_name
    if kf.easing_type in EASING_HAS_OPT:
        easing_str += f"({_fmt_float(kf.easing_opt)})"

    if isinstance(kf.value, tuple) and len(kf.value) == 2:
        if prop_type == 10:  # SPRITEFRAME
            val_str = f"sheet=\"{kf.value[0]}\", file=\"{kf.value[1]}\""
        else:
            val_str = f"({_fmt_float(kf.value[0])}, {_fmt_float(kf.value[1])})"
    elif isinstance(kf.value, tuple) and len(kf.value) == 3:
        val_str = f"({kf.value[0]}, {kf.value[1]}, {kf.value[2]})"
    elif isinstance(kf.value, float):
        val_str = _fmt_float(kf.value)
    elif isinstance(kf.value, bool):
        val_str = str(kf.value)
    elif isinstance(kf.value, int):
        val_str = str(kf.value)
    else:
        val_str = repr(kf.value)

    return f"t={_fmt_float(kf.time)} value={val_str} easing={easing_str}"


def format_ccbi(parser: CCBIParser, filename: str) -> str:
    lines: list[str] = []
    lines.append(f"=== {filename} ===")

    if parser.js_controlled:
        lines.append(f"jsControlled: true")

    # Sequences
    if parser.sequences:
        lines.append("Sequences:")
        for seq in parser.sequences:
            chained_str = f", chained: {seq.chained_seq_id}" if seq.chained_seq_id >= 0 else ""
            auto_str = " [AUTO-PLAY]" if seq.seq_id == parser.auto_play_seq_id else ""
            lines.append(f"  [{seq.seq_id}] \"{seq.name}\" (duration: {_fmt_float(seq.duration)}, id: {seq.seq_id}{chained_str}){auto_str}")

            if seq.callback_keyframes:
                for cb in seq.callback_keyframes:
                    target_name = TARGET_NAMES.get(cb["type"], f"?({cb['type']})")
                    lines.append(f"    callback: t={_fmt_float(cb['time'])} \"{cb['name']}\" target={target_name}")

            if seq.sound_keyframes:
                for snd in seq.sound_keyframes:
                    lines.append(f"    sound: t={_fmt_float(snd['time'])} \"{snd['file']}\" pitch={_fmt_float(snd['pitch'])} pan={_fmt_float(snd['pan'])} gain={_fmt_float(snd['gain'])}")
    lines.append("")

    # Node tree
    _format_node(parser.root_node, lines, indent=0)

    return "\n".join(lines)


def _format_node(node: CCBNode, lines: list[str], indent: int):
    prefix = "  " * indent

    # Node header
    header = f"{prefix}Node: {node.class_name}"
    if node.member_var_type != 0:
        assign_type = TARGET_NAMES.get(node.member_var_type, f"?({node.member_var_type})")
        header += f" (memberVar: {node.member_var_name}, assign: {assign_type})"
    lines.append(header)

    # Animated properties
    if node.animated_sequences:
        for seq_anim in node.animated_sequences:
            lines.append(f"{prefix}  AnimatedProperties (seqId: {seq_anim.seq_id}):")
            for ap in seq_anim.props:
                type_name = PROPERTY_TYPE_NAMES.get(ap.type_id, f"UNKNOWN({ap.type_id})")
                lines.append(f"{prefix}    {ap.name} ({type_name}):")
                for kf in ap.keyframes:
                    lines.append(f"{prefix}      {_format_keyframe(kf, ap.type_id)}")

    # Properties
    if node.properties:
        lines.append(f"{prefix}  Properties:")
        for prop in node.properties:
            lines.append(f"{prefix}    {_format_property_value(prop)}")

    # Children
    if node.children:
        lines.append(f"{prefix}  Children:")
        for child in node.children:
            _format_node(child, lines, indent + 2)


# --- Main ---

def dump_ccbi(filepath: str) -> str:
    path = Path(filepath)
    data = path.read_bytes()
    parser = CCBIParser(data)
    parser.parse()
    return format_ccbi(parser, path.name)


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file.ccbi> [file2.ccbi ...]", file=sys.stderr)
        sys.exit(1)

    for i, filepath in enumerate(sys.argv[1:]):
        if i > 0:
            print("\n")
        try:
            output = dump_ccbi(filepath)
            print(output)
        except Exception as e:
            print(f"ERROR parsing {filepath}: {e}", file=sys.stderr)
            raise


if __name__ == "__main__":
    main()
