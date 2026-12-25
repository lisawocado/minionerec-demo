#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Run the MiniOneRec demo with live answers on your own NVIDIA GPU:

    python3 run_demo.py

It installs vLLM-GR, downloads the model, starts both and prints the page's address. Everything
goes into one new folder; delete that folder to remove it all. If a step fails, run it again: it
continues where it stopped. The notebook next to this file does the same in Colab or Jupyter.

Not yet run on a GPU: this script was checked only without one. It uses the versions, settings and
server command of the demo's run on an NVIDIA L4.
"""

from __future__ import annotations

import argparse
import getpass
import importlib.util
import json
import os
import platform
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

FOLDER = "minionerec-demo-files"
STORES = {"office": "Office_Products", "industrial": "Industrial_and_Scientific"}

# The versions that ran on a GPU. versions.txt holds all the other packages.
UV = "uv==0.14.0"
PYTHON = "3.12"
VLLM = (
    "vllm @ https://wheels.vllm.ai/86057816a993ee69884bd171e6dc5def9497b5ac/"
    "vllm-0.36.0rc0-cp311-abi3-manylinux_2_28_x86_64.whl"
    "#sha256=743da6043c5500f4833b239bca3b1dbed42ed4617b69c72778b6880d2eabde78"
)
VLLM_GR = ("https://github.com/lisawocado/vllm-gr", "17124307f940e479602f9d3c93bc4df833a961e7")
MINIONEREC = ("https://github.com/AkaliKong/MiniOneRec", "0cbd94de9ea58c59a6b05d4d1dbda7edf8d5b3b1")
DOWNLOAD = """
import sys
from huggingface_hub import snapshot_download
from benchmarks.minionerec import upstream as u
files = u.checkpoint_patterns(sys.argv[1])
snapshot_download(u.HF_REPO, revision=u.HF_REVISION, allow_patterns=files, local_dir=sys.argv[2])
"""

# GPU memory in MiB for one copy of the model: 0.4 of an L4, as in the run on one. It used 7,054.
MODEL_MIB = 9214
SMALLEST_MIB = 7600
SPARE_MIB = 400
DISK_GB = 15


class Problem(Exception):
    """Something to tell the person. A notebook shows the message without a traceback."""

    def _render_traceback_(self) -> list[str]:
        return ["", str(self)]


# ------------------------------------------------------------------------------ The steps


def start(store: str = "office", folder: str | Path = FOLDER, port: int = 8800) -> int:
    """Do every step, and return the port of the page."""
    folder = Path(folder).resolve()
    category = STORES[store.split()[0].lower()]
    state = read_state(folder)
    if state.get("store") == category and is_open(state["port"]):
        print(f"The demo is already running at http://127.0.0.1:{state['port']}")
        return state["port"]
    stop(folder)

    began = time.time()
    gpu = check_computer(folder)
    (folder / "logs").mkdir(parents=True, exist_ok=True)
    install(folder)
    work = get_model(folder, category)
    urls = start_model(folder, work, gpu)
    port = start_page(folder, work, urls, port)
    write_state(folder, store=category, port=port)
    ms = first_answer(port)
    print(f"\nReady in {clock(began)}. The first answer took {ms:.0f} ms.")
    return port


def check_computer(folder: Path) -> dict:
    """Stop early, with advice, if the demo cannot run here. Return the GPU to use."""
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise Problem("The demo needs Linux on an Intel or AMD computer. On Windows, use WSL 2.")
    if not shutil.which("git"):
        raise Problem("The program git is missing. On Ubuntu: sudo apt install git")
    if not importlib.util.find_spec("pip"):
        raise Problem("Python's pip is missing. On Ubuntu: sudo apt install python3-pip")

    colab = "In Colab: Runtime > Change runtime type, pick L4, A100 or better, Save, then Run all."
    if not shutil.which("nvidia-smi"):
        raise Problem(f"There is no NVIDIA GPU here.\n{colab}")
    fields = "index,name,compute_cap,driver_version,memory.total,memory.free"
    chosen = os.environ.get("CUDA_VISIBLE_DEVICES")
    query = subprocess.run(
        ["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits"]
        + (["-i", chosen] if chosen else []),
        capture_output=True,
        text=True,
    )
    rows = [line.split(", ") for line in query.stdout.splitlines() if line.count(",") == 5]
    if query.returncode or not rows:
        raise Problem(f"The GPU does not answer:\n{query.stdout}{query.stderr}\n{colab}")

    # With several GPUs, take the one with the most free memory.
    index, name, compute, driver, total, free = max(rows, key=lambda row: int(row[5]))
    total, free = int(total), int(free)
    if float(compute) < 8:
        raise Problem(
            f"This GPU, {name}, is too old for vLLM-GR. It needs the RTX 30 series or newer, "
            f"or an A10, A100, L4 or H100.\n{colab}"
        )
    if int(driver.split(".")[0]) < 580:
        raise Problem(f"The NVIDIA driver is version {driver}. Please update it to 580 or newer.")
    if free < SMALLEST_MIB + SPARE_MIB:
        raise Problem(
            f"Only {free / 1024:.1f} GB of this GPU's memory is free, and the demo needs 8 GB. "
            "Close other programs that use the GPU."
        )
    parent = next(p for p in (folder, *folder.parents) if p.exists())
    disk = shutil.disk_usage(parent).free / 1e9
    if disk < DISK_GB and not (folder / "installed").exists():
        raise Problem(f"Only {disk:.0f} GB of disk space is free here. The demo needs {DISK_GB} GB.")

    print(f"  GPU: {name}")
    return {"index": chosen or index, "total": total, "free": free}


def install(folder: Path) -> None:
    """vLLM-GR in a Python of its own, so nothing that is already installed changes."""
    done, wanted = folder / "installed", f"{VLLM_GR[1]}\n{VLLM}\n"
    if done.exists() and done.read_text() == wanted:
        print("  Installing vLLM-GR: already done")
        return
    code, python = folder / "vllm-gr", folder / "python"
    uv = folder / "uv/bin/uv"
    versions = Path(__file__).resolve().with_name("versions.txt")
    run(
        folder,
        "Installing vLLM-GR",
        [sys.executable, "-m", "pip", "install", "-q", "--upgrade", "--target", folder / "uv", UV],
        *checkout(VLLM_GR, code),
        [uv, "venv", "-q", "--clear", "--python", PYTHON, python],
        [uv, "pip", "install", "--python", python / "bin/python", "-c", versions, VLLM]
        + ["-e", f"{code}[grpc]"],
        [python / "bin/python", code / "tools/packaging/apply_gr_cli_patch.py"],
    )
    done.write_text(wanted)


def get_model(folder: Path, category: str) -> Path:
    """The public MiniOneRec weights and store, made ready by the vLLM-GR recipe."""
    work = folder / "work" / category
    if (work / "prepare.json").exists():
        print("  Downloading the model (4 GB): already done")
        return work
    prepare = ["--minionerec-dir", folder / "MiniOneRec", "--hf-dir", folder / "hf"]
    run(
        folder,
        "Downloading the model (4 GB)",
        *checkout(MINIONEREC, folder / "MiniOneRec"),
        ["python", "-c", DOWNLOAD, category, folder / "hf"],
        ["python", "-m", "benchmarks.minionerec.prepare", "--category", category, "--work", work]
        + prepare,
    )
    return work


def start_model(folder: Path, work: Path, gpu: dict) -> dict[str, str]:
    """One vLLM-GR server that writes only products in the store. If the GPU has room, a second
    one without that rule, for the switch on the page: the rule is fixed when a server starts.
    """
    modes = {"table": "Starting the model"}
    if gpu["free"] >= 2 * (MODEL_MIB + SPARE_MIB):
        modes["none"] = "Starting it again, without the store's rule"
    share = round(min(gpu["free"] - SPARE_MIB, MODEL_MIB) / gpu["total"], 3)
    env = {"CUDA_VISIBLE_DEVICES": gpu["index"], "CUDA_DEVICE_ORDER": "PCI_BUS_ID"}
    urls = {}
    for mode, what in modes.items():
        settings = folder / "settings" / mode
        port = free_port(50051 + len(urls))
        run(
            folder,
            "Writing the settings",
            ["python", "-m", "benchmarks.minionerec.run", "--work", work, "--out-dir", settings]
            + ["--batch-size", "1", "--constraint-mode", mode]
            + ["--gpu-memory-utilization", share, "--write-server-config"],
            quiet=True,
        )
        serve = ["vllm", "serve", "--gr", "--grpc", "--host", "127.0.0.1", "--port", port]
        serve += ["--config", settings / "server.yaml", "--no-enable-prefix-caching"]
        keep_running(folder, what, serve, port, env)
        urls[mode] = f"grpc://127.0.0.1:{port}"
    return urls


def start_page(folder: Path, work: Path, urls: dict[str, str], port: int) -> int:
    port = free_port(port)
    page = ["python", "-m", "examples.online_serving.demo.server", "--port", port, "--work", work]
    page += ["--minionerec-dir", folder / "MiniOneRec", "--url", urls["table"]]
    if "none" in urls:
        page += ["--unconstrained-url", urls["none"]]
    keep_running(folder, "Starting the page", page, port)
    return port


def first_answer(port: int) -> float:
    """Ask what the page asks when it opens, and check that every answer is a product."""
    store = ask(port, "api/store")
    question = {"history": store["examples"][0]["history"], "mode": "table"}
    answer = ask(port, "api/recommend", question)
    if not answer["candidates"] or not all(isinstance(c, int) for c in answer["candidates"]):
        raise Problem("The model answered, but not with products of the store.")
    return answer["ms"]


def stop(folder: str | Path = FOLDER) -> None:
    """Stop the page and the model, and free the GPU. The files stay."""
    folder = Path(folder).resolve()
    ours = [pid for pid in read_state(folder).get("pids", []) if belongs_to(pid, folder)]
    for pid in reversed(ours):
        end(pid)
    if ours:
        print("Stopped the demo.")
    (folder / "state.json").unlink(missing_ok=True)


# ------------------------------------------------------------------------- Show the page

# Jupyter may run on another computer than the browser. Then the page is reachable only through
# Jupyter (if it has jupyter-server-proxy) or an SSH tunnel, so try the addresses and explain.
FRAME = """
<div id="demo-PORT">Looking for the page ...</div>
<script type="module">
const settings = document.getElementById("jupyter-config-data");
const jupyter = settings ? JSON.parse(settings.textContent).baseUrl : "/";
const box = document.getElementById("demo-PORT");
const works = (url) =>
  fetch(url + "api/store", { mode: "no-cors" }).then((r) => r.ok || r.type === "opaque", () => false);
