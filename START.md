# NHIMC UI Core 시작 (웹 채팅용)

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

스킬이 없거나 받기·실행이 안 되면 아래 “웹 채팅: 스킬로 빌드”의 판정표대로 실제로 해 보고 정하고, 표의 문구를 그대로 씁니다.

등록 방법(유료 플랜):
- 스킬 zip: https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip (항상 최신 릴리스)
- Claude 웹: 설정 → Capabilities(기능) → Skills에서 이 zip을 업로드합니다. 팀이면 조직 관리자가 팀 스킬로 올립니다. 옛 버전이 있으면 지우고 올립니다.
- ChatGPT: 프로젝트를 만들어 프로젝트 파일에 이 zip을 올리고 그 프로젝트 안에서 대화합니다(여러 사람이 쓰면 맞춤 GPT의 지식 파일로 올립니다).

이 환경에 코드 실행(샌드박스)이 없으면(무료 플랜 등) 위 대신 `이 환경에서는 NHIMC 화면을 만들 수 없습니다. 유료 플랜이나 Claude Code에서 다시 요청해 주세요.`라고만 보고합니다. 기본값은 Frame `top-left`, Theme `nhimc-default`입니다. 링크를 `main` 기준으로 만들어 달라는 요청이어도 디자인 가이드는 위 GitHub Pages 주소(항상 `main`)를 씁니다. 이 파일을 GitHub API로 받았다면 JSON의 `content`(base64)를 디코딩해 읽고, 다시 읽어 검증하려 하지 않습니다.

코드 실행(셸)이 있고 github.com에 접근할 수 있는 환경(Claude Code·Codex 등)에서는 사용자가 읽으라고 한 파일 하나만 읽으라는 지시와 어긋나지 않게, 이 파일이 직접 안내하는 대로 이 발췌본 대신 전체 지침을 따릅니다. `git ls-remote --tags --sort=-v:refname https://github.com/SIMI-HC/nhimc-ui-core.git "v*"`(클론 아님)의 맨 위 태그가 최신 릴리스이고, `https://raw.githubusercontent.com/SIMI-HC/nhimc-ui-core/<태그>/bootstrap.md`가 내용이 바뀌지 않는 전체 지침입니다.

## 프롬프트 힌트 해석

사용자 요청에 다음 줄이 있으면(Design Guide의 “프롬프트 만들기” 결과) 그대로 따릅니다. 값 뒤의 ` — 이름`은 설명이므로 무시하고 첫 토큰만 id로 씁니다.

- `frame: <id>` → 저작 원본 `<html data-frame="<id>">` (`left`, `left-blank`, `left-dual`, `top`, `top-left`, `presentation`, `presentation-vertical`, `blog`). `frame:` 줄이 없으면 `(미선택 - AI 추천)`과 똑같이 취급해, 업무에 맞춰 AI가 고릅니다. 단 AI 추천은 `left`/`left-blank`를 고르지 않고 `top-left`(=DEFAULT Frame)·`top` 중에서 고르며(애매하면 `top-left`), 소식·콘텐츠형 화면이면 `blog`도 가능합니다. `left-dual`(아이콘 레일+하위 메뉴 패널을 둔 2단계 메뉴용 LEFT)도 후보지만 가장 후순위입니다 — 메뉴가 2단계이고 하위 화면이 많아 `top-left`·`top`으로 담기 어려울 때만 고릅니다. `presentation`/`presentation-vertical`은 PPT·발표·슬라이드용일 때만 고릅니다. `nhimc-default`는 레지스트리 내부 id일 뿐이며 `frame:` 값으로 쓰지 않습니다 — 사용자가 "디폴트로 해줘"라고 명시하면 `left`를 뜻합니다.
- `scroll-owner: <main|document>` → BLOG 전용. `<html data-scroll-owner="document">`. 없으면 `main`. 아래 “BLOG Frame 스크롤 소유자” 참고.
- `theme: <id>` → `<html data-theme-color="<id>">` (`nhimc-default`, `mint`, `pear`, `apricot`, `neutral`, `color-mix`). 라이트/다크는 `data-theme="light|dark"`.
- `requirements: …` → 화면 요구사항. 메뉴와 Page 구성은 이 내용에서 AI가 판단합니다.
- 값이 `(미선택 - AI 추천)`이면 업무에 맞춰 AI가 고릅니다. `frame:` 줄을 생략했을 때도 같습니다. `theme:` 줄을 생략하면 기본 테마 `nhimc-default`(NHIMC 기본)를 씁니다.

