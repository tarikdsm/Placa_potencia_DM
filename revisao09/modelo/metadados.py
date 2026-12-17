"""Remove do PNG somente os campos de texto e EXIF do Blender, inclusive o caminho local."""
from pathlib import Path
import struct
for img in (Path(__file__).resolve().parents[1]/'3d').glob('*.png'):
    data=img.read_bytes()
    out=[data[:8]]
    i=8
    while i<len(data):
        size,tag=struct.unpack_from('>I4s',data,i)
        j=i+12+size
        if tag not in (b'eXIf',b'tEXt',b'iTXt',b'zTXt',b'tIME'):
            out.append(data[i:j])
        i=j
    assert i==len(data) and tag==b'IEND'
    if len(b''.join(out))!=len(data):img.write_bytes(b''.join(out))