let found;
for (const url of [new URL(jupyter + "proxy/PORT/", location.origin).href, "http://127.0.0.1:PORT/"]) {
  if (!found && (await works(url))) found = url;
}
if (found) {
  box.innerHTML = `<a href="${found}" target="_blank">Open the page in its own tab</a>
    <iframe src="${found}" style="width: 100%; height: HEIGHTpx; border: 0"></iframe>`;
} else {
  box.innerHTML = `The demo runs on another computer. On your own computer, open a terminal and run
    <pre>ssh -N -L PORT:127.0.0.1:PORT USER@HOST</pre>
    Leave it open, and go to <a href="http://127.0.0.1:PORT" target="_blank">http://127.0.0.1:PORT</a>.`;
}
</script>
"""


def show(folder: str | Path = FOLDER, height: int = 900) -> None:
    """Show the page below the cell of a Colab or Jupyter notebook."""
    port = read_state(Path(folder).resolve()).get("port")
    if not port or not is_open(port):
        raise Problem("The demo is not running. Run the cell above first.")
    try:
        from google.colab import output
    except ImportError:
        from IPython.display import HTML, display

        frame = FRAME.replace("PORT", str(port)).replace("HEIGHT", str(height))
        frame = frame.replace("USER@HOST", f"{getpass.getuser()}@{socket.gethostname()}")
        display(HTML(frame))
    else:
        output.serve_kernel_port_as_iframe(port, height=str(height))


# ---------------------------------------------------------------------- Running programs


def environment(folder: Path) -> dict[str, str]:
    """For every command: the demo's own Python first, and no settings meant for another one."""
    drop = ("PYTHONPATH", "PYTHONHOME", "MPLBACKEND", "HF_", "HUGGING_FACE_", "UV_", "VLLM_")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    local = "127.0.0.1,localhost," + env.get("no_proxy", env.get("NO_PROXY", ""))
    return {
        **env,
        "PATH": f"{folder}/python/bin:{env['PATH']}",
        "UV_CACHE_DIR": f"{folder}/cache",
        "VLLM_GR_TARGET_DEVICE": "cuda",
        # Without a CUDA toolkit, vLLM does not compile its FlashInfer kernels at the first start.
        # The demo does not use them, and the toolkit found on a computer may not fit.
        "CUDA_HOME": f"{folder}/no-cuda-toolkit",
        "VLLM_NO_USAGE_STATS": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "TOKENIZERS_PARALLELISM": "false",
        "PYTHONUNBUFFERED": "1",
        "no_proxy": local,
        "NO_PROXY": local,
    }


