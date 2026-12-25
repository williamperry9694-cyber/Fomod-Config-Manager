"""Finds the text people see in the plugin's code. Shared by wrap_text.py and make_template.py."""
import ast, glob, os, re
CALL_SKIP={'startswith','endswith','split','rsplit','join','replace','find','rfind','index','strip','lstrip','rstrip','get','pop','setdefault','open','encode','decode',
 'setStyleSheet','getattr','setattr','hasattr','setObjectName','property','setProperty','pluginSetting','setPluginSetting','_setting','_on','compile','sub','match','search','findall','finditer','fullmatch','split','strftime','strptime',
 'fromkeys','count','partition','rpartition','import_module','QColor','add_argument','exec_','field','Struct','unpack','pack','unpack_from','WinDLL','CDLL','Popen','run','find_library','iter','act'}
def parents(t):
    for n in ast.walk(t):
        for c in ast.iter_child_nodes(n): c._p=n
def tmpl(n): return ''.join(v.value if isinstance(v,ast.Constant) else '{}' for v in n.values)
def visible(s):
    x=re.sub(r'<style.*?</style>','',s,flags=re.S); x=re.sub(r'<[^<>]*>?','',x); x=re.sub(r'&\w+;','',x); return x.replace('{}','')
def is_text(s):
    v=visible(s)
    if not re.search(r'[A-Za-z]{2}',v): return False
    if re.search(r'(^|[;\s{])[a-z-]+\s*:\s*[^;]*;|\(\?|\\[bdsw]',s) and not re.search(r'([A-Za-z]+,? ){4}',v): return False   # css / regex
    if re.fullmatch(r'\S*[\\/._]\S*',v.strip()) : return False
    if re.search(r'[A-Za-z]{2,}[,.:;!?…]?\s+\S*[A-Za-z(]',v): return True
    if re.search(r"^[A-Za-z]+ (?:/|→) [a-z]+$|\b[A-Z]\w+ [a-z]{3,}|^\W*[A-Z][a-z]{2,}:|weight 0|[A-Za-z][A-Za-z']+ [a-z]{2,}|^\W*[A-Z][a-z]+-[a-z]+\W*$",v): return True
    return bool(re.match(r'\W*[A-Z][a-z]{2,}\W*$',v)) or (bool(re.search(r'[A-Za-z]{2,}',v)) and s!=s.strip()) or '{}' in s and bool(re.search(r'[a-z]{3,}',v))
def context(n):
    """'' = shown, else why it must stay as it is"""
    c=n; p=getattr(n,'_p',None)
    while p is not None:
        if isinstance(p,ast.Compare): return 'compare'
        if isinstance(p,ast.Subscript) and c is p.slice: return 'subscript'
        if isinstance(p,ast.Dict) and c in p.keys: return 'dictkey'
        if isinstance(p,ast.Call) and c is not p.func:
            f=p.func.attr if isinstance(p.func,ast.Attribute) else getattr(p.func,'id','')
            if f=='replace' and len(p.args)>1 and c is p.args[1] : pass
            elif f in('get','pop','getattr','setdefault') and len(p.args)>1 and c is p.args[1]: pass
            elif f in CALL_SKIP: 
                if f=='join' : pass
                else: return 'call '+f
            return ''
        if isinstance(p,ast.Attribute) and isinstance(getattr(p,'_p',None),ast.Call) and p.attr=='join': return 'joiner'
        if isinstance(p,(ast.Set,)): return 'set'
        if isinstance(p,ast.arguments): return 'default'
        if isinstance(p,ast.stmt):
            return ''
        c,p=p,getattr(p,'_p',None)
    return ''
def scan(path):
    src=open(path,encoding='utf8').read(); t=ast.parse(src); parents(t); out=[]
    doc=set(); infs=set()
    for n in ast.walk(t):
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant): doc.add(id(n.value))
        if isinstance(n,ast.JoinedStr):
            for v in n.values:
                infs.add(id(v))
                if isinstance(v,ast.FormattedValue) and v.format_spec: infs.add(id(v.format_spec)); infs.update(id(x) for x in v.format_spec.values)
    for n in ast.walk(t):
        if id(n) in doc or id(n) in infs: continue
        if isinstance(n,ast.Constant) and isinstance(n.value,str): out.append((n,n.value,False))
        elif isinstance(n,ast.JoinedStr): out.append((n,tmpl(n),True))
    return src,t,out
