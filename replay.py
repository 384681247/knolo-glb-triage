"""Generate real Knolo query receipts; no network/model calls after installation."""
import json, pathlib, subprocess, tempfile, sys
from preflight import examples,check
ROOT=pathlib.Path(__file__).resolve().parent
BIN=ROOT/"node_modules/.bin"
EVIDENCE=ROOT/"evidence"
PIN=json.loads((EVIDENCE/"export-report.json").read_text())["images"][0]
RULES={"GLB-C01":"container integrity decision","GLB-T02":"texture dependency decision","GLB-U03":"UV binding decision"}

def command(*parts):
    return subprocess.run([str(BIN/"knolo"),*map(str,parts)],check=True,capture_output=True,text=True,timeout=30).stdout

def main():
    target=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/"new-receipts"
    target.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as directory:
        temp=pathlib.Path(directory)
        config=temp/"mcp.json"
        config.write_text(json.dumps({"agentId":"reader","auditDir":str(temp/"audit"),"mounts":[{"id":"skills","path":str(EVIDENCE/"skills.v5"),"sha256":PIN["sha256"],"stateRoot":PIN["stateRoot"],"policyPath":str(EVIDENCE/"policy.json"),"agents":["reader"],"principal":"box:reader"}]}))
        proc=subprocess.Popen([str(BIN/"knolo-mcp"),"--config",str(config)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        counter=0
        def request(method,params):
            nonlocal counter
            counter+=1
            proc.stdin.write(json.dumps({"jsonrpc":"2.0","id":counter,"method":method,"params":params})+"\n")
            proc.stdin.flush()
            response=json.loads(proc.stdout.readline())
            if "error" in response:raise RuntimeError(response["error"])
            return response["result"]
        try:
            request("initialize",{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"glb-triage","version":"1"}})
            proc.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');proc.stdin.flush()
            for number,data in examples().items():
                findings=check(data)
                for finding in findings:
                    rule=finding["rule"];query=RULES[rule]
                    out=request("tools/call",{"name":"knolo_search","arguments":{"query":f'"{query}"',"limit":5}})
                    result=out["structuredContent"]
                    assert len(result["hits"])==1 and rule in result["hits"][0]["excerpt"]
                    receipt=result["receipts"][0]["receiptId"]
                    bundle=target/f"{number}.receipt.json"
                    command("receipt","export",receipt,"--config",config,"--out",bundle,"--redact")
                    verify=json.loads(command("receipt","verify",bundle,"--pack",EVIDENCE/"skills.v5"))
                    assert verify["ok"] is True
                    cite=json.loads(command("receipt","cite",bundle,"--pack",EVIDENCE/"skills.v5"))
                    (target/f"{number}.verify.json").write_text(json.dumps(verify,indent=2)+"\n")
                    (target/f"{number}.cite.json").write_text(json.dumps(cite,indent=2)+"\n")
                    print(f"{number}: {rule}, verified receipt {receipt}")
            # Negative integrity check: clone, mutate safely in temp, then verify against existing receipt
            altered=temp/"altered.v5";content=bytearray((EVIDENCE/"skills.v5").read_bytes());content[-1]^=1;altered.write_bytes(content)
            bad=subprocess.run([str(BIN/"knolo"),"receipt","verify",str(target/"short-transfer.receipt.json"),"--pack",str(altered)],capture_output=True,text=True,timeout=30)
            assert bad.returncode!=0
            print("tampered image rejected")
        finally:
            proc.terminate();proc.wait(timeout=5)
if __name__=="__main__":main()
