import asyncio, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from contractdesk import ContractError, parse_contract, validate, diff

SCHEMA='{"type":"object","properties":{"id":{"type":"integer"},"nested":{"type":"array","items":{"type":"boolean"}}},"required":["id"]}'

class CoreTests(unittest.TestCase):
    def test_aggregate(self):
        r=validate(SCHEMA,'[{"id":1,"nested":[true]},{"id":true,"nested":[false,1],"sensitive-name":"never-echo"},{"nested":[]}]')
        self.assertEqual((r['records'],r['invalid_records'],r['violations']),(3,2,4))
        self.assertNotIn('sensitive-name',json.dumps(r))
        self.assertNotIn('never-echo',json.dumps(r))
        self.assertTrue(any(e['path']==['nested',None] for e in r['errors']))

    def test_types(self):
        self.assertEqual(validate('{"type":"number"}','[1,2.5,true]')['invalid_records'],1)
        self.assertEqual(validate('{"type":"integer"}','[1,2.0,true]')['invalid_records'],2)
        self.assertEqual(validate(SCHEMA,'[]')['invalid_records'],0)
        self.assertEqual(validate('{"type":"object","additionalProperties":true}','[{"unknown":42}]')['violations'],0)

    def test_bad_contracts(self):
        for x in ['{"type":"number","minimum":3}','{"type":"object","required":["missing"]}','{"type":"array"}','{"type":"string","type":"number"}','{"type":"unknown"}']:
            with self.subTest(x=x),self.assertRaises(ContractError):
                parse_contract(x)

    def test_bad_records(self):
        for x in ['[NaN]','[1e999]','[{"a":1,"a":2}]','null','['*100+'0'+']'*100,'[0,'*1000+'0'+']'*1000]:
            with self.assertRaises(ContractError):
                validate('{"type":"number"}',x)

    def test_bounds(self):
        for x in ['['+','.join('0' for _ in range(1001))+']','["'+'x'*524288+'"]']:
            with self.assertRaises(ContractError):
                validate('{"type":"number"}',x)
        c={'type':'object','properties':{str(i):{'type':'integer'} for i in range(40)}}
        r=validate(json.dumps(c),json.dumps([{str(i):'redact' for i in range(40)}]))
        self.assertEqual(r['omitted_buckets'],8)
        self.assertEqual(r['violations'],40)

    def test_diff(self):
        after='{"type":"object","properties":{"id":{"type":"number"},"new":{"type":"string"}},"required":["new"],"additionalProperties":true}'
        self.assertEqual(diff(SCHEMA,after)['changes'],5)
        self.assertEqual(diff(SCHEMA,SCHEMA)['changes'],0)

    def test_deterministic(self):
        self.assertEqual(validate(SCHEMA,'[{"b":1,"a":2}]'),validate(SCHEMA,'[{"a":2,"b":1}]'))

    def test_cli_rejects_nonregular(self):
        from contractdesk import _read
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ContractError):
                _read(tmp, 128)
            if hasattr(os, "mkfifo"):
                fifo=Path(tmp, "fifo")
                os.mkfifo(fifo)
                with self.assertRaises(ContractError):
                    _read(fifo, 128)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            contract=Path(tmp,'contract.json')
            records=Path(tmp,'records.json')
            contract.write_text(SCHEMA,encoding='utf-8')
            records.write_text('[{"id":true}]',encoding='utf-8')
            cmd=[sys.executable,'-m','contractdesk','validate','--contract',str(contract),'--records',str(records)]
            proc=subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=10)
            self.assertEqual(proc.returncode,1,proc.stderr)
            self.assertEqual(json.loads(proc.stdout)['invalid_records'],1)
            records.write_text('[{"id":1}]',encoding='utf-8')
            proc=subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=10)
            self.assertEqual(proc.returncode,0,proc.stderr)
            records.write_text('INVALID',encoding='utf-8')
            proc=subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=10)
            self.assertEqual(proc.returncode,2)
            self.assertNotIn('INVALID',proc.stderr)

class MCPTests(unittest.TestCase):
    def test_stdio(self):
        try:
            from mcp import ClientSession,StdioServerParameters
            from mcp.client.stdio import stdio_client
        except ImportError:
            self.skipTest('MCP extra not installed')
        async def run():
            p=StdioServerParameters(command=sys.executable,args=['-c','from contractdesk import mcp_main; mcp_main()'])
            async with stdio_client(p) as (r,w):
                async with ClientSession(r,w) as s:
                    await s.initialize()
                    tools=(await s.list_tools()).tools
                    self.assertEqual({x.name for x in tools},{'validate_records','diff_contracts'})
                    self.assertTrue(all(x.annotations.readOnlyHint and x.annotations.openWorldHint is False for x in tools))
                    a=await s.call_tool('validate_records',{'contract_json':'{"type":"integer"}','records_json':'[1,true]'})
                    self.assertFalse(a.isError)
                    self.assertEqual(json.loads(a.content[0].text)['invalid_records'],1)
                    b=await s.call_tool('diff_contracts',{'before_json':'{"type":"string"}','after_json':'{"type":"integer"}'})
                    self.assertFalse(b.isError)
                    self.assertEqual(json.loads(b.content[0].text)['changes'],1)
        asyncio.run(run())

if __name__=='__main__':
    unittest.main()
