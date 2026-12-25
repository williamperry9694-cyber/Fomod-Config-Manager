#!/usr/bin/env python3
"""Puts tr(...) around the text people see. Run it again after adding code: text that's wrapped already is left alone.
    python3 tools/languages/wrap_text.py [--list]"""
import ast, glob, keyword, os, re, sys
from find_text import scan, context, is_text, visible
HERE=os.path.dirname(os.path.abspath(__file__)); PKG=os.path.join(HERE,'..','..','fomod_config_manager')
SKIP_FILES={'lang','content','forms_layout'}
# text the code compares, saves or looks things up by: (file, function or '', text pattern)
KEEP=[('engine',f,'.*') for f in('used_by','guess_category','config_section','find_7z','overrides_path','reports_path')]+[
 ('engine','',r'Fomod (&|and) Config Manager|FOMOD Manager|Patch Watch|calientetools.*|pandora behav.*|Weapons|Faces, .*|Texture size .*|Audio|Interface|Body.*|Styles.*|Armor.*|C:/Pro.*|SKSE plugin$x|# .*|FOMOD Plus|Other|Active|Inactive|Missing'),
 ('__init__','',r'Fomod & Config Manager|Skyrim Special Edition|Skyrim|C:/Program Files.*|patch backups|Overwrite|Other|Converted plugins|Config Changes|Consolas|History$x|Activity|Before opening.*|Before sorting|Before going back|\\s*|\*Nothing found\.\*$x'),
 ('__init__','_fill_language','English'),('engine','day_name','.*'),('forms','many','.*'),('__init__','_paths','.*'),('__init__','_migrate','.*'),('__init__','_report_issue','.*'),('__init__','_form_report','.*'),('__init__','_cfg_visible','.*'),('__init__','_cfg_projects','Settings'),
 ('installer','','Fomod and Config Manager|C:/.*|Missing|Active|Inactive'),('installer','_report_page','.*'),('installer','name','.*'),('installer','_report_tags','.*'),('forms','kind','.*'),('forms','evidence','.*'),
 ('creator','','fomod projects|00 Always installed.*|Consolas|Optional$|Recommended$|Required$|Options$|Choose$|Make a FOMOD$k'),('creator','_report_issue','.*'),('creator','_report','.*'),
 ('editor','','original \\(first backup\\)|before your edit|before putting your copy back|your copy until now|Found in the folder|Config Changes|before restoring .*|Before opening.*'),('editor','_report_issue','.*'),('editor','_report','.*'),
 ('memory','items',r'Column widths|Installer index|Edited files check|Last scan results|History|Activity log|Crash log'),
 ('detect','',r'original \(from .*'),('loadorder','','First start of the day| --.*'),('forms','','(?:placed|potion|armor|skill|body|crafting|combat|dialogue|effect|harvestable|form|global|game|head|image|loading|leveled|magic|misc|navigation|soul|sound|static|texture) [a-z ]+|AI package|word of power|What changes|Converted plugins|What stays the same'),
 ('fomod','_x','.*'),('finder','',r'.* nexusmods'),('patcher','','patch backups'),('crashcatch','',r"# .*|Clicked .*|the window|\{\}, line .*|Fomod & Config Manager|Crash$"),('crashcatch','details','.*'),('crashlog','','.*'),
 ('report','open_issue','.*'),('report','','Plugin error'),('entry','','Clicked .*|.*unavailable|.*(?:hasn\'t|have|works).*|MO2\'s top bar|Clicking the F.*|F badge can.*|Fomod && Config Manager'),]
# bits of English grammar: a translation leaves them out and words the sentence its own way
GRAMMAR={'','s','es','y','ies','is','are','isn','aren','was','were','has','have','it','them','its','their',' goes','s go','y was','ies were','goes','go','n','match','matches','entry','entries','this','these','that','those'}
ONLY={'fomod':r'ModuleConfig.xml is not.*|"\{\}": pick.*|at least one'}
FORCE={'No requirement listed','Temporary files','Always installed'}      # compared with itself: both sides become the same
FILES=re.compile(r'\.(json|md|txt|info|exe)$')
def func(n):
    p=getattr(n,'_p',None); out=[]
    while p is not None:
        if isinstance(p,(ast.FunctionDef,ast.AsyncFunctionDef)): out.append(p.name)
        p=getattr(p,'_p',None)
    return out
