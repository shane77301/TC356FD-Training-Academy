"""Pack or unpack the member-only tree using an operator-supplied 32-byte hex key outside the repository."""
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os,sys
mode,keyfile,folder=sys.argv[1:4]
cipher=AESGCM(bytes.fromhex(Path(keyfile).read_text().strip()))
src=Path(folder).resolve()
root=Path(__file__).resolve().parent
assert root!=src and root not in src.parents
vault=root/('junior' if sys.argv[4:]==['junior'] else 'classroom' if sys.argv[4:]==['classroom'] else 'locked')
if mode=='unpack':
 for f in vault.rglob('*.bin'):
  name=f.relative_to(vault).as_posix()[:-4]
  if f.read_bytes()==b'Unavailable\n':continue
  target=src/name
  target.parent.mkdir(parents=True,exist_ok=True)
  b=f.read_bytes()
  target.write_bytes(cipher.decrypt(b[:12],b[12:],name.encode()))
elif mode=='pack':
 for f in src.rglob('*'):
  if not f.is_file():continue
  name=f.relative_to(src).as_posix()
  if f.suffix not in ['.js','.html','.pdf','.mp4','.vtt','.jpg','.docx'] or name=='sw.js':continue
  dest=vault/(name+'.bin')
  dest.parent.mkdir(parents=True,exist_ok=True)
  content=f.read_bytes()
  if dest.exists() and dest.read_bytes()!=b'Unavailable\n':
   old=dest.read_bytes()
   if cipher.decrypt(old[:12],old[12:],name.encode())==content:continue
  iv=os.urandom(12)
  dest.write_bytes(iv+cipher.encrypt(iv,content,name.encode()))
else:raise ValueError(mode)
