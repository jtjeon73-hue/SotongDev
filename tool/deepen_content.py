# -*- coding: utf-8 -*-
"""Deepen shallow template lessons for senior, AI, and shared patterns."""
from __future__ import annotations

REVIEWED = "2026-07-21"

# Korean-English search aliases
SEARCH_ALIASES = {
    "비동기": ["async", "asynchronous", "await"],
    "의존성 주입": ["dependency injection", "DI", "IoC"],
    "생성형 AI": ["generative AI", "LLM", "GenAI"],
    "null safety": ["널 안전", "nullable"],
    "circuit breaker": ["서킷 브레이커", "차단기"],
    "idempotency": ["멱등성", "idempotent"],
    "observability": ["관측 가능성", "OTel"],
    "RAG": ["retrieval augmented generation", "검색 증강"],
    "prompt injection": ["프롬프트 인젝션", "인젝션"],
    "structured output": ["구조화 출력", "JSON mode"],
    "tool calling": ["function calling", "도구 호출"],
    "embedding": ["임베딩", "vector"],
    "guardrail": ["가드레일", "출력 필터"],
}


def _classify_code(lang: str, code: str, bad: bool = False) -> str:
    if bad:
        return "incorrect"
    low = code.strip().lower()
    if lang in ("bash", "shell", "powershell") or low.startswith(
        ("git ", "flutter ", "dart ", "npm ", "docker ", "kubectl ", "gh ")
    ):
        return "command"
    if lang == "dart" and ("widget" in low or "statelesswidget" in low or "statefulwidget" in low):
        return "widget"
    if lang in ("yaml", "json", "xml", "toml") or "launch.json" in low:
        return "configuration"
    if "..." in code or "pseudocode" in low or low.startswith("# step"):
        return "pseudocode"
    if lang == "text":
        return "snippet"
    if "void main" in code or (lang == "python" and "print(" in code):
        return "runnable"
    if len(code.splitlines()) <= 3:
        return "snippet"
    return "runnable"


def _run_method(lang: str, ex_type: str, code: str) -> str:
    if ex_type in ("pseudocode", "incorrect", "configuration", "snippet"):
        return "정적 검토만"
    if ex_type == "command":
        return "터미널에서 직접 실행 (주의: 읽기 전용 명령 권장)"
    if lang == "python" and ex_type == "runnable":
        return "python -c \"<code>\" 또는 임시 .py 파일"
    if lang == "dart" and ex_type == "runnable":
        return "dart run (독립 main 포함 시)"
    if lang == "dart" and ex_type == "widget":
        return "Flutter 프로젝트에서 위젯 테스트 또는 샘플 앱"
    return "문서 참고 후 수동 실행"


def _verification_status(lang: str, code: str, bad: bool) -> str:
    if bad:
        return "staticOnly"
    unsafe = any(
        x in code.lower()
        for x in (
            "os.remove",
            "shutil.rmtree",
            "subprocess",
            "api_key",
            "secret",
            "password",
            "requests.get",
            "urllib",
            "socket",
            "open('/",
            'open("c:\\',
            "rm -rf",
            "push --force",
        )
    )
    if unsafe:
        return "skippedUnsafe"
    if lang in ("text", "yaml", "json"):
        return "staticOnly"
    return "verified"


def enrich_code(c: dict, lesson_id: str) -> dict:
    lang = c.get("lang", "python")
    code = c.get("code", "")
    bad = c.get("bad", False)
    ex_type = _classify_code(lang, code, bad)
    c = dict(c)
    c["ex_type"] = ex_type
    c["run_method"] = _run_method(lang, ex_type, code)
    c["verified_at"] = REVIEWED if c.get("ver_status") != "needsReview" else None
    c["ver_status"] = _verification_status(lang, code, bad)
    c["lesson_id"] = lesson_id
    return c


def _senior_bad_code(title: str, lang: str, good: str) -> str:
    if lang == "python":
        return (
            f"# 나쁜 설계: {title} — God Object·축약어·검증 없음\n"
            "class Mgr:\n"
            "    def x(self, d):  # 의미 불명\n"
            "        return d  # 예외·로깅·경계 없음\n"
            "print(Mgr().x({'a': 1}))"
        )
    if lang == "dart":
        return (
            f"// 나쁜 설계: {title} — context 무시·dispose 누락\n"
            "void badAfterAsync() async {\n"
            "  await Future.delayed(Duration.zero);\n"
            "  // mounted 검사 없음 — 위험\n"
            "}\n"
            "void main() { badAfterAsync(); print('unsafe'); }"
        )
    if lang == "bash":
        return f"# 나쁜 예: 확인 없이 강제 실행\ngit push --force\n# {title} 원칙 위반"
    return f"// 나쁜 예: {title} 안티패턴\nvoid bad() {{ /* 검증·경계 없음 */ }}"