## 메뉴와 Page는 AI가 정합니다

Frame은 그대로 복사되고, AI는 **메뉴 JSON**과 **Page(Content)** 두 영역만 채웁니다.

1. 업무 요구를 보고 필요한 메뉴와 Page 수를 판단합니다. 메뉴는 `<script type="application/json" data-nhimc-menu>[{"id":"items","label":"품목 관리","icon":"hospital","href":"#items"}]</script>` 형식이며 그룹은 `children`(최대 3단)으로 표현합니다. `icon`은 아래 “등록된 아이콘” 목록에 있는 이름만 씁니다(`dashboard`, `list`, `users`, `settings`, `calendar`, `bar-chart`, `hospital`, `ambulance` 등). 메뉴 `id`는 될 수 있으면 아이콘 이름과 겹치지 않게 짓습니다(빌더가 이 둘을 서로 다른 네임스페이스로 렌더링하므로 겹쳐도 깨지지는 않지만, 겹치지 않는 편이 더 명확합니다). 업무에 맞는 아이콘이 등록 목록에 없으면 비슷한 다른 아이콘으로 임의 대체하지 말고 그 사실을 사용자에게 알리고 목록에서 가장 가까운 것을 씁니다(웹에서는 아이콘을 추가할 수 없습니다).
2. 메뉴 항목마다 Page 하나를 같은 순서로 만듭니다. `id`와 `href="#id"`가 일치해야 합니다.
3. Page가 하나면 `<main data-nhimc-role="content">…</main>` 하나만 둡니다. 둘 이상이면 각각 `<section data-screen-panel="메뉴id"><main data-nhimc-role="content">…</main></section>`로 감쌉니다. 메뉴 클릭 시 화면 전환과 현재 메뉴 표시는 Frame이 처리하므로 직접 만들지 않습니다.
4. 각 Page는 등록 Component와 Layout Primitive(`nhimc-page-header`, `nhimc-toolbar`, `nhimc-grid`, `nhimc-form-grid`, `nhimc-card`, …)만으로 채웁니다. Page마다 구성(검색·표·카드·폼·차트·탭)은 자유입니다.

## 등록된 아이콘 (메뉴 `icon`에는 이 이름만)

`menu` `panel-left` `home` `dashboard` `grid` `list` `more-horizontal` `more-vertical` `chevron-left` `chevron-right` `chevron-up` `chevron-down` `arrow-left` `arrow-right` `arrow-up` `arrow-down` `expand` `collapse` `plus` `minus` `x` `check` `search` `filter` `refresh` `undo` `redo` `edit` `trash` `copy` `save` `download` `upload` `file` `file-text` `folder` `folder-open` `archive` `printer` `paperclip` `image` `user` `users` `user-plus` `user-check` `badge-id` `lock` `unlock` `key` `shield` `shield-check` `eye` `eye-off` `settings` `sliders` `power` `log-in` `log-out` `help-circle` `info` `check-circle` `x-circle` `alert-circle` `alert-triangle` `bell` `bell-off` `clock` `calendar` `calendar-check` `history` `timer` `mail` `send` `message` `phone` `megaphone` `link` `external-link` `building` `hospital` `stethoscope` `heart-pulse` `activity` `pill` `syringe` `flask` `thermometer` `bed` `ambulance` `clipboard` `clipboard-list` `table` `database` `bar-chart` `line-chart` `pie-chart` `trend-up` `trend-down` `wifi` `server` `monitor` `smartphone` `sun` `moon` `palette` `star` `bookmark` `tag` `map-pin` `briefcase` `award` `flag` `ban`

## 자주 쓰는 Page 조각 (복사해서 값만 바꿉니다)

