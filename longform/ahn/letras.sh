# Korean/Chinese letters used in the scenes -> a small font file
python3 - <<'P'
import glob,re
t=''.join(open(f).read() for f in glob.glob('esc*.js')+['nucleo.js','planos.js'] if __import__('os').path.exists(f))
c=sorted(set(re.findall(r'[\u3000-\u303f\u3130-\u318f\u4e00-\u9fff\uac00-\ud7a3]',t))); open('letras.txt','w').write(''.join(c)); print(len(c),''.join(c))
P
pyftsubset /usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc --font-number=1 --text-file=letras.txt --flavor=woff2 --output-file=fonts/kr-900.woff2
