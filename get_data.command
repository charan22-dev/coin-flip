#!/bin/bash
# Downloads the two public datasets and checks each file is exactly the published one.
cd "$(dirname "$0")" || exit 1
mkdir -p data/raw
ok=1
get() {
  out="data/raw/$1"
  echo "Downloading $1 ..."
  curl -fL --retry 3 -o "$out.part" "$2" || { echo "FAILED: could not download $1"; ok=0; return; }
  if [ "$(shasum -a 256 "$out.part" | cut -d' ' -f1)" = "$3" ]; then
    mv "$out.part" "$out"; echo "OK: $1 matches the published file"
  else
    echo "FAILED: $1 does not match the published file"; ok=0
  fi
}
get upworthy_exploratory.csv https://osf.io/download/3vqmp/ 8368313b060f4015a0c6fb34e6d788163cee29554144aba9390b14922eb9d8ce
get asos.csv https://osf.io/download/hq8sc/ aa0cc3f8304fac545f232ec0bc363373f932919f6e72e28908958bc10651ce22
echo
if [ $ok = 1 ]; then echo "All done. You can close this window."; else echo "Something failed. Send Claude the text above."; fi