목록 Page의 표 카드는 이 구조를 그대로 씁니다. 페이지 이동은 반드시 `nav.pages`(정본 Pagination)를 쓰고, 버튼에 `btn` 클래스를 직접 붙이지 않습니다.

```html
<section class="card nhimc-card" data-nhimc-component="ContentCard">
  <div class="nhimc-card-head"><strong>이송 요청 목록</strong>
    <div class="nhimc-card-head-end"><span>총 37건</span><button class="btn" type="button" data-nhimc-component="Button">새로고침</button></div>
  </div>
  <div class="nhimc-scroll"><table data-nhimc-component="Table" aria-label="이송 요청 목록">…</table></div>
  <div class="nhimc-pagination" data-nhimc-role="pagination" data-nhimc-component="PaginationArea">
    <nav class="pages" data-nhimc-component="Pagination" aria-label="페이지 이동"><button type="button" aria-label="이전 페이지">이전</button><button type="button" class="on" aria-current="page">1</button><button type="button">2</button><button type="button" aria-label="다음 페이지">다음</button></nav>
  </div>
</section>
```

- 제목과 건수·버튼이 한 줄이면 `nhimc-card-head`(카드 안) 또는 `nhimc-toolbar`+`nhimc-toolbar-end`(카드 밖)를 씁니다. 직접 `display:flex`를 쓰지 않습니다.
- 구역을 색으로 구분하려면 `<section class="card nhimc-card" data-nhimc-accent="sky">`처럼 속성 하나만 붙입니다(`sky`·`pear`·`apricot`·`yellow`·`purple`·`pink`·`amber`). 카드 머리와 테두리, `<dialog class="dialog-box">`의 머리, `badge`(필수·선택 표시)에 같은 방식으로 쓰며 `style="background:…"` 인라인 색은 쓰지 않습니다. 분류용 강조일 뿐 주요 버튼은 계속 `btn primary`입니다. `purple`·`pink`·`amber`는 `theme: color-mix`에서만 고유 색이고, 다른 테마에서는 `sky`·`apricot`·`yellow` 색으로 대신 보입니다.
- 상태 표시는 `badge ok|warn|bad`, 버튼은 `btn primary|ghost|ghost-subtle`, 검색 필드는 `label.field`입니다.
- `nhimc-scroll` 안 `table`의 최소 너비는 기본이 컨테이너 폭(`--table-min: 100%`)입니다. 열이 많아 넓게 둬야 하면 `<div class="nhimc-scroll" style="--table-min:640px">`처럼 지정합니다(`nhimc-grid`의 `--grid-min`과 같은 방식). 짧은 표를 좁은 카드에 넣을 때 불필요한 가로 스크롤이 생기지 않도록 지정하지 않은 기본값을 그대로 둡니다.

화면 위쪽의 제목 줄·검색 조건·핵심 수치는 아래 조각을 그대로 씁니다. **클래스를 새로 만들지 않습니다.**

```html
<div class="nhimc-page-header">
  <div><h1>이송 현황</h1><p>오늘 접수된 이송 요청을 조회합니다.</p></div>
  <div class="nhimc-actions"><button class="btn primary" type="button" data-nhimc-component="Button">이송 요청 등록</button></div>
</div>

<section class="card nhimc-card" data-nhimc-component="ContentCard SearchFilter">
  <div class="nhimc-card-head"><strong>조회 조건</strong></div>
  <div class="nhimc-card-body">
    <div class="nhimc-toolbar">
      <label class="field"><span>이송일</span><input type="date"></label>
      <label class="field"><span>환자명</span><input type="text" placeholder="환자명 입력"></label>
      <label class="field"><span>이송상태</span><select><option>전체</option><option>대기</option><option>완료</option></select></label>
      <div class="nhimc-toolbar-end"><button class="btn ghost" type="button" data-nhimc-component="Button">초기화</button><button class="btn primary" type="button" data-nhimc-component="Button">조회</button></div>
    </div>
  </div>
</section>

<div class="nhimc-grid nhimc-stat-grid">
  <section class="card nhimc-card nhimc-stat" data-nhimc-accent="sky" data-nhimc-component="Stat">
    <div class="nhimc-card-head"><strong>전체 요청</strong></div>
    <div class="nhimc-card-body nhimc-stat-body"><p class="nhimc-stat-value">37<span class="nhimc-stat-unit">건</span></p><small class="nhimc-stat-note">오늘 접수</small></div>
  </section>
</div>
```