def launch(folder: Path, log: Path, command: list, env: dict[str, str]) -> subprocess.Popen:
    code = folder / "vllm-gr"
    with log.open("a") as out:
        print("$", *command, file=out, flush=True)
        return subprocess.Popen(
            [str(part) for part in command],
            cwd=code if code.exists() else folder,
            env=environment(folder) | env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,  # so that stopping it also stops what it started
        )


def run(folder: Path, what: str, *commands: list, quiet: bool = False) -> None:
    """Run the commands one after the other, as one step."""
    log = new_log(folder, what)
    began = time.time()
    for command in commands:
        process = launch(folder, log, command, {})
        try:
            while process.poll() is None:
                progress(what, began, quiet)
        except BaseException:  # the person pressed stop
            end(process.pid)
            raise
        if process.returncode:
            raise failure(what, log)
    if not quiet:
        print(f"\r  {what}: done in {clock(began)}")


def keep_running(folder: Path, what: str, command: list, port: int, env: dict | None = None) -> None:
    """Start a program that stays on, and wait until it answers on its port."""
    log = new_log(folder, what)
    began = time.time()
    process = launch(folder, log, command, env or {})
    write_state(folder, pids=[*read_state(folder).get("pids", []), process.pid])
    while not is_open(port):
        if process.poll() is not None:
            stop(folder)
            raise failure(what, log)
        progress(what, began)
    print(f"\r  {what}: done in {clock(began)}")


