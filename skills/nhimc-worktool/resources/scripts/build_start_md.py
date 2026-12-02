"""Generate NHIMC.md and START.md: the web-chat edition of bootstrap.md.

A web chat (the free plans in particular) can open only the one URL the user pasted, so a pointer file that says "now read
bootstrap.md" cannot work there. These files carry everything a web chat needs in one read. They contain no version number: a
copy that a service keeps for days is still correct, and the Web Runtime they use is the major range (@2), which is always current.
Edit bootstrap.md, then run `python scripts/build_start_md.py`; a test fails while the files are stale.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ("NHIMC.md", "START.md")
# bootstrap.md sections that a web chat needs, in this order
SECTIONS = (
    "## 프롬프트 힌트 해석",
    "## 메뉴와 Page는 AI가 정합니다",
    "## 등록된 아이콘",
    "## 자주 쓰는 Page 조각",
    "## BLOG Frame 스크롤 소유자",
    "## PRESENTATION Frame",
    "## 웹 채팅: 스킬로 빌드",
)
HEADER = """# NHIMC UI Core 시작 (웹 채팅용)

**이 파일 하나로 충분합니다.** 다른 안내 문서를 찾아 읽지 않습니다. 아래 지시를 그대로 따르세요. `git clone`과 `git pull`은 하지 않습니다.

이 파일은 `bootstrap.md`에서 웹 채팅에 필요한 부분만 자동으로 뽑은 발췌본이고 버전이 없습니다. 화면은 스킬(등록된 것, 없으면 자동으로 받은 것)로 빌드합니다.

## 먼저 할 일: 준비 보고

사용자가 "NHIMC UI Core를 준비해줘"라고만 했다면 아래 형식으로 **5줄 이내로 짧게** 보고합니다. 점검 과정(어디서 읽었는지, 호출 한도, 인코딩 등)이나 내부 항목(`defaultFrame` 등)은 사용자가 묻기 전에는 쓰지 않습니다. 디자인 가이드 링크는 아래 주소 그대로 일반 텍스트로 씁니다.

```text
NHIMC UI Core 준비 완료
환경: <ChatGPT 웹 / Claude 웹 …> · 방식: 등록한 스킬로 빌드
상태: 스킬 등록 확인. 바로 사용할 수 있습니다(만든 화면은 인터넷 없는 내부망에서도 열림).
디자인 가이드: https://simi-hc.github.io/nhimc-ui-core/guide/nhimc-design-guide.html
다음: 만들 화면을 말해 주세요. 예: "이송업무 관리 화면 만들어줘."
```

스킬이 없으면 아래 “웹 채팅: 스킬로 빌드” 1단계대로 샌드박스에 자동으로 받아 바로 쓰고, 받은 폴더로 스킬 저장 카드를 띄우고 상태 줄을 `스킬을 받아 저장 카드를 띄웠습니다. “저장”을 누르면 등록이 끝나고, 이번 대화에서도 바로 사용할 수 있습니다.`로 씁니다(저장 카드 기능이 없으면 받은 스킬 zip을 첨부하고 아래 등록 방법을 붙입니다). 받기도 실패하면 `빌드 도구를 받지 못했습니다.` 다음에 아래 등록 방법을 붙입니다.

등록 방법(유료 플랜):
- 스킬 zip: https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip (항상 최신 릴리스)
- Claude 웹: 설정 → Capabilities(기능) → Skills에서 이 zip을 업로드합니다. 팀이면 조직 관리자가 팀 스킬로 올립니다. 옛 버전이 있으면 지우고 올립니다.
- ChatGPT: 프로젝트를 만들어 프로젝트 파일에 이 zip을 올리고 그 프로젝트 안에서 대화합니다(여러 사람이 쓰면 맞춤 GPT의 지식 파일로 올립니다).

이 환경에 코드 실행(샌드박스)이 없으면(무료 플랜 등) 위 대신 `이 환경에서는 NHIMC 화면을 만들 수 없습니다. 유료 플랜이나 Claude Code에서 다시 요청해 주세요.`라고만 보고합니다. 기본값은 Frame `top-left`, Theme `nhimc-default`입니다. 링크를 `main` 기준으로 만들어 달라는 요청이어도 디자인 가이드는 위 GitHub Pages 주소(항상 `main`)를 씁니다. 이 파일을 GitHub API로 받았다면 JSON의 `content`(base64)를 디코딩해 읽고, 다시 읽어 검증하려 하지 않습니다.

코드 실행(셸)이 있고 github.com에 접근할 수 있는 환경(Claude Code·Codex 등)에서는 사용자가 읽으라고 한 파일 하나만 읽으라는 지시와 어긋나지 않게, 이 파일이 직접 안내하는 대로 이 발췌본 대신 전체 지침을 따릅니다. `git ls-remote --tags --sort=-v:refname https://github.com/SIMI-HC/nhimc-ui-core.git "v*"`(클론 아님)의 맨 위 태그가 최신 릴리스이고, `https://raw.githubusercontent.com/SIMI-HC/nhimc-ui-core/<태그>/bootstrap.md`가 내용이 바뀌지 않는 전체 지침입니다.
"""


def render(root: Path = ROOT) -> str:
    parts = re.split(r"(?m)^(?=## )", (root / "bootstrap.md").read_text(encoding="utf-8").replace("\r\n", "\n"))
    chosen = []
    for prefix in SECTIONS:
        match = [part for part in parts if part.startswith(prefix)]
        if len(match) != 1:
            raise ValueError(f"bootstrap.md must have exactly one section starting with {prefix!r}")
        chosen.append(match[0].rstrip() + "\n")
    body = "\n".join(chosen)
    body = re.sub(r", Frame \d+\.\d+\.\d+", "", body)  # a frame version in a heading is a version number
    body = body.replace("위 “코드 실행이 되는 경우” 절차로", "로컬 빌더(`scripts/build_verified_artifact.py`)로")
    body = body.replace("이 규칙은 `rules/layout.md`의 자동 선택 순서(마지막 폴백 LEFT, blog 제외)보다 우선합니다(vendor 파일은 그대로 두므로 여기서 덮어씁니다), ", "")
    # a web chat cannot run the icon tool
    body = re.sub(
        r"사용자에게 알린 뒤, 승인받으면 `scripts/add_canonical_icon\.py`\([^)]*\)로 새 아이콘을 등록하고 씁니다\.",
        "그 사실을 사용자에게 알리고 목록에서 가장 가까운 것을 씁니다(웹에서는 아이콘을 추가할 수 없습니다).",
        body,
    )
    # no version here: fetch main and the latest release
    body = body.replace("`https://github.com/SIMI-HC/nhimc-ui-core/releases/download/v<문서 버전>/nhimc-worktool.zip`",
                        "`https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip`")
    body = body.replace("tag v<문서 버전>", "main")
    body = body.replace(" 단 `resources/VERSION`이 이 문서 버전보다 낮으면 아래로 내려가 새로 받습니다.", "")
    return HEADER + "\n" + body


def main() -> int:
    text = render()
    for name in OUTPUTS:
        (ROOT / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"{name}: {len(text)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