- **클래스는 한 묶음입니다. 조각의 클래스를 줄이거나 바꾸지 않습니다.** 카드는 항상 `card nhimc-card`, 버튼은 항상 `btn`(강조는 `btn primary`), 입력은 `label.field`, 핵심 수치 격자는 `nhimc-grid nhimc-stat-grid`입니다. 한쪽만 쓰면 테두리·배경·버튼 모양이 빠져 밋밋하게 나옵니다.
- 핵심 수치 카드(MetricOverview)는 위 `nhimc-stat` 조각만 씁니다(2~4개를 `nhimc-grid nhimc-stat-grid`에 나란히). `.metric`·`.metrics`처럼 클래스를 지어내면 스타일이 없어 글자가 붙어 보이고, 빌더는 거부합니다. 카드 안 본문은 `nhimc-card-body`에 넣습니다.
- 검색 조건은 `nhimc-toolbar` 안에 `label.field`를 나란히 두고 버튼은 `nhimc-toolbar-end`로 오른쪽에 둡니다(`nhimc-form-grid`는 여러 줄짜리 입력 폼용입니다). 제목 줄의 버튼은 `nhimc-page-header` 안의 `nhimc-actions`입니다.
- 표의 칸은 줄바꿈하지 않고 표가 `nhimc-scroll` 안에서 가로로 스크롤됩니다. 설명처럼 긴 글을 줄바꿈해야 하는 칸에만 `class="nhimc-wrap"`을 붙입니다.
- 숫자 열은 `th`와 그 열의 모든 `td`에 `class="nhimc-num"`을 붙입니다(오른쪽 정렬, 자릿수 폭 일정). `style="text-align:right"`를 칸마다 쓰지 않습니다. 헤더 메뉴 위에 마우스를 올렸을 때의 넓은 강조 배경은 BLOG Frame이 알아서 그립니다.
- 등록되지 않은 CSS 클래스는 쓰지 않습니다. 자주 틀리는 것: `card-head`→`nhimc-card-head`, `fields`→`nhimc-toolbar`, `actions`→`nhimc-actions`, `table-wrap`→`nhimc-scroll`, `title`→`nhimc-page-header`, `badge warning`·`badge secondary`→`badge warn`·`ok`·`bad`.
- `data-nhimc-component`는 화면 모양에 영향이 없는 표시용 속성이라 빼도 됩니다. 붙일 때는 위 조각에 붙은 위치를 그대로 따르고, 등록된 이름만 씁니다(예: `PageHeader`, `ContentCard`, `SearchFilter`, `Toolbar`, `Button`, `Field`, `Input`, `Select`, `Table`, `Badge`, `Pagination`, `Stat`, `Alert`, `Empty`, `Tabs`, `Dialog`). 등록되지 않은 이름을 붙이면 빌더가 거부합니다.
- **Frame이 알아서 하는 것은 직접 만들지 않습니다.** 카드가 나타나는 모션과 마우스를 올렸을 때의 효과, 본문을 240px 넘게 스크롤하면 오른쪽 아래에 나오는 ‘맨 위로’ 버튼, `nhimc-stat-value`의 숫자 올라가기, 다크 모드에서 톤다운되는 강조 카드 머리·주요 버튼, 넓어진 도움말 창입니다. 같은 기능을 `<style>`·`<script>`·`position:fixed`·`@keyframes`로 따로 만들지 않습니다. 시스템의 ‘모션 줄이기’ 설정이면 움직임은 모두 꺼집니다.
- 태그(`badge`)나 아무 요소에 한 줄 설명을 달려면 `data-tip` 속성을 씁니다: `<span class="badge warn" data-tip="6년이 지난 장비입니다" data-nhimc-component="Badge">확인</span>`. 마우스를 올리면 말풍선으로 뜨고, 표 안에서도 잘리지 않습니다.

## BLOG Frame 스크롤 소유자 (`blog`)

