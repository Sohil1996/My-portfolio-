import re, glob, sys
root = sys.argv[1] if len(sys.argv) > 1 else 'site'
def fix(t):
    t = re.sub(r'(new URL\(`[^`]*`,)`/_fc/', r'\1location.origin+`/_fc/', t)
    t = t.replace('await import(`https://framer.com/edit/init.mjs`)', '({createEditorBar:()=>(()=>null)})')
    return t
n=0
for f in glob.glob(root + '/_fc/**/*.mjs', recursive=True) + glob.glob(root + '/_fc/**/*.js', recursive=True):
    t = open(f, encoding='utf-8', errors='replace').read(); u = fix(t)
    if u != t: open(f, 'w', encoding='utf-8').write(u); n += 1
print('patched', n)
