"""Read static Noita image and English text members without running game code."""
from collections import Counter
import ctypes as ct
import hashlib
import io
import os
from pathlib import Path
import re
import struct
import zlib

for thread_var in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                   'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[thread_var] = '1'

from PIL import Image
from psd_tools import PSDImage
import pefile

from historical_wak_source import read_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/runeart_1433_20261118'
GEN = OUT / 'generated'
GAME = Path('/Users/vycdev/noita_game')
BUILDS = {'current': ('noita.exe',), 'oct2020': ('noita.exe', 'noita_dev.exe')}
IMAGE_EXT = {'.png', '.png~', '.psd', '.bmp', '.jpg', '.jpeg', '.gif', '.ico',
             '.tif', '.tiff', '.webp', '.plz'}
PNG = b'\x89PNG\r\n\x1a\n'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def archive(build):
    raw = (GAME / build / 'data/data.wak').read_bytes()
    count = struct.unpack_from('<I', raw, 4)[0]
    first, index = read_index(io.BytesIO(raw), len(raw), count)
    info = dict(build=build, sha256=sha(raw), bytes=len(raw), members=count,
                index_bytes=first, suffixes=dict(Counter(Path(n).suffix for n in index)))
    return raw, index, info


def member(raw, index, name):
    row = index[name]
    return raw[row['offset']:row['offset'] + row['bytes']]


def image_signature(data):
    return (data.startswith((PNG, b'8BPS', b'BM', b'GIF87a', b'GIF89a', b'\xff\xd8\xff',
                             b'II*\0', b'MM\0*', b'\0\0\x01\0')) or
            (data[:4] == b'RIFF' and data[8:12] == b'WEBP'))


def fastlz():
    lib = ct.CDLL(str(GEN / 'fastlz.dylib'))
    func = lib.fastlz_decompress
    func.argtypes = (ct.c_void_p, ct.c_int, ct.c_void_p, ct.c_int)
    func.restype = ct.c_int
    return func


def plz_image(data, decompress):
    version, w_sign, h_sign, channels, size, expected = struct.unpack_from('<IiiIII', data)
    w, h = abs(w_sign), abs(h_sign)
    assert version == 1 and channels == 4 and size == len(data) - 24 and expected == w * h * 4
    if size == expected:
        decoded = data[24:]
    else:
        dest = ct.create_string_buffer(expected)
        assert decompress(data[24:], size, dest, expected) == expected, 'FastLZ size mismatch'
        decoded = dest.raw
    return Image.frombytes('RGBA', (w, h), decoded)


def raster(data, name, decompress):
    if name.endswith('.plz'):
        yield 'plz', plz_image(data, decompress), (0, 0)
    elif data.startswith(b'8BPS'):
        psd = PSDImage.open(io.BytesIO(data))
        merged = psd.topil()
        if merged is not None:
            yield 'psd-merged', merged, (0, 0)
        for i, layer in enumerate(psd.descendants()):
            img = layer.topil()
            if img is not None:
                yield f'psd-layer-{i}', img, layer.bbox[:2]
            if layer.has_mask():
                img = layer.mask.topil()
                if img is not None:
                    yield f'psd-mask-{i}', img, layer.mask.bbox[:2]
    else:
        with Image.open(io.BytesIO(data)) as original:
            if original.format == 'ICO':
                for size in sorted(original.ico.sizes()):
                    yield f'icon-{size[0]}x{size[1]}', original.ico.getimage(size), (0, 0)
            else:
                for i in range(getattr(original, 'n_frames', 1)):
                    original.seek(i)
                    yield f'{original.format.lower()}-{i}', original.convert('RGBA'), (0, 0)


