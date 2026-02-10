import re
from enum import Enum
import sys
from collections import deque
import subprocess as sbp
from pathlib import Path
import glob

class mkvar(Enum):
    CC = 1
    CFLAGS = 2 

i = 0
text = []       
var = {}        #stores the variables as {variable : value}
tar = {}        #stores the targets as {target:dependencies}
cmd = {}        #stores the commands as {target:command}

s = deque()     #stack to store priorities of targets to build

file = max(Path(".").glob("*.mk"),key= lambda f: f.stat().st_mtime)

with open(file, "r") as fl:
    text = fl.read()

text = re.split(r'([ \n\t])', text)
text = [p for p in text if p not in ['', ' ']]

def invar(v):
    return v in mkvar.__members__

def getnword():
    global i
    if i >= len(text):
        return None
    word = text[i]
    i += 1
    return word

def getpword():
    global i
    i -= 1
    return text[i]

def getcword():
    global i
    if i == 0:
        return None
    return text[i - 1]

#data for mapping (By separating target, dependencies and commands)
def create_map():
    while i < len(text):
        word = getnword()
        if word is None:
            break
        if invar(word) and getnword() == "=":
            val = []
            t = getnword()
            while t not in ['\n', '\n\t', None]:
                val.append(t)
                t = getnword()
            prf = "$("
            sfx = ")"
            word = prf+word+sfx
            var[word] = ' '.join(val)
        elif ':' in word:
            target = word.replace(':', '')
            deps = []
            t = getnword()
            while t not in ['\n', '\n\t', None]:
                deps.append(t)
                t = getnword()
            tar[target] = deps
            deps = []

            while t in ['\n','\t','\n\t']:
                t = getnword()
            while t not in ['\n','\n\t',None]:
                deps.append(t)
                t = getnword()
            cmd.update({target:deps})
        

#creates stack 
def map_route(node):
    for k, v in node.items():       
        if k not in s:
            s.append(k)
        for vs in v:
            if vs in tar:             
                map_route({vs: tar[vs]})
            else:
                s.append(vs)
    return s


def chkmap():
    while s: 
        p = s.pop()
        for c in cmd:
            for v in var:
                if v in cmd[c]:
                   cmd[c] = [var[v] if nc == v else nc for nc in cmd[c]]
        sbp.run(cmd[p])
        cmd.pop(p)
try:
    create_map()

    if len(sys.argv) == 2:
        cc = sys.argv[1]
    elif len(sys.argv) > 2:
        print("No. of arguments exceeds the limit!!!")    
    else:
        cc = list(tar.keys())[0]

    s = map_route({cc: tar[cc]})
    chkmap()

    # print(f"var: {var}\ntar: {tar}\ncmd: {cmd}\ns: {s}")

finally:
    tar.clear()
    var.clear()
    cmd.clear()
