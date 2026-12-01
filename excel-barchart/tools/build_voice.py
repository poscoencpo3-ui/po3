"""공정 받아쓰기(음성 → 공정 초안) HTML 만들기.

  python3 tools/build_voice.py [--artifact 출력경로]

  voice/app_src.html (본문만 있는 원본) 을 문서 머리와 함께 감싸
  download/공정받아쓰기_v<버전>_<내용>.html (파일 하나로 동작) 을 만든다.
  --artifact 를 주면 원본을 그대로 복사한다 (웹 게시용).
  --seed 공정.json --seed-out 파일.html 을 주면 그 공정이 미리 들어 있는 파일도 만든다.

  만든 파일에는 최신 엑셀 바차트 양식(tools/build.py 의 시간공정표판 xlsm)이 함께 들어간다
  (window.__XLSM → 프로그램의 [엑셀 양식 받기] 단추). 그래서 xlsm 을 먼저 만들어야 한다 (python3 tools/build.py).
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SRC = os.path.join(ROOT, "voice", "app_src.html")
OUT = os.path.join(ROOT, "download", "공정받아쓰기_v1.3_저장이력_크리티컬패스표시.html")
sys.path.insert(0, HERE)
from build import XLSM_TIME  # noqa: E402  (최신 엑셀 바차트 양식의 경로)


def wrap(body):
    return ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
            'body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
            '</head>\n<body>\n' + body + '\n</body>\n</html>\n')


def with_xlsm(body):
    """프로그램 본문에 최신 엑셀 바차트 양식을 넣는다 (본문의 마지막 <script> 앞)."""
    data = {"name": os.path.basename(XLSM_TIME), "b64": base64.b64encode(open(XLSM_TIME, "rb").read()).decode("ascii")}
    i = body.rindex("<script>")
    return body[:i] + "<script>window.__XLSM = " + json.dumps(data, ensure_ascii=False) + ";</script>\n" + body[i:]


def main():
    body = with_xlsm(open(SRC, encoding="utf-8").read())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(wrap(body))
    print("생성:", OUT, len(wrap(body)) // 1024, "KB")
    if "--artifact" in sys.argv:
        path = sys.argv[sys.argv.index("--artifact") + 1]
        with open(path, "w", encoding="utf-8") as f:
            f.write(body)
        print("생성:", path)
    # --seed 공정.json --seed-out 파일.html : 그 공정이 미리 들어 있는 파일 (열면 바로 그 공정으로 시작)
    if "--seed" in sys.argv:
        seed = open(sys.argv[sys.argv.index("--seed") + 1], encoding="utf-8").read().strip().replace("</", "<\\/")
        dst = sys.argv[sys.argv.index("--seed-out") + 1]
        i = body.rindex("<script>")
        with open(dst, "w", encoding="utf-8") as f:
            f.write(wrap(body[:i] + "<script>window.__SEED = " + seed + ";</script>\n" + body[i:]))
        print("생성:", dst)


if __name__ == "__main__":
    main()
