import html, re, zipfile, pathlib
root = pathlib.Path.home()/"workspace/projects/book-fiverings-new"
books=[("1-terra/terra.md","Livro I - Terra"),("2-agua/agua.md","Livro II - Água"),("3-fogo/fogo.md","Livro III - Fogo"),("4-vento/vento.md","Livro IV - Vento"),("5-vazio/vazio.md","Livro V - Vazio")]
def inline(s):
    s=html.escape(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<em>\1</em>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s
def md_to_xhtml(text,title):
    out=[]; para=[]; lst=[]
    def flush():
        if para: out.append('<p>'+inline(' '.join(para))+'</p>'); para.clear()
        if lst: out.append('<ul>'+''.join('<li>'+inline(x)+'</li>' for x in lst)+'</ul>'); lst.clear()
    for line in text.splitlines():
        line=line.strip()
        if not line: flush(); continue
        m=re.match(r'^(#{1,3})\s+(.*)',line)
        if m:
            flush(); lvl=len(m.group(1)); out.append(f'<h{lvl}>{inline(m.group(2))}</h{lvl}>'); continue
        if line.startswith('- '):
            if para: flush()
            lst.append(line[2:]); continue
        if re.match(r'^\d+\.\s',line):
            if para: flush()
            lst.append(re.sub(r'^\d+\.\s','',line)); continue
        para.append(line)
    flush()
    body='\n'.join(out)
    return f'<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head><body>{body}</body></html>'
items=[]; docs=[]
for i,(path,title) in enumerate(books,1):
    text=(root/path).read_text(encoding='utf-8')
    docs.append((f'cap{i}.xhtml',md_to_xhtml(text,title)))
    items.append((f'cap{i}',f'cap{i}.xhtml',title))
manifest='\n'.join(f'<item id="{a}" href="{b}" media-type="application/xhtml+xml"/>' for a,b,c in items)
spine='\n'.join(f'<itemref idref="{a}"/>' for a,b,c in items)
nav='\n'.join(f'<li><a href="{b}">{html.escape(c)}</a></li>' for a,b,c in items)
opf=f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="uid" version="3.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">urn:uuid:book-fiverings-yagasaki7k</dc:identifier>
<dc:title>O Livro dos Cinco Anéis</dc:title>
<dc:creator>Miyamoto Musashi</dc:creator>
<dc:language>pt-BR</dc:language>
<dc:description>Renderização em português brasileiro do tratado de estratégia de Miyamoto Musashi (1645), original em domínio público.</dc:description>
<meta property="dcterms:modified">2026-12-31T00:00:00Z</meta>
</metadata>
<manifest>{manifest}<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="css" href="style.css" media-type="text/css"/></manifest>
<spine>{spine}</spine></package>'''
navdoc=f'<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Sumário</title></head><body><nav epub:type="toc"><h1>Sumário</h1><ol>{nav}</ol></nav></body></html>'
css='body{font-family:serif;line-height:1.6;margin:5%}h1{text-align:center}h2{margin-top:1.4em}p{text-align:justify}'
out=pathlib.Path.home()/"workspace/your_files/o-livro-dos-cinco-aneis.epub"
with zipfile.ZipFile(out,'w') as z:
    z.writestr('mimetype','application/epub+zip',compress_type=zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml','<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    z.writestr('OEBPS/content.opf',opf)
    z.writestr('OEBPS/nav.xhtml',navdoc)
    z.writestr('OEBPS/style.css',css)
    for name,doc in docs: z.writestr('OEBPS/'+name,doc)
print(out, out.stat().st_size)
