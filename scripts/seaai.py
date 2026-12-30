"""SeaAI application client. Python 3.9+, standard library only."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
import uuid


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


http = build_opener(NoRedirect)
LIMIT = 12 * 1024 * 1024


def emit(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


def check_url(url):
    u = urlsplit(url)
    if u.scheme != "https" or u.netloc.lower() != "theminitech.net" or u.fragment:
        raise ValueError("Expected HTTPS on theminitech.net")
    return u


def key_help():
    if language == "en":
        return ("Register or sign in at https://theminitech.net/ then open "
                "https://theminitech.net/profile/ and select Create Key at the bottom. "
                "Set SEAAI_API_KEY locally. For existing tasks use the original key. Never share it in chat.")
    return ("请在 https://theminitech.net/ 注册或登录，打开个人中心 https://theminitech.net/profile/ "
            "并在页面底部点击「创建 Key」。请在本地配置环境变量 SEAAI_API_KEY。"
            "查询已有任务请使用原 Key，不要将 Key 发到聊天中。")


def api(route, data=None, mime="application/json", token=None):
    headers = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    if data is None and (route == "apps" or route.startswith("apps/")):
        route += "?lang=" + language
    if isinstance(data, dict):
        data = json.dumps(data, ensure_ascii=False).encode()
    if data is not None:
        headers["Content-Type"] = mime
    if token:
        headers["Idempotency-Key"] = token
    try:
        with http.open(Request(base + "/" + route, data, headers), timeout=60) as response:
            return json.loads(response.read(4194304))
    except HTTPError as exc:
        if exc.code == 401:
            raise ValueError("HTTP 401: " + key_help()) from None
        try:
            code = json.loads(exc.read(8192)).get("code", "")
        except (ValueError, AttributeError):
            code = ""
        raise ValueError(f"HTTP {exc.code} {route}: {code}") from None


def image_type(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "webp"
    raise ValueError("Expected JPEG, PNG or WebP")


def upload(path):
    if not path.is_file():
        raise ValueError(f"Not a file: {path}")
    with path.open("rb") as f:
        raw = f.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Image exceeds 12 MiB")
    ext = image_type(raw)
    boundary = uuid.uuid4().hex
    header = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
              f'filename="input.{ext}"\r\nContent-Type: image/{ext}\r\n\r\n')
    body = header.encode() + raw + f"\r\n--{boundary}--\r\n".encode()
    return api("apps/upload", body, "multipart/form-data; boundary=" + boundary)


def pairs(items):
    result = {}
    for item in items:
        name, sep, value = item.partition("=")
        if not sep or not name or not value or name in result:
            raise ValueError("Use unique name=value pairs")
        result[name] = value
    return result


def task_id(value):
    if not re.fullmatch("app_[a-f0-9]{32}", value):
        raise ValueError("Invalid task ID")
    return value


def download(job, folder):
    tid = task_id(job["task_id"])
    if not job["images"]:
        raise ValueError("No images returned")
    folder.mkdir(parents=True, exist_ok=True)
    for i, url in enumerate(job["images"], 1):
        if check_url(url).netloc.lower() != urlsplit(base).netloc.lower():
            raise ValueError("Unexpected download host; check WordPress media domain")
        with http.open(url, timeout=60) as response:  # Never send the API key here.
            data = response.read(2 * LIMIT + 1)
        if len(data) > 2 * LIMIT:
            raise ValueError("Result exceeds 24 MiB")
        ext = image_type(data)
        target = folder / f"{tid}-{i}.{ext}"
        with target.open("xb") as f:
            try:
                f.write(data)
                f.flush()
            except OSError:
                f.close()
                target.unlink()
                raise
        emit(saved=str(target.resolve()))


def wait(tid, args):
    deadline = time.monotonic() + args.timeout
    previous = None
    while True:
        job = api("app-tasks/" + task_id(tid))
        status = job["status"]
        if job["task_id"] != tid:
            raise ValueError("Unexpected task ID")
        if status != previous:
            emit(task_id=tid, status=status, points=job.get("points"))
            previous = status
        if status == "success":
            return download(job, args.out)
        if status not in ("queued", "running", "refunding"):
            emit(error=job.get("error_code", status), refunded=job.get("refunded"))
            raise SystemExit(1)
        if time.monotonic() + 10 > deadline:
            raise ValueError("Polling paused. Resume with wait " + tid)
        time.sleep(10)


def main():
    global base, key, language
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("apps")
    sub.add_parser("balance")
    sub.add_parser("upload").add_argument("file", type=Path)
    for action in ("app", "quote", "run", "status", "wait"):
        p = sub.add_parser(action)
        if action in ("status", "wait"):
            p.add_argument("task")
        else:
            p.add_argument("app", type=int)
        if action in ("quote", "run"):
            p.add_argument("--image", action="append", required=True, metavar="SLOT=PATH_OR_IMAGE_ID")
            p.add_argument("--option", action="append", default=[], metavar="NAME=VALUE")
            p.add_argument("--prompt")
        if action == "run":
            p.add_argument("--submit-only", action="store_true")
            p.add_argument("--max-quote", type=int)
            p.add_argument("--request-id", help="Reuse only with identical image IDs and parameters")
        if action in ("run", "wait"):
            p.add_argument("--out", type=Path, default=Path("seaai-results"))
            p.add_argument("--timeout", type=int, default=1500)
    args = parser.parse_args()
    language = args.lang
    base = "https://theminitech.net/wp-json/seaai/v1"
    key = os.getenv("SEAAI_API_KEY", "").strip()
    if not key:
        emit(error="missing_api_key", message=key_help())
        raise SystemExit(2)
    action = args.action
    if action in ("apps", "balance"):
        return emit(**api("apps" if action == "apps" else "account/balance"))
    if action == "upload":
        return emit(**upload(args.file))
    if action == "status":
        return emit(**api("app-tasks/" + task_id(args.task)))
    if action == "wait":
        return wait(args.task, args)
    route = f"apps/{args.app}"
    app = api(route)
    if action == "app":
        return emit(**app)
    images = pairs(args.image)
    options = pairs(args.option)
    required = {k for k, v in app["inputs"].items() if v["required"]}
    if not required <= images.keys() <= app["inputs"].keys():
        raise ValueError("Check image slots; required: " + ", ".join(sorted(required)))
    for k, v in options.items():
        rule = (app.get("options") or {}).get(k)
        if not rule or ("choices" in rule and v not in rule["choices"]):
            raise ValueError("Invalid option: " + k)
    body = {"images": images, "options": options}
    if args.prompt:
        if not app.get("accepts_prompt"):
            raise ValueError("App does not accept a prompt")
        body["prompt"] = args.prompt
    elif app.get("requires_prompt"):
        raise ValueError("App requires --prompt")
    for slot, value in images.items():
        if not re.fullmatch("[a-f0-9]{32}", value):
            images[slot] = upload(Path(value))["image_id"]
    emit(images=images)
    price = api(route + "/quote", body)
    emit(**price)
    if action == "quote":
        return
    if args.max_quote is not None and price["points"] > args.max_quote:
        raise ValueError("Quote exceeds limit; not submitted")
    token = args.request_id or uuid.uuid4().hex
    emit(request_id=token)
    job = api(route + "/run", body, token=token)
    tid = task_id(job["task_id"])
    emit(task_id=tid, status=job["status"])
    if not args.submit_only:
        wait(tid, args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        emit(error=str(exc))
        sys.exit(1)