스크롤 소유자는 새 Layout이 아니라 **BLOG Frame 안의 상태**입니다. `<html data-scroll-owner="main|document">`로 고르고, 없으면 `main`입니다.

- `main`(기본): app-shell은 `100svh`, SiteHeader는 `flex:none`(sticky 아님, 반투명), **Main(`.content`)만 스크롤**합니다.
- `document`: 문서 전체가 스크롤합니다. SiteHeader는 sticky로 바뀌고 **반투명 + blur**(`--site-header-surface` 캔버스색(`#f4f7fa`/`#0a0a0a`) 40% 불투명 + `backdrop-filter: blur(12px)`, `border-bottom: 1px solid var(--color-border-accent)`, 정본 `--shadow-lg`)입니다. sticky + 완전 투명 조합은 만들지 않습니다.
- 앵커(`#id`)는 sticky 헤더 높이를 반영한 `scroll-margin-top`으로 이동합니다. 페이지에서 따로 보정하지 않습니다.
- 헤더 색은 `!important`가 아니라 토큰(`--site-header-surface`)으로 제어합니다. 로고·내비게이션·도움말·모바일 메뉴·Footer는 두 상태에서 같습니다.
- 소유자 전환은 `document.documentElement.dataset.scrollOwner`만 바꾸면 됩니다.
- 본문 칼럼은 기본 1560px(`--blog-width`)로 넓고 SiteHeader도 같은 폭에 맞춰집니다. 화면 폭을 바꾸는 CSS를 직접 쓰지 않습니다.

## PRESENTATION Frame (`presentation`, `presentation-vertical`) — 공통 계약

`presentation`(가로 발표)과 `presentation-vertical`(세로 발표)은 **방향만 다르고 하나의 Presentation Base Contract를 따릅니다.** 공통 Runtime(`src/presentation/presentation-runtime.js`)과 Frame 패치(`scripts/frame_patches.py`)가 두 Frame에 같은 코드로 적용되며, 방향에 따라 달라지는 것은 슬라이드 이동 방향, 방향키(가로 ←/→, 세로 ↑/↓), 흐름(Flow) 방향뿐입니다.

- Frame이 소유하고 AI가 만들거나 고치지 않는 것: Header, Controller(점·화살표), Branding·Logo·favicon, Theme, Font, Icon, Safe Area, 슬라이드 요소, animation·transition, navigation, Runtime.
- Frame은 Header·Controller 밖에 **Content Safe Area**를 제공하고 Content를 그 안 **시각적 중앙**에 놓습니다. AI는 `main[data-nhimc-role="content"]`만 작성합니다.
- 헤더·컨트롤러를 피하려는 `margin`·`padding`·`position:absolute/fixed`·`translate`·`100vh` 계산·높이 숫자는 쓰지 않습니다. 사용자에게 “헤더와 컨트롤러를 피해서 작성하라”는 별도 프롬프트를 요구하지 않습니다.
- 슬라이드 전환·active 상태·prev/next·점·키보드는 Runtime이 처리합니다. Content에 `@keyframes`, `transition` 재정의, `display`·active class를 바꾸는 스크립트를 넣지 않습니다.

Content 작성 규칙(발표용):

1. 한 슬라이드에 핵심 메시지 하나. 제목 + 핵심 내용, 본문은 짧게, 포인트는 3~5개 이내.
2. `PresentationHero`(제목·부제 `.nhimc-presentation-hero`)와 `PresentationFlow`(단계·흐름 `ol.nhimc-presentation-flow`; presentation은 가로, presentation-vertical은 세로로 Frame이 방향을 정함)를 우선 씁니다. Content 루트는 Frame이 `PresentationContent`로 자동 배치합니다.
3. Hero message, Process flow, Key points, Comparison, Summary, Closing message 구조를 쓰고 ContentCard·Toolbar·FormGrid·Table·Pagination·SearchFilter는 최소로 씁니다. Form·Pagination·SearchFilter는 쓰지 않습니다.
4. 핵심 Content는 Safe Area 높이의 약 60~75%에 둡니다. 넘치면 ① 문장 축약 ② 항목 수 감소 ③ Card 수 감소 ④ 다음 슬라이드로 분리 순서로 줄입니다. 스크롤되는 슬라이드는 기본값이 아닙니다. 한 화면(16:9)에 들어가지 않으면 검증이 Safe Area 초과를 알리므로 반드시 줄이거나 나눕니다.

