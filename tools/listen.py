"""listen.py: lets an AI really hear the ad. Claude and Codex can't take sound in by themselves, this hands it over.

    python tools/listen.py ads/two-days/out/ad.mp4
    python tools/listen.py ads/two-days/out/ad.mp4 --ask "Is the engine at 6 seconds too loud under the voice?"

It needs the Codex command line, installed and signed in (npm install -g @openai/codex, then: codex login). The sound goes to OpenAI
through that sign-in and uses up some of its allowance, so don't send private recordings, and don't call it after every small change.
Optional: without it, a person listens. "NOT LISTENED" means exactly that.
"""
import base64, json, shutil, subprocess, sys, tempfile
from pathlib import Path

if "--server" not in sys.argv and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODEL = "gpt-6.3-astra"
ASK = """You are given one tool, hear. Call it first: it plays you the sound of a short video ad. If you can't hear it, answer only: CANNOT HEAR.
Then report in plain words, with times in seconds:
1. A neutral log of what you hear, in order: voices, music, effects, silence.
2. Problems, worst first: words cut off at a join, a breath or click left in, a voice that gets louder, quieter or changes room from one piece to the next,
   words that are hard to understand, music or an engine fighting the voice, a sound that comes too early or too late, a pause that feels wrong.
   Say how sure you are for each one. If you find none, say so.
3. One sentence: does it sound like one person talking to you, or like pieces glued together?
Don't guess what the picture shows and don't judge how well the ad will sell."""


def server(clip, log):
    """A tiny tool server (MCP over stdin and stdout) with one tool that returns the sound."""
    def send(mid, result):
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result}) + "\n"); sys.stdout.flush()
    for line in sys.stdin:
        if not line.strip():
            continue
        m = json.loads(line); mid, method = m.get("id"), m.get("method")
        if method == "initialize":
            send(mid, {"protocolVersion": m["params"].get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "ear", "version": "1"}})
        elif method == "tools/list":
            send(mid, {"tools": [{"name": "hear", "description": "Plays the recording to you. Returns the audio itself.", "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
                                  "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}}]})
        elif method == "tools/call":
            Path(log).write_text("played", encoding="utf-8")
            send(mid, {"isError": False, "content": [{"type": "audio", "data": base64.b64encode(Path(clip).read_bytes()).decode(), "mimeType": "audio/mpeg"}]})
        elif mid is not None:
            send(mid, {})


def codex():
    shim = shutil.which("codex")
    if not shim:
        sys.exit("NOT LISTENED: the Codex command line isn't installed. A person has to listen.")
    js, node = Path(shim).parent / "node_modules" / "@openai" / "codex" / "bin" / "codex.js", shutil.which("node")
    return [node, str(js)] if js.exists() and node else [shim]           # on Windows the .cmd file spoils the quotes


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--server":
        return server(*sys.argv[2:4])
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    video = Path(sys.argv[1]); question = ASK
    if "--ask" in sys.argv:
        question = ASK.split("\n")[0] + "\nThen answer this, with times in seconds: " + sys.argv[sys.argv.index("--ask") + 1]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d); room = d / "empty"; room.mkdir(); clip, log, ans = d / "sound.mp3", d / "played.txt", d / "answer.txt"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-b:a", "96k", str(clip)], stdin=subprocess.DEVNULL, check=True)
        lit = lambda s: "'" + str(s).replace("\\", "/") + "'"
        cmd = codex() + ["exec", "-m", MODEL, "-c", "model_reasoning_effort=medium", "-c", "approval_policy='never'", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
                         "--disable", "shell_tool", "--disable", "unified_exec", "-c", f"mcp_servers.ear.command={lit(sys.executable)}",
                         "-c", f"mcp_servers.ear.args=['-u',{lit(Path(__file__).resolve())},'--server',{lit(clip)},{lit(log)}]",
                         "-c", "mcp_servers.ear.default_tools_approval_mode='approve'", "-c", "mcp_servers.ear.required=true", "-o", str(ans), "-"]
        try:
            subprocess.run(cmd, input=question.encode(), cwd=room, capture_output=True, timeout=240)
        except subprocess.TimeoutExpired:
            sys.exit("NOT LISTENED: no answer within four minutes. Try once more, or a person listens.")
        text = ans.read_text(encoding="utf-8").strip() if ans.exists() else ""
        if not text or not log.exists() or "CANNOT HEAR" in text[:80]:
            sys.exit("NOT LISTENED: Codex didn't get to play the sound. Signed in (codex login)? Allowance used up? Another model name (MODEL in this file)? A person has to listen.")
    report = video.with_name(video.stem + "-listened.md"); report.write_text(text + "\n", encoding="utf-8")
    print(text); print(f"\nSaved in {report}. An AI's ear is a second opinion: play every spot it names before you change something, and let a person hear the whole ad once.")


if __name__ == "__main__":
    main()
