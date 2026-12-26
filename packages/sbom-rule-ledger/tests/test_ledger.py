import asyncio
import json
import sys
import unittest
from pathlib import Path
from sbom_rule_ledger import analyze, InputError

ROOT=Path(__file__).resolve().parents[1]
P=(ROOT/"examples/policy.json").read_text()
def spdx(*rows):
    return json.dumps({"spdxVersion":"SPDX-2.3","packages":list(rows)})
def row(license="MIT", **kwargs):
    return dict(name="demo",versionInfo="1",licenseDeclared=license,**kwargs)

class Core(unittest.TestCase):
    def test_both_examples(self):
        for name in ("spdx","cyclonedx"):
            r=analyze((ROOT/f"examples/{name}.json").read_text(),P)
            self.assertEqual(r["counts"],{"allow":1,"deny":1,"unknown":1})
            self.assertEqual(r["decision"],"deny")
    def test_allow(self):
        self.assertEqual(analyze(spdx(row()),P)["decision"],"allow")
    def test_unknown(self):
        for v in ["MIT OR Apache-2.0","MIT AND MIT","MIT WITH Exception","NOASSERTION","NONE","LicenseRef-Foo","MIT+","mit","NotInPolicy",None,{}]:
            with self.subTest(v=v):
                self.assertEqual(analyze(spdx(row(v)),P)["decision"],"unknown")
    def test_denied_evidence(self):
        self.assertEqual(analyze(spdx(row("GPL-3.0-only",licenseConcluded="NOASSERTION")),P)["decision"],"deny")
    def test_bad_identity(self):
        r=row();del r["name"]
        self.assertEqual(analyze(spdx(r),P)["decision"],"unknown")
    def test_summary_not_identifying(self):
        self.assertNotIn("rows",analyze(spdx(row()),P,include_rows=False))
    def test_cdx_nested(self):
        d={"bomFormat":"CycloneDX","specVersion":"1.6","components":[{"name":"parent","version":"1","licenses":[{"license":{"id":"MIT"}}],"components":[{"name":"child","version":"1","licenses":[{"license":{"name":"MIT"}}]}]}]}
        report=analyze(json.dumps(d),P)
        self.assertEqual(report["counts"],{"allow":1,"deny":0,"unknown":1})
    def test_bad_policy(self):
        for p in ['{"allow":["MIT"],"deny":["MIT"]}','{"allow":["MIT OR MIT"],"deny":[]}','{"allow":[],"deny":[],"extra":true}','{"allow":[],"allow":[],"deny":[]}']:
            with self.assertRaises(InputError):analyze(spdx(row()),p)
    def test_bad_doc(self):
        for d in ('{"spdxVersion":"SPDX-3.0"}','{"spdxVersion":[]}','{"bomFormat":"CycloneDX","specVersion":[]}','{"spdxVersion":"SPDX-2.3","packages":[]}','{"spdxVersion":"SPDX-2.3","packages":[1]}','{"spdxVersion":"SPDX-2.3","packages":[],"packages":[]}','x','['*2000+'0'+']'*2000):
            with self.assertRaises(InputError):analyze(d,P)
    def test_bounds(self):
        with self.assertRaises(InputError):analyze(" "*1048577,P)
        with self.assertRaises(InputError):analyze(spdx(*[row()]*1001),P)
    def test_deterministic(self):
        self.assertEqual(analyze(spdx(row()),P),analyze(spdx(row()),P))

class MCP(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        params=StdioServerParameters(command=sys.executable,args=["-c","from sbom_rule_ledger.server import main;main()"])
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=await session.list_tools()
                self.assertEqual([x.name for x in tools.tools],["summarize_licenses"])
                result=await session.call_tool("summarize_licenses",{"sbom_json":spdx(row()),"policy_json":P})
                self.assertFalse(result.isError)
                payload=result.structuredContent or json.loads(result.content[0].text)
                self.assertEqual(payload["decision"],"allow")
                self.assertNotIn("rows",payload)
                bad=await session.call_tool("summarize_licenses",{"sbom_json":"/etc/passwd","policy_json":P})
                self.assertIn("error",bad.structuredContent or json.loads(bad.content[0].text))