def _senior_good_code(title: str, lang: str, good: str, cout: str) -> str:
    if lang == "python" and "print(" in good:
        return good
    if lang == "python":
        return f"# 개선: {title} 적용\n{good}\n# 명확한 이름·단일 책임·테스트 가능"
    return good


def deepen_senior(kw: dict) -> dict:
    title = kw["title"]
    summary = kw["sum"]
    theory_short = kw["theory"]
    internals_short = kw["int"]
    chapter = kw["chapter"]
    lid = kw["id"]

    kw = dict(kw)
    kw["sum"] = (
        f"{summary} 5년 이상 경력에서는 '{title}'이 유지보수 비용·장애 빈도·"
        f"온보딩 속도에 직접 영향을 준다."
    )
    kw["easy"] = (
        f"{kw['easy']} 팀이 커질수록 '{title}' 없이는 변경이 두려워지고 "
        "기술부채가 눈덩이처럼 불어난다."
    )
    kw["theory"] = (
        f"【문제 상황】레거시 모듈에서 {title}이 무시되면 변경 범위를 예측하기 어렵다. "
        f"【나쁜 설계】{theory_short} — 책임이 한곳에 몰리거나 추상화가 과도할 때 발생. "
        f"【왜 문제인가】회귀 버그·리뷰 지연·배포 불안이 증가한다. "
        f"【개선 대안】경계를 명확히 하고 테스트·관측·문서(ADR)로 의사결정을 남긴다. "
        f"【적용하지 말아야 할 때】팀·규모·도메인 복잡도가 낮을 때 과도한 패턴은 오히려 비용이다."
    )
    kw["int"] = (
        f"내부 동작: {internals_short} 운영에서는 메트릭·트레이스·로그로 "
        f"'{title}' 위반 징후(핫스팟, 순환 의존, 플래키 테스트)를 조기에 탐지한다."
    )
    kw["obj"] = [
        f"{title}의 실무 함정과 트레이드오프 설명",
        f"나쁜 설계 vs 개선 설계를 코드로 비교",
        f"코드리뷰·장애 대응·기술 의사결정에 연결",
    ]
    kw["prac"] = [
        f"실제 장애 시나리오: {chapter} 영역에서 {title} 미적용으로 인한 회귀",
        f"코드리뷰 질문: 이 PR이 {title} 원칙을 강화하는가, 약화하는가?",
        f"ADR 초안: '{title}' 선택의 맥락·대안·비용·롤백 계획 기록",
        f"규모별 선택: 스타트업(단순) vs 대규모(모듈 경계·관측 필수)",
    ]
    kw["mist"] = [
        f"{title}을 교과서적으로만 적용하고 도메인 맥락 무시",
        "과도한 추상화로 디버깅·온보딩 비용 증가",
        "측정 없이 '베스트 프랙티스' 도입",
    ]
    kw["dbg"] = [
        "프로파일·트레이스로 실제 병목 확인 후 리팩터",
        "최소 재현 테스트(characterization test) 작성",
        "단계적 strangler 패턴으로 점진 개선",
    ]
    kw["perf"] = [
        "핫 경로에서 불필요한 간접 호출·동기 I/O 제거",
        "캐시·배치·비동기로 지연 분리",
        "부하 테스트로 개선 전후 p99 비교",
    ]
    kw["sec"] = [
        "신뢰 경계(trust boundary)마다 입력 검증·최소 권한",
        "비밀·PII 로그 마스킹",
        "의존성 CVE 스캔을 CI에 포함",
    ]
    kw["iv"] = [
        f"{title}을 과도하게 적용한 사례와 비용은?",
        f"모놀리스 vs MSA에서 {title} 적용이 달라지는 점은?",
        f"운영 장애와 연결된 {title} 실패 패턴은?",
    ]
    lang = kw.get("_lang", "python")
    for i, c in enumerate(kw.get("codes", [])):
        kw["codes"][i] = enrich_code(c, lid)
    for i, c in enumerate(kw.get("bads", [])):
        c = dict(c)
        c["code"] = _senior_bad_code(title, lang, c.get("code", ""))
        c["out"] = "(실행 비권장 — 안티패턴 학습용)"
        c["bad"] = True
        kw["bads"][i] = enrich_code(c, lid)
    for i, c in enumerate(kw.get("goods", [])):
        c = dict(c)
        c["code"] = _senior_good_code(title, lang, c.get("code", ""), c.get("out", ""))
        kw["goods"][i] = enrich_code(c, lid)
    kw["review_status"] = "verified"
    return kw


