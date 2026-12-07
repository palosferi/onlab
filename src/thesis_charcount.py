"""Count the thesis running text (chapters 1-7 without headings, figures, tables,
captions, formulas, citations): the reviewer sheet requires >= 50 000 chars.

    python src/thesis_charcount.py
"""
import re
files=['introduction','hatter','adatgyujtes','modszer','eredmenyek','elemzes','osszegzes']
total=0; per={}
for f in files:
    s=open(f'szakdolgozat/content/{f}.tex').read()
    s=re.sub(r'(?<!\\)%[^\n]*','',s)                       # comments
    for env in ['figure','table','equation','tikzpicture','longtable','tabular']:
        s=re.sub(r'\\begin\{'+env+r'\*?\}.*?\\end\{'+env+r'\*?\}','',s,flags=re.S)
    s=re.sub(r'\\(chapter|section|subsection)\*?\{[^}]*\}','',s)   # headings out
    s=re.sub(r'\\label\{[^}]*\}','',s)
    s=re.sub(r'~?\\(cite|ref)\{[^}]*\}','',s)              # citation/ref markers out
    s=re.sub(r'\\(texttt|emph|textbf)\{([^}]*)\}',r'\2',s)
    s=s.replace('\\%','%').replace('~',' ').replace('---','—').replace('--','–').replace('\\,',' ').replace('{,}',',')
    s=re.sub(r'\$([^$]*)\$',lambda m: re.sub(r'\\[a-zA-Z]+','',m.group(1)),s)
    s=re.sub(r'\\[a-zA-Z]+\*?','',s); s=s.replace('{','').replace('}','')
    s=re.sub(r'\s+',' ',s).strip()
    per[f]=len(s); total+=len(s)
print(per); print('running text, chars with spaces:', total)