def pngs_in_exe(data, failures):
    for xor in (0, 42):
        lookup = bytes(i ^ xor for i in range(256))
        signature = PNG.translate(lookup)
        for m in re.finditer(re.escape(signature), data):
            start = m.start()
            buf = data[start:start + 8 * 1024 * 1024].translate(lookup)
            stop = 8
            try:
                while stop + 12 <= len(buf):
                    length = struct.unpack_from('>I', buf, stop)[0]
                    end = stop + 8 + length
                    if end + 4 > len(buf):
                        raise ValueError('PNG chunk exceeds extraction window')
                    chunk = buf[stop + 4:end]
                    if zlib.crc32(chunk) != struct.unpack_from('>I', buf, end)[0]:
                        raise ValueError('PNG chunk CRC')
                    stop = end + 4
                    if chunk == b'IEND':
                        yield f'embedded-{start:08x}-xor{xor}', buf[:stop], start
                        break
                else:
                    raise ValueError('No IEND')
            except (ValueError, struct.error) as exc:
                failures.append(dict(offset=start, xor=xor, error=str(exc)))


def pe_rasters(raw):
    pe = pefile.PE(data=raw, fast_load=True)
    key = pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_RESOURCE']
    pe.parse_data_directories(directories=[key])
    root = getattr(pe, 'DIRECTORY_ENTRY_RESOURCE', None)
    if root is None:
        return
    for type_entry in root.entries:
        if type_entry.id not in (1, 2, 3):
            continue
        for image in type_entry.directory.entries:
            for lang in image.directory.entries:
                leaf = lang.data.struct
                data = pe.get_data(leaf.OffsetToData, leaf.Size)
                source = f'pe-resource-{type_entry.id}-{image.id or image.name}-{lang.id}'
                part = data
                if type_entry.id == 2:  # Windows DIB resource
                    palette = struct.unpack_from('<I', data, 32)[0]
                    bpp = struct.unpack_from('<H', data, 14)[0]
                    offset = struct.unpack_from('<I', data)[0] + 4 * (palette or (1 << bpp if bpp <= 8 else 0))
                    part = struct.pack('<2sIII', b'BM', len(data) + 14, 0, offset + 14) + data
                elif not data.startswith(PNG):
                    if type_entry.id == 1:  # Cursor resource opens with a hotspot pair.
                        data = data[4:]
                    w, h = struct.unpack_from('<ii', data, 4)
                    part = (struct.pack('<HHH', 0, 1, 1) +
                            struct.pack('<BBBBHHII', w % 256, (abs(h) // 2) % 256, 0, 0, 1, 32,
                                        len(data), 22) + data)
                yield source, part, pe.get_offset_from_rva(leaf.OffsetToData)


def sources(stats, errors):
    decompress = fastlz()
    for build, executables in BUILDS.items():
        raw, index, meta = archive(build)
        stats.append(meta)
        for name, entry in sorted(index.items()):
            start, size = entry['offset'], entry['bytes']
            if Path(name).suffix.lower() not in IMAGE_EXT and not image_signature(raw[start:start + min(16, size)]):
                continue
            yield from decode_member(raw[start:start + size], build, name, 'data/data.wak', start,
                                     decompress, errors)
        for name in executables:
            raw = (GAME / build / name).read_bytes()
            invalid = []
            stats.append(dict(build=build, file=name, sha256=sha(raw), bytes=len(raw),
                              rejected_png_signatures=invalid))
            for locator, part, start in pngs_in_exe(raw, invalid):
                yield from decode_member(part, build, locator, name, start, decompress, errors)
            for locator, part, start in pe_rasters(raw):
                yield from decode_member(part, build, locator, name, start, decompress, errors)


def decode_member(data, build, name, container, offset, decompress, errors):
    meta = dict(build=build, source=name, container=container, offset=offset,
                encoded_bytes=len(data), encoded_sha256=sha(data))
    try:
        for kind, image, origin in raster(data, name, decompress):
            yield dict(meta, raster=kind, layer_origin=list(origin)), image.convert('RGBA')
    except (OSError, ValueError, AssertionError, IndexError, struct.error) as exc:
        errors.append(dict(meta, error=repr(exc)))