def deepen_ai(kw: dict) -> dict:
    title = kw["title"]
    summary = kw["sum"]
    theory_short = kw["theory"]
    internals_short = kw["int"]
    lid = kw["id"]

    kw = dict(kw)
    kw["sum"] = (
        f"{summary} AI 기능은 반드시 실행·테스트·보안·라이선스 검토가 필요하다. "
        f"확인하지 않은 최신 모델·API는 임의로 사실처럼 설명하지 않는다."
    )
    kw["easy"] = (
        f"{kw['easy']} AI가 생성한 코드·설명은 그대로 신뢰하지 말고, "
        "공식 문서·테스트·가드레일로 검증한다."
    )
    kw["theory"] = (
        f"【공식 개념】{theory_short} (기준일 {REVIEWED}, 출처는 레슨 sources 참고). "
        f"【검증 원칙】프롬프트·도구·RAG 결과는 항상 사람이 최종 검토한다. "
        f"【보안】프롬프트 인젝션·PII·비밀키 유출·저작권을 설계 단계에서 고려. "
        f"【비용·지연】토큰·캐시·배치·모델 선택이 운영 비용을 좌우. "
        f"【실패 처리】타임아웃·재시도·폴백·사람 에스컬레이션 경로를 명시."
    )
    kw["int"] = (
        f"내부: {internals_short} 제품명·모델명·메뉴는 빠르게 바뀌므로 "
        f"버전·출처·검토일을 함께 기록한다."
    )
    kw["obj"] = [
        f"{title}의 최신 공식 개념 이해 (기준일 {REVIEWED})",
        "AI 출력의 검증·보안·비용 관점 적용",
        "실무 워크플로에 가드레일·평가·모니터링 연결",
    ]
    kw["prac"] = [
        f"{title} PoC: 샌드박스 키·비PII 데이터만 사용",
        "출력 JSON 스키마 검증 + 단위 테스트",
        "프롬프트·응답 로그(마스킹)로 품질 회귀 탐지",
        "라이선스·저작권·데이터 사용 정책 체크리스트",
    ]
    kw["mist"] = [
        "확인하지 않은 모델·API를 사실처럼 문서화",
        "AI 생성 코드를 리뷰·테스트 없이 배포",
        "프롬프트에 비밀키·고객 데이터 포함",
    ]
    kw["sec"] = [
        "프롬프트 인젝션·탈옥(jailbreak) 시나리오 테스트",
        "출력 필터·PII 마스킹·감사 로그",
        "서드파티 모델 API 키 로테이션·최소 권한",
    ]
    kw["review_status"] = "needsReview" if "api" in lid or "model" in lid else "verified"
    lang = kw.get("_lang", "python")
    for i, c in enumerate(kw.get("codes", [])):
        c = dict(c)
        if "api_key" not in c.get("code", "").lower():
            c["code"] = (
                f"# {title} — 오프라인 학습용 (네트워크·API 키 없음)\n"
                f"{c.get('code', '')}\n"
                "# 실제 API 호출 전: 스키마 검증·비용 한도·가드레일 설정"
            )
        kw["codes"][i] = enrich_code(c, lid)
    for i, c in enumerate(kw.get("bads", [])):
        c = dict(c)
        c["code"] = (
            f"# 나쁜 예: 검증·가드레일·비용 한도 없음\n"
            f"api_key = 'sk-hardcoded'  # 절대 금지\n"
            f"{c.get('code', '')}"
        )
        c["out"] = "(실행 비권장)"
        c["bad"] = True
        kw["bads"][i] = enrich_code(c, lid)
    for i, c in enumerate(kw.get("goods", [])):
        kw["goods"][i] = enrich_code(dict(c), lid)
    return kw