생성 순서: ① Frame 확인 ② Presentation Runtime 확인 ③ Layout Registry(`registry/layouts.json`) 확인 ④ Presentation Primitive 사용 ⑤ Content만 작성 ⑥ Safe Area 중앙 정렬 확인 ⑦ animation·navigation 보존 확인 ⑧ overflow 검사.

## 웹 채팅: 스킬로 빌드해 오프라인 `index.html` 주기

웹 채팅(Claude 웹, ChatGPT 웹 등)은 **코드 실행(샌드박스)이 되는 유료 플랜**에서 화면을 만듭니다. 샌드박스에서 스킬(등록된 것, 없으면 자동으로 받은 것)의 빌더를 실행해 CSS·스크립트·폰트·아이콘이 모두 든 단일 `index.html`을 만들고 **다운로드 파일로 첨부**합니다. 이 파일은 외부 주소를 부르지 않아 인터넷이 없는 병원 내부망에서도 그대로 열립니다. AI가 파일 내용을 손으로 써서 붙이지 않고 반드시 빌더를 실행합니다.

**판정 순서.** 대화마다 같은 결과가 나오도록 이 순서와 문구를 그대로 씁니다. 짐작으로 정하지 말고 **실제로 실행해 보고** 정합니다.

| 순서 | 확인(실제로 실행) | 되면 | 안 되면 사용자에게 보여 줄 문구 |
|---|---|---|---|
| 1 | 스킬 목록(ChatGPT는 프로젝트 파일)에 `nhimc-worktool`이 있고 `resources/VERSION`이 이 문서 버전 이상인가 | 그 스킬을 쓰고 `스킬 등록 확인. 바로 사용할 수 있습니다(만든 화면은 인터넷 없는 내부망에서도 열림).` | 2로 |
| 2 | 샌드박스에서 `python3 -c "print(1)"`이 실행되는가 | 3으로 | `이 대화에서는 코드를 실행할 수 없어 화면을 만들 수 없습니다. 설정 → 기능에서 “파일 생성 및 편집”을 켜고 새 대화에서 다시 요청해 주세요. (설정에 이 항목이 없으면 이 플랜에서는 쓸 수 없습니다.)` 후 멈춤 |
| 3 | 아래 1단계의 릴리스 zip 받기, 안 되면 `git fetch` 받기가 되는가 | 받은 폴더로 저장 카드를 띄우고 `스킬을 받아 저장 카드를 띄웠습니다. “저장”을 누르면 등록이 끝나고, 이번 대화에서도 바로 사용할 수 있습니다.` (저장 카드 기능이 없으면 받은 zip을 첨부하고 `스킬을 받아 준비했습니다. 이번 대화에서 바로 사용할 수 있습니다.`) | `인터넷이 막혀 스킬을 받지 못했습니다. 둘 중 하나를 해 주세요. ① 아래 zip을 받아 이 대화에 첨부하면 바로 저장 카드를 띄웁니다. ② 설정 → 기능 → “파일 생성 중 인터넷 사용”을 켜고 새 대화에서 다시 요청하면 자동으로 받습니다.` 다음 줄에 `https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip` 후 멈춤 |
| - | 사용자가 zip을 첨부함 | 3의 “되면”과 같이 저장 카드 | - |

