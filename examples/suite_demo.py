"""Exercise all five tools over real local stdio using only synthetic inputs."""
from __future__ import annotations
import asyncio,json,os,sysconfig
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[1]/"packages"
def read(pkg,name):return (ROOT/pkg/"examples"/name).read_text(encoding="utf-8")
async def check(name,expected,calls):
 command=Path(sysconfig.get_path("scripts"))/(name+(".exe" if os.name=="nt" else ""))
 async with stdio_client(StdioServerParameters(command=str(command))) as (r,w):
  async with ClientSession(r,w) as s:
   await s.initialize()
   tools=(await s.list_tools()).tools
   assert {t.name for t in tools}==expected
   assert all(t.annotations.readOnlyHint and t.annotations.openWorldHint is False for t in tools)
   print(name, "tools:", ", ".join(sorted(expected)))
   output=[]
   for tool,args in calls:
    result=await s.call_tool(tool,args)
    assert not result.isError, result
    data=result.structuredContent
    if data is None: data=json.loads(result.content[0].text)
    assert 'error' not in data, data
    if tool!="change_request_schema":print(tool,json.dumps(data,sort_keys=True,ensure_ascii=True))
    output.append(data)
   return output
async def main():
 change=await check("changebrief-mcp",{"change_request_schema","assess_change"},[("change_request_schema",{}),("assess_change",{"request_json":read("changebrief","reviewable.json")})])
 assert change[1]["approval_granted"] is False and change[1]["required_gap_count"]==0
 records=await check("contractdesk-mcp",{"validate_records","diff_contracts"},[("validate_records",{"contract_json":read("contractdesk","contract.json"),"records_json":read("contractdesk","records.json")}),("diff_contracts",{"before_json":read("contractdesk","contract.json"),"after_json":read("contractdesk","contract-next.json")})])
 assert records[0]["invalid_records"]==1 and records[0]["violations"]==2 and records[1]["changes"]==1
 sbom=await check("sbom-rule-ledger-mcp",{"summarize_licenses"},[("summarize_licenses",{"sbom_json":read("sbom-rule-ledger","cyclonedx.json"),"policy_json":read("sbom-rule-ledger","policy.json")})])
 assert sbom[0]["counts"]=={"allow":1,"deny":1,"unknown":1}
 print("PASS: three installed servers, five tools, expected decisions; no production actions.")
if __name__=="__main__":asyncio.run(main())
