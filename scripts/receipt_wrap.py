"""Run one command under prt.integrity.run_with_receipt: receipt path, timeout in seconds, then the command."""
import json
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

receipt_path, timeout, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
rec = integrity.run_with_receipt(cmd, receipt_path, timeout=timeout)
print(json.dumps({k: rec[k] for k in ("returncode", "timed_out", "seconds")}))
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"][-5000:])
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
