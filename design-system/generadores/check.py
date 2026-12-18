import sys,re
from html.parser import HTMLParser
VOID={'br','img','input','meta','link','hr','source','col','area','base','wbr','path','circle','rect','line','polyline','polygon','ellipse','use','stop'}
class C(HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.err=[]
    def handle_starttag(s,t,a):
        if t not in VOID: s.st.append(t)
    def handle_startendtag(s,t,a): pass
    def handle_endtag(s,t):
        if t in VOID: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.err.append((t, s.st[-3:], s.getpos()))
for f in sys.argv[1:]:
    s=open(f).read()
    body=s[s.find('<x-dc>'):s.find('</x-dc>')+7]
    c=C(); c.feed(body)
    keys=set(re.findall(r"(\w+): '",s[s.find('renderVals'):]))|{'heroAccent'}
    holes=set(re.findall(r'\{\{(\w+)\}\}',body))
    miss=holes-keys-set(re.findall(r'(\w+):',s[s.find('renderVals'):]))
    print(f.split('/')[-1], 'unclosed', c.st[:5], 'errs', c.err[:3], 'missing', miss)
