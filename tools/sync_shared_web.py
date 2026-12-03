"""Copy or check generated shared web modules. Never hand-edit consumer copies."""
from pathlib import Path
import argparse
import shutil


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('destination')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]/'shared/web'
    destination=Path(args.destination)
    files=['backup.js','config.js','ui.css']
    if args.check:
        changed=[name for name in files if not (destination/name).is_file() or (destination/name).read_bytes()!=(source/name).read_bytes()]
        if changed:raise SystemExit('Shared modules differ: '+', '.join(changed))
        print('Shared web modules match the pinned source')
    else:
        destination.mkdir(parents=True,exist_ok=True)
        for name in files:shutil.copyfile(source/name,destination/name)
        print('Shared web modules synchronized')


if __name__=='__main__':main()
