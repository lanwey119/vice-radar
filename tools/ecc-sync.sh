#!/usr/bin/env bash
# Sincroniza la biblioteca ECC (solo .md, sin código ejecutable) en .claude/ecc y regenera INDEX.tsv.
# Uso: tools/ecc-sync.sh [ref]   (por defecto: HEAD de main de affaan-m/everything-claude-code)
set -euo pipefail
root="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; dst="$root/.claude/ecc"; ref="${1:-HEAD}"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git clone -q --filter=blob:none --no-checkout https://github.com/affaan-m/everything-claude-code.git "$tmp/src"
git -C "$tmp/src" sparse-checkout set --no-cone '/agents/**/*.md' '/skills/**/*.md' '/commands/**/*.md' '/LICENSE' '/VERSION'
git -C "$tmp/src" checkout -q "$ref"
rm -rf "$dst"; mkdir -p "$dst"
cp -r "$tmp/src"/{agents,skills,commands,LICENSE,VERSION} "$dst/"
echo "$(git -C "$tmp/src" rev-parse HEAD)" > "$dst/COMMIT"
python3 -I - "$dst" "$tmp/src" <<'PY'
import sys,re,os,glob
dst,src=sys.argv[1],sys.argv[2]
def meta(p):
    t=open(p,errors='ignore').read(5000)
    m=re.search(r'^description:\s*["\']?(.+?)["\']?\s*$',t,re.M)
    return re.sub(r'\s+',' ',m.group(1))[:140] if m else ''
rows=[]
for p in sorted(glob.glob(f'{dst}/agents/*.md')):
    rows.append(('agent',os.path.basename(p)[:-3],p,meta(p)))
for p in sorted(glob.glob(f'{dst}/commands/*.md')):
    rows.append(('command',os.path.basename(p)[:-3],p,meta(p)))
for p in sorted(glob.glob(f'{dst}/skills/*/SKILL.md')):
    d=os.path.dirname(p); n=os.path.basename(d)
    code=any(not f.endswith('.md') for _,_,fs in os.walk(os.path.join(src,'skills',n)) for f in fs)
    rows.append(('skill'+('*' if code else ''),n,p,meta(p)))
root=os.path.dirname(os.path.dirname(dst))
with open(f'{dst}/INDEX.tsv','w') as f:
    f.write('# tipo\tnombre\truta\tdescripción  (skill* = el original trae scripts no importados)\n')
    for t,n,p,d in rows: f.write(f'{t}\t{n}\t{os.path.relpath(p,root)}\t{d}\n')
print(len(rows),'entradas')
PY
du -sh "$dst" | cut -f1
