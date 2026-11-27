"""Offline deployment backup: stop ONLY the marketing service and mail timer first."""
import argparse, sqlite3, tarfile, tempfile
from pathlib import Path
from datetime import datetime, timezone

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--destination',type=Path,required=True)
p.add_argument('--database',type=Path,default=Path('db.sqlite3'))
p.add_argument('--media',type=Path,default=Path('media'))
a=p.parse_args()
if not a.database.is_file(): p.error('Database does not exist; this script supports SQLite only.')
a.destination.mkdir(parents=True,exist_ok=True)
name='website-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.tar.gz'
with tempfile.TemporaryDirectory() as tmp:
    snapshot=Path(tmp)/'db.sqlite3'
    with sqlite3.connect(a.database.resolve().as_uri()+'?mode=ro',uri=True) as src, sqlite3.connect(snapshot) as dst:
        src.backup(dst)
        if dst.execute('pragma integrity_check').fetchone()[0] != 'ok': raise RuntimeError('Integrity check failed')
    # Destination must be outside public static and media paths.
    for public_root in (a.media,Path('static'),Path('staticfiles')):
        if public_root.resolve() in a.destination.resolve().parents or a.destination.resolve()==public_root.resolve(): p.error('Destination must be outside public roots.')
    with (a.destination/name).open('xb') as stream:
        import os
        os.chmod(stream.name,0o600)
        with tarfile.open(fileobj=stream,mode='w:gz') as tar:
            tar.add(snapshot,arcname='db.sqlite3')
            if a.media.is_dir(): tar.add(a.media,arcname='media')
print(a.destination/name)