def in_call(n,names):
    p=getattr(n,'_p',None)
    while p is not None and not isinstance(p,ast.stmt):
        if isinstance(p,ast.Call):
            f=p.func.attr if isinstance(p.func,ast.Attribute) else getattr(p.func,'id','')
            if f in names: return True
            if f=='join' and isinstance(p.func,ast.Attribute) and isinstance(p.func.value,ast.Attribute) and p.func.value.attr=='path': return True
        p=getattr(p,'_p',None)
    return False
def inf_only(n): return isinstance(getattr(n,'_p',None),(ast.IfExp,ast.BinOp))
def shown(b,n,s):
    if isinstance(getattr(n,'_p',None),ast.Call) and getattr(n._p.func,'id','')=='tr': return False
    if s in FORCE: return True
    if inf_only(n) and s in GRAMMAR: return False
    if context(n) or in_call(n,{'act','log','step','name','open_issue','note','isfile'}): return False
    inf=False; p=getattr(n,'_p',None)
    while p is not None and not isinstance(p,ast.stmt):
        if isinstance(p,ast.FormattedValue): inf=True
        p=getattr(p,'_p',None)
    word=inf and isinstance(getattr(n,'_p',None),(ast.IfExp,ast.BoolOp)) and re.fullmatch(r"\W*(?:[a-z][a-z' ]{2,}|on|off)\W*",s) and not s in('none','white','gray','bold','black','inherit','transparent')
    if not (is_text(s) or word): return False
    if FILES.search(s) and s!='Pick 7z.exe' and 'crash log' not in s.lower()[:3]: 
        if not re.search(r'[a-z] [a-z]+ [a-z]',s) : return False
    f=func(n)
    if b in ONLY and not re.fullmatch(ONLY[b],s): return False
    return not any(b==kb and (not kf or kf in f) and re.fullmatch(rx,s,re.S) for kb,kf,rx in KEEP)
def value_name(e,used):
    x=e
    while isinstance(x,(ast.Call,ast.Subscript,ast.Attribute,ast.BinOp,ast.IfExp,ast.BoolOp,ast.Starred)):
        if isinstance(x,ast.BinOp):
            c=[y for y in(x.left,x.right) if isinstance(y,ast.Constant) and isinstance(y.value,str)]
            if c and c[0].value.isalpha() and len(c[0].value)<4: x=ast.Name(id=c[0].value); break
            x=x.left; continue
        if isinstance(x,ast.IfExp):
            a=[y.value for y in(x.body,x.orelse) if isinstance(y,ast.Constant) and isinstance(y.value,str)]
            if len(a)==2 and set(a)&{'y','ies'}: x=ast.Name(id='y')
            elif len(a)==2 and set(a)=={'s',''} or set(a)=={'','es'} and len(a)==2: x=ast.Name(id='s')
            elif len(a)==2 and set(a)<=GRAMMAR: x=ast.Name(id='end')
            else: x=ast.Name(id='what')
            break
        if isinstance(x,ast.BoolOp): x=x.values[0]; continue
        if isinstance(x,ast.Call):
            f=x.func
            n=f.attr if isinstance(f,ast.Attribute) else getattr(f,'id','')
            if n=='len' : x=x.args[0]; x=ast.Name(id='n') ; break
            if n in('sum','count'): x=ast.Name(id='n'); break
            if n in('join',) and x.args: 
                a=x.args[0]; x=a.elt if isinstance(a,(ast.GeneratorExp,ast.ListComp)) else a; 
                if isinstance(x,ast.JoinedStr): x=ast.Name(id='list')
                continue
            if n in('escape','e','str','sorted','clean','basename','cell','fmt') and x.args: x=x.args[0]; continue
            if isinstance(f,ast.Attribute): 
                if n in('get','pop') and x.args and isinstance(x.args[0],ast.Constant): x=ast.Name(id=str(x.args[0].value)); break
                x=f.value if n in('strip','lower','upper','text','split','replace','rstrip','lstrip','currentData','strftime') else ast.Name(id=n); continue
            x=ast.Name(id=n or 'x'); break
        if isinstance(x,ast.Subscript):
            if isinstance(x.slice,ast.Constant) and isinstance(x.slice.value,str): x=ast.Name(id=x.slice.value); break
            x=x.value; continue
        if isinstance(x,ast.Attribute): x=ast.Name(id=x.attr); break
    n=getattr(x,'id','x'); n=re.sub(r'\W+','_',n).strip('_').lower() or 'x'
    if n[0].isdigit() or keyword.iskeyword(n) or n=='text' : n='v_'+n
    base,i=n,2
    while n in used: n=f'{base}{i}'; i+=1
    used.add(n); return n
