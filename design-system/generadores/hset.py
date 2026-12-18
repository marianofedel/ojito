import re,json
def set_h(path, h):
    s=open(path).read()
    m=re.search(r'(<div style="position: relative; width: \d+px; height: )(\d+)(px)',s)
    old=int(m.group(2)); s=s[:m.start(2)]+str(h)+s[m.end(2):]
    s=re.sub(r'("\$preview": \{"width": \d+, "height": )\d+',r'\g<1>%d'%h,s)
    open(path,'w').write(s); return old