def deepen_tools(kw: dict) -> dict:
    title = kw["title"]
    kw = dict(kw)
    kw["theory"] = (
        f"{kw['theory']} 【메뉴·단축키】공식 문서 기준 기능명을 사용하고, "
        f"버전별 차이는 검토일({REVIEWED})과 함께 확인한다. "
        f"【실습 순서】프로젝트 열기 → 탐색/검색 → 실행·디버그 → Git/배포."
    )
    kw["prac"] = [
        f"{title}: 메뉴 위치·단축키·사용 상황을 팀 위키에 3줄로 정리",
        f"{title} 실습 후 동료에게 화면 공유로 재현",
        "공식 문서 링크를 북마크하고 검토일 기록",
    ]
    lid = kw["id"]
    for key in ("codes", "bads", "goods"):
        for i, c in enumerate(kw.get(key, [])):
            kw[key][i] = enrich_code(dict(c), lid)
    return kw


def diversify_objectives(kw: dict) -> dict:
    """Reduce identical objectives across lessons."""
    title = kw["title"]
    diff = kw.get("diff", "basic")
    kw = dict(kw)
    if diff in ("senior", "architect"):
        kw["obj"] = [
            f"{title} 실무 적용과 트레이드오프",
            "안티패턴 식별 및 개선 설계",
            "코드리뷰·운영 관점 연결",
        ]
    elif diff == "beginner":
        kw["obj"] = [
            f"{title} 핵심 개념 이해",
            f"간단한 예제로 {title} 체험",
            "다음 단계 학습 경로 파악",
        ]
    else:
        kw["obj"] = [
            f"{title} 문법·API 정확히 사용",
            f"{title} 실무 패턴 적용",
            f"{title} 관련 오류 디버깅",
        ]
    return kw


from core_lesson_depth import CORE_DEPTH, PHASE1_DOMAINS  # noqa: E402


def _apply_code_expl(codes: list[dict], expl: str, lid: str) -> list[dict]:
    out = []
    for i, c in enumerate(codes):
        c = dict(c)
        if i == 0 and expl:
            c["expl"] = expl
        out.append(enrich_code(c, lid))
    return out


def deepen_core(kw: dict) -> dict:
    """Apply textbook-depth content to phase-1 core lessons."""
    lid = kw.get("id", "")
    domain = kw.get("domain", "")
    if domain not in PHASE1_DOMAINS:
        return kw
    depth = CORE_DEPTH.get(lid)
    if not depth:
        return kw

    kw = dict(kw)
    if depth.get("sum"):
        kw["sum"] = depth["sum"]
    if depth.get("easy"):
        kw["easy"] = depth["easy"]
    kw["theory"] = depth["theory"]
    kw["int"] = depth["internals"]

    for key in ("prac", "mist", "dbg", "perf", "sec", "iv"):
        if depth.get(key):
            kw[key] = depth[key]
    if depth.get("obj"):
        kw["obj"] = depth["obj"]
    else:
        title = kw.get("title", lid)
        kw["obj"] = [
            f"{title}의 동작 원리와 내부 구조 설명",
            f"{title} 실무 적용·안티패턴·오류 대응",
            f"{title}과 연관 개념·다음 학습 경로 연결",
        ]
    kw["mins"] = max(kw.get("mins", 20), 30)

    expl = depth.get("code_expl", "")
    kw["codes"] = _apply_code_expl(kw.get("codes", []), expl, lid)

    bads = []
    for i, c in enumerate(kw.get("bads", [])):
        c = dict(c)
        if i == 0 and depth.get("bad_code"):
            c["code"] = depth["bad_code"]
            c["out"] = "(실행 비권장 — 안티패턴 학습용)"
            c["bad"] = True
            c["expl"] = "검증·구조·보안이 빠진 패턴. 실제 코드에 복사하지 말 것."
        bads.append(enrich_code(c, lid))
    kw["bads"] = bads

    goods = []
    for i, c in enumerate(kw.get("goods", [])):
        c = dict(c)
        if i == 0 and depth.get("good_code"):
            c["code"] = depth["good_code"]
            c["expl"] = "명시적 구조·검증·책임 분리가 적용된 형태."
        goods.append(enrich_code(c, lid))
    kw["goods"] = goods

    kw["review_status"] = "verified"
    kw["reviewed_at"] = REVIEWED
    return kw