def lit(s,col,force_q=None):
    q=lambda x: repr(x)
    if len(s)<=100: return q(s)
    parts=[]; 
    while len(s)>104:
        k=s.rfind(' ',40,104)+1 or 104; parts.append(s[:k]); s=s[k:]
    parts.append(s); return ('\n'+' '*(col+3)).join(q(x) for x in parts)
class Conv:
    def __init__(s,path):
        s.b=os.path.basename(path)[:-3]; s.src,s.t,s.found=scan(path); s.lines=s.src.encode().split(b'\n')
        s.off=[0]
        for l in s.lines: s.off.append(s.off[-1]+len(l)+1)
        s.raw=s.src.encode(); s.want={id(n) for n,v,f in s.found if shown(s.b,n,v)}; s.done=[]
    def pos(s,n): return s.off[n.lineno-1]+n.col_offset, s.off[n.end_lineno-1]+n.end_col_offset
    def render(s,n,lo=None,hi=None):
        """source of node n with wrapped text inside it"""
        a,b=s.pos(n) if lo is None else(lo,hi); hits=[]
        def walk(x):
            for c in ast.iter_child_nodes(x):
                if id(c) in s.want: hits.append(c)
                else: walk(c)
        if id(n) in s.want and lo is None: return s.wrap(n)
        walk(n); hits.sort(key=lambda x:s.pos(x)[0]); out=b''; at=a
        for h in hits:
            ha,hb=s.pos(h); out+=s.raw[at:ha]+s.wrap(h); at=hb
        return out+s.raw[at:b]
    def wrap(s,n):
        a,b=s.pos(n)
        if isinstance(n,ast.Constant):
            s.done.append(n.value); seg=s.raw[a:b]
            return b'tr('+re.sub(rb'\n( *)',lambda m:b'\n'+m[1]+b'   ',seg)+b')'
        used=set(); t=''; args=[]; seen={}
        for v in n.values:
            if isinstance(v,ast.Constant): t+=v.value.replace('{','{{').replace('}','}}'); continue
            code=s.render(v.value).decode(); spec=''.join(x.value for x in v.format_spec.values) if v.format_spec else ''
            conv='!'+chr(v.conversion) if v.conversion!=-1 else ''
            if v.format_spec and any(not isinstance(x,ast.Constant) for x in v.format_spec.values): raise SystemExit(f'{s.b}:{n.lineno} spec')
            if code in seen: nm=seen[code]
            else: nm=seen[code]=value_name(v.value,used); args.append(f'{nm}={code}')
            t+='{'+nm+conv+(':'+spec if spec else '')+'}'
        s.done.append(t); col=n.col_offset
        if not args: t=t.replace('{{','{').replace('}}','}')
        return ('tr('+lit(t,col)+''.join(', '+x for x in args)+')').encode()
    def run(s):
        return s.render(s.t,0,len(s.raw)).decode()
if __name__=='__main__':
    for p in sorted(glob.glob(PKG+'/*.py')):
        b=os.path.basename(p)[:-3]
        if b in SKIP_FILES: continue
        c=Conv(p)
        if '--list' in sys.argv:
            for n,v,f in sorted(c.found,key=lambda x:x[0].lineno):
                if id(n) not in c.want and (is_text(v) ) and not (isinstance(getattr(n,'_p',None),ast.Call) and getattr(n._p.func,'id','')=='tr'): print(f'{b}:{n.lineno}',repr(v[:90]),context(n))
            continue
        new=c.run()
        if c.done:
            if not re.search(r'^from \.lang import',new,re.M):
                t=ast.parse(new); ls=new.split('\n'); last=[]
                for x in t.body:
                    if isinstance(x,(ast.Import,ast.ImportFrom)): last.append(x)
                    elif last: break
                rel=[x for x in last if isinstance(x,ast.ImportFrom) and x.level]
                k=(rel or last)[-1].end_lineno if last else 1
                ls.insert(k,('' if rel else '\n')+'from .lang import tr'); new='\n'.join(ls)
            ast.parse(new); open(p,'w',encoding='utf8',newline='').write(new)
        print(b,len(c.done))