def progress(what: str, began: float, quiet: bool = False) -> None:
    if not quiet and (sys.stdout.isatty() or "ipykernel" in sys.modules):
        print(f"\r  {what}: {clock(began)}", end="", flush=True)
    time.sleep(1)


def clock(began: float) -> str:
    minutes, seconds = divmod(int(time.time() - began), 60)
    return f"{minutes}:{seconds:02d}"


def new_log(folder: Path, what: str) -> Path:
    name = what.split(" (")[0].replace(",", "").replace("'", "").replace(" ", "-").lower()
    log = folder / "logs" / f"{name}.txt"
    log.write_text("")
    return log


def failure(what: str, log: Path) -> Problem:
    last = "\n".join(log.read_text(errors="replace").splitlines()[-15:])
    return Problem(
        f"This step did not work: {what}.\nRun it again to continue from here. If it fails again, "
        f"the reason is in {log}, which ends with:\n\n{last}"
    )


def checkout(repo: tuple[str, str], folder: Path) -> list[list]:
    """The commands that get one exact version of a repository."""
    url, commit = repo
    git = ["git", "-C", folder]
    return [
        ["git", "init", "-q", folder],
        [*git, "fetch", "-q", "--depth", "1", url, commit],
        [*git, "checkout", "-q", "--detach", commit],
    ]


def ask(port: int, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/{path}",
        data=json.dumps(body).encode() if body else None,
        headers={"Content-Type": "application/json"},
    )
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with direct.open(request, timeout=300) as reply:
        return json.load(reply)


def is_open(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def free_port(wanted: int) -> int:
    for port in (wanted, 0):
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
            except OSError:
                continue
            return s.getsockname()[1]
    raise Problem("No free network port found.")


def read_state(folder: Path) -> dict:
    """What runs at the moment: the store, the page's port and the process numbers."""
    file = folder / "state.json"
    return json.loads(file.read_text()) if file.exists() else {}


def write_state(folder: Path, **changes) -> None:
    (folder / "state.json").write_text(json.dumps({**read_state(folder), **changes}))


def belongs_to(pid: int, folder: Path) -> bool:
    """Whether a process is still ours: after a restart, its number can belong to another one."""
    try:
        return str(folder) in Path(f"/proc/{pid}/cmdline").read_text()
    except OSError:
        return False


def end(pid: int) -> None:
    """Ask a program and all that it started to stop, and force them after a minute."""
    for number, patience in ((signal.SIGTERM, 60), (signal.SIGKILL, 10)):
        try:
            os.killpg(pid, number)
            for _ in range(patience * 5):
                try:
                    os.waitpid(pid, os.WNOHANG)
                except ChildProcessError:  # started before this notebook was restarted
                    pass
                os.killpg(pid, 0)
                time.sleep(0.2)
        except ProcessLookupError:
            return


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--store", choices=STORES, default="office")
    parser.add_argument("--folder", default=FOLDER, help="where to put everything (about 13 GB)")
    parser.add_argument("--port", type=int, default=8800)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    try:
        port = start(args.store, args.folder, args.port)
        print(f"Open http://127.0.0.1:{port} in your browser. Press Ctrl+C here to stop the demo.")
        if "SSH_CONNECTION" in os.environ:
            me = f"{getpass.getuser()}@{socket.gethostname()}"
            print(f"First run this on your own computer: ssh -N -L {port}:127.0.0.1:{port} {me}")
        while is_open(port):
            time.sleep(5)
        raise Problem("The page has stopped.")
    except Problem as problem:
        print(f"\n{problem}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 0
    finally:
        stop(args.folder)


if __name__ == "__main__":
    raise SystemExit(main())