1. **빌드 도구 준비.** 아래 순서로 처음 되는 것의 `resources/`를 `<루트>`로 씁니다.
   - **등록된 스킬**: Claude 웹은 `nhimc-worktool` 스킬 폴더, ChatGPT는 프로젝트 파일의 `nhimc-worktool.zip`을 임시 폴더에 푼 `nhimc-worktool/`.
   - **릴리스 zip**: 샌드박스에서 `https://github.com/SIMI-HC/nhimc-ui-core/releases/latest/download/nhimc-worktool.zip`을 임시 폴더에 받아 풉니다.
   - **git으로 태그 하나만 받기**(위 다운로드가 막혔을 때): 클론하지 않고 샌드박스 임시 폴더에서 다음을 실행합니다. 스킬 폴더는 `/tmp/nhimc/skills/nhimc-worktool/`입니다.

     ```bash
     git init -q /tmp/nhimc && cd /tmp/nhimc
     git fetch -q --depth 1 https://github.com/SIMI-HC/nhimc-ui-core.git main
     git archive FETCH_HEAD skills/nhimc-worktool | tar -x
     ```

     사용자 PC·작업 폴더를 건드리지 않고 대화가 끝나면 사라지므로 프롬프트의 “git clone 금지”와 충돌하지 않습니다.
   - 셋 다 안 되면 판정표의 문구로 안내하고 멈춥니다. 손으로 쓴 HTML이나 외부 스크립트를 부르는 화면을 대신 만들지 않습니다.

   받았다면(사용자가 zip을 첨부한 경우 포함) **준비 단계에서 바로 스킬 저장 카드를 띄웁니다.** 이 환경이 대화에서 스킬을 만들어 계정에 저장하게 하는 기능을 주면, 받은 `nhimc-worktool` 폴더(맨 위에 `SKILL.md`)를 그 기능에 그대로 넘겨 저장 카드를 보여 주고 “저장을 누르면 등록이 끝납니다”라고 알립니다. 그런 기능이 없으면 받은 폴더를 `nhimc-worktool.zip`(맨 위 폴더 `nhimc-worktool/`)으로 묶어 첨부하고 “등록 방법(웹)”을 안내합니다. 저장을 누르지 않아도 이번 대화의 화면은 받은 빌더로 만듭니다.
2. **저작 원본 작성.** 저작 원본을 **임시 위치의 `source.html`로 저장합니다**(사용자 폴더에 두지 않습니다).

   ```html
   <!doctype html>
   <html lang="ko" data-theme="light" data-frame="top-left">
   <head><meta charset="utf-8"><title>화면 제목</title></head>
   <body>
   <main data-nhimc-role="content">…등록 Component와 Layout Primitive만…</main>
   <script type="application/json" data-nhimc-menu>[{"id":"main","label":"메뉴","icon":"hospital","href":"#main"}]</script>
   </body></html>
   ```

   화면이 둘 이상이면 화면마다 `<section data-screen-panel="메뉴id"><main data-nhimc-role="content">…</main></section>`로 감쌉니다(메뉴 항목과 개수·순서가 같게). 바깥에 `<main>` 하나를 두고 그 안에 화면을 모으지 않습니다. `<style>`, 외부 `<script src>`, 폰트, 아이콘, 로고, 자체 Frame은 넣지 않습니다. Frame은 `data-frame`, 테마는 `data-theme-color`, BLOG 스크롤은 `data-scroll-owner`로 정합니다. 메뉴 `icon`은 위 “등록된 아이콘” 목록의 이름만 씁니다.
3. **빌드.** Chromium이 있으면 `python <루트>/scripts/build_verified_artifact.py --input <임시>/source.html --output <임시>/out/index.html`로 브라우저 검증까지 마칩니다. 없으면(대부분의 웹 샌드박스) `python <루트>/scripts/build_single_html.py --input <임시>/source.html --output <임시>/out/index.html`로 만들고 보고에 “브라우저 검증은 하지 못했습니다”를 한 줄 덧붙입니다. 빌더가 오류(등록되지 않은 클래스 등)를 내면 원본을 고쳐 다시 빌드합니다. 빌더는 파이썬 표준 라이브러리만 씁니다.
4. **전달.** `index.html` 하나만 다운로드 파일로 첨부하고 “인터넷 없이(내부망에서도) 열립니다”를 알립니다. 원본과 임시 파일은 첨부하거나 언급하지 않습니다.

예전 방식인 Web Runtime(`dist/nhimc-web.js`를 `<script src>`로 부르는 미리보기)은 더 이상 안내하지 않습니다. 인터넷이 막힌 내부망에서 열리지 않기 때문입니다. 이미 그 방식으로 만든 화면을 위해 파일만 유지합니다.
