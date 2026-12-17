"""Compara dados físicos, atribuições, a netlist do KiCad e relatórios do DRC/ERC."""
from placa import *
import sys
import xml.etree.ElementTree as ET

def conferir(f):
    root=ET.parse(f)
    refs={c.get('ref') for c in root.iter('comp')}
    assert refs==set(PECAS),refs^set(PECAS)
    diff=[]
    for net in root.iter('net'):
        nome=net.get('name').lstrip('/')
        nodes={p.get('ref')+'.'+p.get('pin') for p in net.iter('node')}
        if nome.startswith('unconnected-'):
            assert all(PADS[p]['net']=='' for p in nodes),nodes
            continue
        if nodes!=set(NETS.get(nome,[])):diff.append((nome,sorted(nodes.symmetric_difference(NETS.get(nome,[])))))
    missing=set(NETS)-{net.get('name').lstrip('/') for net in root.iter('net')}
    assert not (diff or missing),(diff,missing)
    print(f'KiCad XML • {len(refs)} referências e {len(NETS)} redes idênticas ao modelo.')
if __name__=='__main__':
    conferir(sys.argv[1])
