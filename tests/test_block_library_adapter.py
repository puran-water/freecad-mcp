"""MCP discovery delegates to the single shared block library."""
from freecad_mcp import asset_tools


class Tools:
    def __init__(self): self.functions={}
    def tool(self):
        def register(function):
            self.functions[function.__name__]=function
            return function
        return register


def test_catalog_wrapper_calls_shared_library(monkeypatch):
    calls=[]
    def catalog(*args,**kwargs):
        calls.append((args,kwargs));return {'from':'block_library'}
    monkeypatch.setattr(asset_tools.block_library,'catalog',catalog)
    server=Tools();asset_tools.register_asset_tools(server)
    result=server.functions['cad_library_catalog'](family='tank_open',asset_root='library',slug='tank.example')
    assert result=={'ok':True,'result':{'from':'block_library'}}
    assert calls==[(('library',),dict(family='tank_open',query=None,limit=20,offset=0,view='summary',slug='tank.example'))]


def test_resolve_wrapper_returns_all_rows_and_refused_lock(monkeypatch):
    calls=[];report={'rows':[{'tag':'P','kind':'MISSING','lock_selection':{'status':'refused'}}]}
    def resolve(*args,**kwargs):
        calls.append((args,kwargs));return report
    monkeypatch.setattr(asset_tools.block_library,'resolve',resolve)
    server=Tools();asset_tools.register_asset_tools(server)
    result=server.functions['cad_block_resolve']('pin.json','fp.json','lock.json','library')
    assert result=={'ok':False,'result':report}
    assert calls==[(('library',),dict(pin='pin.json',footprints='fp.json',lock_path='lock.json'))]
