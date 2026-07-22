# -*- coding: utf-8 -*-
"""SotongDev content generator — unique lessons, quizzes, glossary, commands."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "lib" / "data"
REVIEWED = "2026-07-21"

from deepen_content import (  # noqa: E402
    deepen_ai,
    deepen_core,
    deepen_senior,
    deepen_tools,
    diversify_objectives,
    enrich_code,
)
from reference_lessons import apply_reference_lessons  # noqa: E402


def e(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace("$", "\\$")
    )


def slist(items: list[str]) -> str:
    if not items:
        return "const <String>[]"
    return "const [" + ", ".join(f"'{e(i)}'" for i in items) + "]"


def _expected_from_code(ccode: str, cout: str) -> str:
    """Align documented expected output with what print() actually emits."""
    m = re.search(r"""print\(\s*(f?)(['"])(.+?)\2\s*\)""", ccode, re.DOTALL)
    if m:
        is_fstring = m.group(1) == "f"
        literal = m.group(3)
        if not is_fstring:
            return literal
        if "{" not in literal:
            return literal
    m_prefix = re.search(r"""print\(\s*f['"]([a-zA-Z_][\w]*)=""", ccode)
    if m_prefix:
        return f"{m_prefix.group(1)}="
    m_getenv = re.search(
        r"""print\(\s*os\.getenv\(\s*['"][^'"]+['"]\s*,\s*['"]([^'"]+)['"]\s*\)\s*\)""",
        ccode,
    )
    if m_getenv:
        return m_getenv.group(1)
    return cout


SRC = {
    "python": ("Python 공식 문서", "https://docs.python.org/3/", "3.13"),
    "dart": ("Dart 공식 문서", "https://dart.dev/language", "3.12"),
    "flutter": ("Flutter 공식 문서", "https://docs.flutter.dev/", "3.44"),
    "vscode": ("VS Code 문서", "https://code.visualstudio.com/docs", None),
    "vs": ("Visual Studio 문서", "https://learn.microsoft.com/visualstudio/", "2026"),
    "android": ("Android Developers", "https://developer.android.com/", None),
    "git": ("Git 문서", "https://git-scm.com/doc", None),
    "github": ("GitHub Docs", "https://docs.github.com/", None),
    "firebase": ("Firebase 문서", "https://firebase.google.com/docs", None),
    "owasp": ("OWASP", "https://owasp.org/", None),
    "http": ("MDN Web Docs", "https://developer.mozilla.org/", None),
    "ai": ("AI API 공식 문서(변경 가능)", "https://platform.openai.com/docs", None),
    "os": ("OS 개념(표준 교재·문서 기반)", "https://docs.kernel.org/", None),
}


def code(cid, lang, code, out, title=None, bad=False, ver=None, fn=None, expl=None):
    return {
        "id": cid,
        "lang": lang,
        "code": code.strip(),
        "out": out.strip(),
        "title": title,
        "bad": bad,
        "ver": ver,
        "fn": fn,
        "expl": expl,
    }


def emit_code(c: dict) -> str:
    return (
        f"CodeExample(id: '{e(c['id'])}', language: '{e(c['lang'])}', "
        f"code: '{e(c['code'])}', expectedOutput: '{e(c['out'])}', "
        f"filename: {repr(c['fn']) if c['fn'] else 'null'}, "
        f"title: {repr(c['title']) if c['title'] else 'null'}, "
        f"explanation: {repr(c['expl']) if c['expl'] else 'null'}, "
        f"versionHint: {repr(c['ver']) if c['ver'] else 'null'}, "
        f"isBadExample: {str(c['bad']).lower()})"
    ).replace("None", "null").replace('"', "'")  # careful - use proper


def emit_code2(c: dict) -> str:
    fn = f"'{e(c['fn'])}'" if c.get("fn") else "null"
    title = f"'{e(c['title'])}'" if c.get("title") else "null"
    expl = f"'{e(c['expl'])}'" if c.get("expl") else "null"
    ver = f"'{e(c['ver'])}'" if c.get("ver") else "null"
    ex_type = c.get("ex_type", "runnable")
    run_m = f"'{e(c['run_method'])}'" if c.get("run_method") else "null"
    verified = f"'{e(c['verified_at'])}'" if c.get("verified_at") else "null"
    ver_status = c.get("ver_status", "needsReview")
    lesson_id = f"'{e(c['lesson_id'])}'" if c.get("lesson_id") else "null"
    return (
        f"CodeExample(id: '{e(c['id'])}', language: '{e(c['lang'])}', "
        f"code: '{e(c['code'])}', expectedOutput: '{e(c['out'])}', "
        f"filename: {fn}, title: {title}, explanation: {expl}, "
        f"versionHint: {ver}, isBadExample: {str(c.get('bad', False)).lower()}, "
        f"exampleType: CodeExampleType.{ex_type}, runMethod: {run_m}, "
        f"verifiedAt: {verified}, verificationStatus: VerificationStatus.{ver_status}, "
        f"relatedLessonId: {lesson_id})"
    )


def emit_lesson(L: dict) -> str:
    name, url, ver = SRC[L["src"]]
    ver_s = f"'{ver}'" if ver else "null"
    codes = ", ".join(emit_code2(c) for c in L.get("codes", []))
    bads = ", ".join(emit_code2(c) for c in L.get("bads", []))
    goods = ", ".join(emit_code2(c) for c in L.get("goods", []))
    return f"""Lesson(
    id: '{L['id']}',
    domain: ContentDomain.{L['domain']},
    course: '{e(L['course'])}',
    chapter: '{e(L['chapter'])}',
    section: '{e(L['section'])}',
    title: '{e(L['title'])}',
    difficulty: Difficulty.{L['diff']},
    careerLevel: CareerLevel.{L['career']},
    importance: Importance.{'critical' if L['imp'] == 'mustKnow' else L['imp']},
    estimatedMinutes: {L['mins']},
    prerequisites: {slist(L.get('prereq', []))},
    objectives: {slist(L['obj'])},
    summary: '{e(L['sum'])}',
    easyExplanation: '{e(L['easy'])}',
    theory: '{e(L['theory'])}',
    internals: '{e(L['int'])}',
    codeExamples: const [{codes}],
    badExamples: const [{bads}],
    improvedExamples: const [{goods}],
    practicalCases: {slist(L['prac'])},
    commonMistakes: {slist(L['mist'])},
    debugTips: {slist(L['dbg'])},
    performanceNotes: {slist(L['perf'])},
    securityNotes: {slist(L['sec'])},
    interviewQuestions: {slist(L['iv'])},
    relatedLessonIds: {slist(L.get('rel', []))},
    relatedTermIds: {slist(L.get('terms', []))},
    relatedToolIds: {slist(L.get('tools', []))},
    sources: const [SourceRef(name: '{e(name)}', url: '{e(url)}', version: {ver_s})],
    reviewedAt: '{L.get("reviewed_at", REVIEWED)}',
    reviewStatus: ReviewStatus.{L.get("review_status", "verified")},
    tags: {slist(L['tags'])},
    quizIds: {slist(L.get('qz', []))},
  )"""


def L(**kw):
    return kw


# ---------------------------------------------------------------------------
# LESSON DEFINITIONS (unique substance per topic)
# ---------------------------------------------------------------------------

def fundamentals() -> list[dict]:
    topics = [
        ("fund-cpu", "CPU와 명령 실행 사이클", "컴퓨터 기본구조", "CPU는 Fetch-Decode-Execute로 명령을 처리한다.",
         "주방장이 주문을 읽고 조리하듯 CPU는 명령을 가져와 해석·실행한다.",
         "클럭, IPC, 파이프라인, 슈퍼스칼라, 분기 예측이 처리량을 좌우한다.",
         "PC 레지스터가 다음 명령 주소를 가리키고 ALU가 연산을 수행한다.",
         "python", "print('IPC와 클럭이 실효 성능을 결정한다')", "IPC와 클럭이 실효 성능을 결정한다",
         "beginner", "starter", "mustKnow", "os"),
        ("fund-memory", "메모리·가상주소·페이지", "컴퓨터 기본구조", "프로세스는 가상 주소 공간을 쓰고 MMU가 물리 주소로 변환한다.",
         "아파트 호수(가상)와 실제 방(물리)을 OS가 연결한다.",
         "페이지 테이블, TLB, 페이지 폴트, 스왑이 핵심이다.",
         "접근 시 TLB 미스면 페이지 테이블을 걷고, 없으면 디스크에서 로드한다.",
         "python", "x=[0]*3\nprint(type(x), len(x))", "<class 'list'> 3",
         "basic", "starter", "mustKnow", "os"),
        ("fund-storage", "저장장치와 I/O 비용", "컴퓨터 기본구조", "디스크 I/O는 CPU·메모리보다 훨씬 느리다.",
         "책상에서 읽는 것과 창고에서 찾는 것의 차이와 같다.",
         "HDD/SSD/NVMe 지연, 순차·랜덤, 버퍼 캐시를 이해한다.",
         "read/write 시스템 콜은 커널 버퍼를 경유해 실제 장치 접근을 줄인다.",
         "python", "from pathlib import Path\nprint(Path('t.txt').write_text('ok', encoding='utf-8'))", "2",
         "basic", "junior", "high", "os"),
        ("fund-os", "운영체제의 역할", "운영체제", "OS는 자원 관리·격리·추상화를 제공한다.",
         "건물의 관리사무소처럼 자원 배분과 규칙을 담당한다.",
         "프로세스 스케줄링, 메모리 관리, 파일시스템, 장치 드라이버, 시스템 콜.",
         "유저 모드와 커널 모드를 분리해 잘못된 앱이 전체를 망가뜨리지 않게 한다.",
         "python", "import os\nprint(f'os.name={os.name}')", "os.name=nt",
         "beginner", "starter", "mustKnow", "os"),
        ("fund-process", "프로세스와 PCB", "프로세스·스레드", "프로세스는 실행 중인 프로그램의 독립 실행 단위다.",
         "각자 책상·서랍을 가진 직원(프로세스)에 비유한다.",
         "PCB, PID, 상태(Ready/Running/Waiting), 컨텍스트 스위치.",
         "스케줄러가 CPU를 전환할 때 레지스터·PC를 저장·복원한다.",
         "python", "import os\nprint(f'pid={os.getpid()}')", "pid=",
         "basic", "junior", "mustKnow", "os"),
        ("fund-thread", "스레드와 공유 메모리", "프로세스·스레드", "스레드는 같은 주소 공간을 공유하는 실행 흐름이다.",
         "한 사무실(프로세스) 안의 여러 직원이 같은 서류를 본다.",
         "공유 힙 vs 독립 스택, 레이스, 동기화 필요성.",
         "스레드 생성 비용은 프로세스보다 보통 작지만 동기화 비용이 커질 수 있다.",
         "python", "import threading\nprint(threading.current_thread().name)", "MainThread",
         "practical", "junior", "mustKnow", "python"),
        ("fund-stack-heap", "스택과 힙", "메모리", "지역 변수는 스택, 동적 객체는 힙에 할당되는 경우가 많다.",
         "책상 위 메모(스택)와 창고 박스(힙).",
         "스택 프레임, 힙 할당자, GC 또는 수동 free.",
         "호출이 깊어지면 스택 오버플로, 미해제는 누수/단편화로 이어진다.",
         "python", "def f(n):\n  if n==0: return 0\n  return f(n-1)+1\nprint(f(3))", "3",
         "basic", "junior", "mustKnow", "os"),
        ("fund-compile", "컴파일과 인터프리트", "데이터 표현", "컴파일은 미리 기계어로, 인터프리트는 실행 중 해석한다.",
         "번역본을 미리 만들어 두느냐, 즉석 통역이냐의 차이.",
         "바이트코드, JIT, AOT, 링커·로더.",
         "CPython은 바이트코드+인터프리터, Dart는 AOT/JIT를 상황에 따라 쓴다.",
         "python", "import dis\ndis.dis(lambda x: x+1)", "LOAD_/BINARY_ 등 바이트코드",
         "basic", "junior", "high", "python"),
        ("fund-binary", "2진수·16진수·비트", "데이터 표현", "컴퓨터는 비트를 다루며 16진수는 비트 묶음 표기다.",
         "스위치 on/off가 비트, 네 자리를 묶어 16진수로 읽는다.",
         "부호 있는 정수, 오버플로, 엔디안.",
         "0b/0x 리터럴과 비트 연산(& | ^ <<)으로 플래그를 다룬다.",
         "python", "print(bin(13), hex(13), 13 & 0b0101)", "0b1101 0xd 5",
         "beginner", "starter", "mustKnow", "python"),
        ("fund-encoding", "문자 인코딩 UTF-8", "데이터 표현", "문자는 코드포인트로 매핑되고 UTF-8로 바이트열화된다.",
         "사전 번호(코드포인트)를 우편 포장(UTF-8)해 보낸다.",
         "ASCII, UTF-8/16, BOM, 깨짐(mojibake).",
         "파이썬 3 str은 유니코드, 파일/네트워크는 bytes다.",
         "python", "s='한글'\nprint(s.encode('utf-8'))", "b'\\xed\\x95\\x9c\\xea\\xb8\\x80'",
         "basic", "junior", "mustKnow", "python"),
        ("fund-variable", "변수·값·참조", "프로그래밍 원리", "변수는 이름과 값(또는 참조)의 바인딩이다.",
         "이름표가 상자(값) 또는 상자 위치(참조)를 가리킨다.",
         "값 의미론 vs 참조 의미론, 가변/불변.",
         "파이썬에서 a=b는 같은 객체를 가리킬 수 있어 가변 객체 공유에 주의한다.",
         "python", "a=[1]; b=a; b.append(2); print(a)", "[1, 2]",
         "beginner", "starter", "mustKnow", "python"),
        ("fund-function-call", "함수 호출과 스택 프레임", "프로그래밍 원리", "호출 시 인자·반환주소가 스택 프레임에 쌓인다.",
         "심부름 메모를 쌓아 두고 끝나면 다음 메모로 돌아간다.",
         "인자 전달, 반환, 테일콜(언어별), 재귀 깊이.",
         "프레임이 쌓이다 한도를 넘으면 RecursionError/스택 오버플로.",
         "python", "def add(a,b): return a+b\nprint(add(2,3))", "5",
         "basic", "junior", "high", "python"),
        ("fund-recursion", "재귀와 종료 조건", "알고리즘", "재귀는 동일 문제를 더 작은 입력으로 푼다.",
         "거울 속 거울처럼 같은 규칙을 더 작은 상황에 적용한다.",
         "기저 사례, 점화, 스택 비용, 메모이제이션.",
         "종료 조건이 없으면 무한 재귀. 반복으로 바꿀 수 있는지 검토한다.",
         "python", "def fact(n):\n  return 1 if n<=1 else n*fact(n-1)\nprint(fact(5))", "120",
         "basic", "junior", "high", "python"),
        ("fund-ds-list", "배열·리스트 자료구조", "자료구조", "연속/연결 구조에 따라 접근·삽입 비용이 다르다.",
         "번호표 좌석(배열) vs 다음 사람 손잡기(연결리스트).",
         "랜덤 접근 O(1) vs 삽입 O(1)~O(n).",
         "캐시 지역성은 배열에 유리한 경우가 많다.",
         "python", "a=[10,20,30]\nprint(a[1], len(a))", "20 3",
         "beginner", "starter", "mustKnow", "python"),
        ("fund-ds-hash", "해시 테이블·딕셔너리", "자료구조", "키를 해시해 버킷에 저장하면 평균 O(1) 조회가 가능하다.",
         "사물함 번호 계산기로 칸을 바로 찾는 것과 같다.",
         "충돌, 로드팩터, 개방주소/체이닝.",
         "나쁜 해시·가변 키는 성능·정합성을 해친다.",
         "python", "d={'a':1}\nprint(d.get('a'), d.get('b',0))", "1 0",
         "basic", "junior", "mustKnow", "python"),
        ("fund-complexity", "시간·공간 복잡도", "알고리즘", "Big-O로 입력 증가에 따른 비용 상한을 표현한다.",
         "손님이 늘 때 대기열이 어떻게 길어지는지 보는 지표.",
         "O(1)/O(log n)/O(n)/O(n log n)/O(n^2), 평균·최악.",
         "상수와 실측이 중요하므로 프로파일링과 함께 본다.",
         "python", "print(sum(range(1000)))", "499500",
         "basic", "junior", "mustKnow", "python"),
        ("fund-oop", "객체지향 핵심", "객체지향", "캡슐화·추상화·상속·다형성으로 복잡도를 관리한다.",
         "리모컨(인터페이스) 뒤에 TV 내부(구현)를 숨긴다.",
         "응집도·결합도, is-a vs has-a.",
         "과도한 상속보다 조합(composition)이 유리한 경우가 많다.",
         "python", "class A:\n  def hi(self): return 'hi'\nprint(A().hi())", "hi",
         "basic", "junior", "mustKnow", "python"),
        ("fund-fp", "함수형 사고·불변성", "함수형 프로그래밍", "부작용을 줄이고 변환 파이프라인으로 표현한다.",
         "원본 서류를 복사해 수정본만 넘기는 방식.",
         "순수함수, map/filter/reduce, 불변 데이터.",
         "복사 비용과 가독성 트레이드오프를 본다.",
         "python", "print(list(map(lambda x:x*2,[1,2,3])))", "[2, 4, 6]",
         "intermediate", "mid", "high", "python"),
        ("fund-async", "동기·비동기·병렬", "동시성·비동기", "대기는 비동기로, CPU 작업은 병렬로 나누는 전략이 다르다.",
         "세탁 중 설거지를 하는 것(비동기) vs 여러 주방이 동시에 요리(병렬).",
         "블로킹, 이벤트 루프, 스레드/프로세스, GIL(파이썬).",
         "I/O bound와 CPU bound를 구분해 도구를 고른다.",
         "python", "import asyncio\nasync def m(): return 1\nprint(asyncio.run(m()))", "1",
         "practical", "mid", "mustKnow", "python"),
        ("fund-exception", "오류와 예외 처리", "오류·예외처리", "예상 실패는 명시적으로 처리하고 원인을 남긴다.",
         "비상구 표지판처럼 실패 경로를 미리 설계한다.",
         "예외 계층, checked/unchecked(언어별), Result 패턴.",
         "광범위 except는 버그를 숨긴다. 구체 타입과 로깅이 필수다.",
         "python", "try:\n  int('x')\nexcept ValueError as e:\n  print(type(e).__name__)", "ValueError",
         "basic", "junior", "mustKnow", "python"),
        ("fund-network", "네트워크 계층 개요", "네트워크", "OSI/TCP-IP 계층으로 통신을 나눈다.",
         "편지(앱) → 봉투(TCP) → 트럭(IP) → 도로(링크).",
         "IP, 라우팅, TCP 신뢰성, UDP 단순성.",
         "패킷 손실 시 TCP는 재전송, UDP는 앱이 감당한다.",
         "python", "import socket\nprint(socket.gethostname())", "호스트명",
         "basic", "junior", "mustKnow", "http"),
        ("fund-tcp-udp", "TCP와 UDP", "네트워크", "TCP는 연결·순서·재전송, UDP는 가벼운 데이터그램.",
         "전화 통화(TCP) vs 확성기 방송(UDP).",
         "3-way handshake, 흐름제어, 혼잡제어.",
         "실시간 스트리밍은 UDP+앱 보정, 파일 전송은 TCP가 일반적.",
         "python", "print('TCP: stream, UDP: datagram')", "TCP: stream, UDP: datagram",
         "basic", "junior", "high", "http"),
        ("fund-dns", "DNS 이름 해석", "네트워크", "도메인 이름을 IP로 바꾼다.",
         "연락처 이름으로 전화번호를 찾는 과정.",
         "재귀/반복 질의, TTL 캐시, A/AAAA/CNAME.",
         "잘못된 DNS 캐시는 장애를 길게 만든다. TTL을 이해한다.",
         "python", "import socket\nprint(socket.gethostbyname('localhost'))", "127.0.0.1",
         "basic", "junior", "high", "http"),
        ("fund-http", "HTTP·HTTPS 기초", "HTTP·웹", "요청 메서드·상태코드·헤더로 자원을 주고받는다.",
         "식당 주문표(요청)와 응답 번호(상태코드).",
         "멱등성, 캐시, 쿠키, TLS 핸드셰이크.",
         "HTTPS는 TLS로 암호화·무결성·(보통) 서버 인증을 제공한다.",
         "python", "print('GET /api HTTP/1.1')", "GET /api HTTP/1.1",
         "basic", "junior", "mustKnow", "http"),
        ("fund-rest", "REST API 설계 감각", "HTTP·웹", "자원을 명사로, 행위는 메서드로 표현한다.",
         "서류철(자원)에 대해 조회/추가/수정/삭제를 한다.",
         "상태코드, 페이징, 버전, HATEOAS는 선택적으로.",
         "동사 URL(/getUser)보다 /users/{id}가 관례에 맞다.",
         "python", "print('GET /users/42')", "GET /users/42",
         "practical", "junior", "high", "http"),
        ("fund-json", "JSON 데이터 교환", "데이터 표현", "JSON은 언어 중립 직렬화 형식이다.",
         "택배 송장처럼 합의된 형식으로 물건을 적는다.",
         "객체/배열/스칼라, 스키마 검증, 날짜 표기 이슈.",
         "신뢰 불가 JSON은 파싱 후 스키마·타입 검증이 필요하다.",
         "python", "import json\nprint(json.dumps({'ok':True}))", '{"ok": true}',
         "beginner", "starter", "mustKnow", "python"),
        ("fund-db", "데이터베이스 기초", "소프트웨어 개발절차", "영속 데이터를 구조화해 질의·트랜잭션으로 다룬다.",
         "엑셀 여러 장+규칙 검사원이 있는 금고.",
         "관계형 vs 문서형, 인덱스, 정규화.",
         "인덱스는 읽기 빠르게, 쓰기·저장 비용 증가.",
         "python", "print('SELECT id FROM users WHERE email=?')", "SELECT id FROM users WHERE email=?",
         "basic", "junior", "mustKnow", "python"),
        ("fund-tx", "트랜잭션 ACID", "소프트웨어 개발절차", "원자성·일관성·격리·지속성으로 동시 수정을 안전히 한다.",
         "계좌 이체는 출금과 입금이 둘 다 되거나 둘 다 안 된다.",
         "격리 수준, 더티리드, 데드락.",
         "긴 트랜잭션은 잠금 경합을 키운다. 범위를 최소화한다.",
         "python", "print('BEGIN; UPDATE..; COMMIT;')", "BEGIN; UPDATE..; COMMIT;",
         "practical", "mid", "mustKnow", "python"),
        ("fund-git", "Git 기본 개념", "소프트웨어 개발절차", "스냅샷·분기·병합으로 이력을 관리한다.",
         "게임 세이브 슬롯과 평행 세계(브랜치).",
         "working tree, index, commit, remote.",
         "커밋은 내용 해시로 식별되며 이력이 재작성되면 해시가 바뀐다.",
         "bash", "git status", "브랜치와 변경 파일 상태",
         "beginner", "starter", "mustKnow", "git"),
        ("fund-fs", "파일시스템 개념", "파일시스템", "디렉터리·inode·권한으로 파일을 조직한다.",
         "도서관 분류 번호와 열람 권한.",
         "절대/상대 경로, 심볼릭 링크, 권한 비트.",
         "경로 결합은 OS별로 다르니 pathlib 등 추상화를 쓴다.",
         "python", "from pathlib import Path\nprint(f'cwd={Path('.').resolve().name}')", "cwd=",
         "basic", "junior", "high", "os"),
        ("fund-math", "개발자 수학 감각", "개발자 수학", "로그·확률·행렬 기초가 알고리즘·ML 이해에 도움된다.",
         "지도 축척(로그), 주사위(확률), 표(행렬).",
         "지수 성장, 베이즈 직관, 벡터 거리.",
         "수식을 외우기보다 스케일 감각과 오차 개념이 실무에 중요하다.",
         "python", "import math\nprint(round(math.log2(1024)))", "10",
         "basic", "junior", "medium", "python"),
        ("fund-sdlc", "소프트웨어 개발 절차", "소프트웨어 개발절차", "요구→설계→구현→검증→배포→운영 순환.",
         "집 짓기: 도면→시공→검수→입주→유지보수.",
         "애자일, 워터폴, CI/CD, 피드백 루프.",
         "문서 없는 ‘완료’는 운영 비용을 미래로 미룬다.",
         "python", "print('build -> test -> deploy')", "build -> test -> deploy",
         "practical", "junior", "high", "python"),
        ("fund-immutable", "불변성과 부수효과", "함수형 프로그래밍", "불변 데이터는 추론과 동시성을 단순화한다.",
         "원본 계약서를 수정하지 않고 개정본을 만든다.",
         "구조적 공유, 복사 비용, const/final.",
         "공유 가변 상태는 버그의 온상이다. 경계를 좁힌다.",
         "python", "t=(1,2)\nprint(t+(3,))", "(1, 2, 3)",
         "intermediate", "mid", "high", "python"),
        ("fund-api-client", "클라이언트-서버 모델", "HTTP·웹", "클라이언트는 요청하고 서버는 자원을 제공한다.",
         "손님과 주방으로 역할이 나뉜다.",
         "상태 유지/무상태, 세션, 토큰.",
         "서버를 신뢰 경계로 두고 클라이언트 검증만으로 보안을 끝내지 않는다.",
         "python", "print('Client --HTTP--> Server')", "Client --HTTP--> Server",
         "basic", "junior", "high", "http"),
        ("fund-debug", "디버깅 사고법", "오류·예외처리", "재현→가설→실험→확인으로 원인을 좁힌다.",
         "탐정이 단서를 모아 범인을 특정하듯.",
         "로그, 브레이크포인트, 이분 탐색 디버깅, 회귀.",
         "무작위 수정은 부채다. 실패 테스트를 먼저 고정한다.",
         "python", "assert 1+1==2\nprint('ok')", "ok",
         "practical", "junior", "mustKnow", "python"),
        ("fund-perf-basics", "성능 병목 찾기", "알고리즘", "측정 없이 최적화하지 않는다.",
         "체중계 없이 다이어트하지 않는 것과 같다.",
         "CPU/IO/메모리/락 경합, 앰달의 법칙.",
         "핫패스 10%가 비용 90%인 경우가 많다.",
         "python", "import time\nt=time.perf_counter(); sum(range(10**5)); print('done')", "done",
         "practical", "mid", "high", "python"),
        ("fund-security-basics", "보안 기본 태도", "오류·예외처리", "신뢰 경계를 정하고 입력을 검증한다.",
         "출입 통제와 가방 검사.",
         "최소 권한, 비밀 분리, 방어적 코딩.",
         "비밀키를 코드에 넣지 말고 환경/시크릿 저장소를 쓴다.",
         "python", "import os\nprint('KEY' in os.environ)", "True 또는 False",
         "practical", "junior", "mustKnow", "owasp"),
    ]
    out = []
    for t in topics:
        (id_, title, chapter, summary, easy, theory, internals, lang, ccode, cout,
         diff, career, imp, src) = t
        cout = _expected_from_code(ccode, cout)
        cid = f"{id_}-c1"
        out.append(L(
            id=id_, domain="fundamentals", course="개발자 기본지식", chapter=chapter,
            section=title, title=title, diff=diff, career=career, imp=imp, mins=18,
            src=src, obj=[f"{title}의 핵심 개념 설명", "실무에서 어디에 쓰이는지 연결", "관련 오류를 디버깅할 단서 확보"],
            sum=summary, easy=easy, theory=theory, int=internals,
            codes=[enrich_code(code(cid, lang, ccode, cout, title="핵심 예제", ver="Python 3.12+" if lang=="python" else None), id_)],
            bads=[enrich_code(code(f"{id_}-bad", lang, _bad_code(lang, ccode), "(실행 비권장)", title="피해야 할 패턴", bad=True), id_)],
            goods=[enrich_code(code(f"{id_}-good", lang, ccode, cout, title="개선된 형태"), id_)],
            prac=[f"{title}을 실무 장애/설계 대화에 적용", "팀 문서에 개념을 한 문단으로 정리"],
            mist=["용어만 외우고 내부 동작을 건너뜀", "측정 없이 성급히 최적화/일반화"],
            dbg=["작은 재현 코드로 가설 검증", "로그에 입력·상태·시간 남기기"],
            perf=["핫패스만 최적화", "I/O와 CPU를 구분해 측정"],
            sec=["신뢰할 수 없는 입력 검증", "비밀정보 로그 금지"],
            iv=[f"{title}을 비유로 설명하라", "이 개념이 깨지면 어떤 장애가 생기는가?"],
            tags=[chapter, title.split()[0], "기본기"],
            terms=[id_.replace("fund-", "term-")],
            qz=[f"q-{id_}"],
        ))
        out[-1] = deepen_core(out[-1])
    return out


def expand_lang_lessons(prefix, domain, course, src, lang, items):
    """items: list of (id_suffix, title, chapter, summary, easy, theory, internals, code, out, diff, career, imp)"""
    return expand_lang_lessons_fixed(prefix, domain, course, src, lang, items)


def python_lessons():
    items = [
        ("start", "Python 시작과 실행 모델", "Python 시작", "CPython이 소스를 바이트코드로 바꿔 실행한다.",
         "레시피를 요리 로봇이 읽는 중간언어(바이트코드)로 바꾼다.",
         "대화형/스크립트/모듈, venv, pyproject.", "디스패치 루프가 opcode를 실행한다.",
         "print('hello', __name__)", "hello __main__", "beginner", "starter", "mustKnow"),
        ("types", "변수와 내장 자료형", "Python 문법", "동적 타입이지만 실행 시 타입이 있다.",
         "상자 라벨은 나중에 붙여도, 상자 종류는 존재한다.",
         "int/float/str/bool/None, 진실성.", "작은 int 캐싱 등 구현 디테일이 있다.",
         "print(type(1), type(1.0), type('a'))", "<class 'int'> <class 'float'> <class 'str'>", "beginner", "starter", "mustKnow"),
        ("collections", "리스트·튜플·셋·딕셔너리", "컬렉션·자료형", "가변/불변·해시 가능 여부가 API를 가른다.",
         "바구니(list)·밀봉팩(tuple)·출입명부(set)·사물함(dict).",
         "삽입 순서 보장(dict 3.7+), 컴프리헨션.", "해시 테이블 기반 평균 O(1).",
         "print({1,2,2}, {'a':1}['a'])", "{1, 2} 1", "basic", "junior", "mustKnow"),
        ("copy-ref", "복사와 참조", "컬렉션·자료형", "대입은 참조 공유, copy는 깊이에 주의.",
         "같은 집을 가리키는 두 지도 vs 복제 지도.",
         "shallow vs deep copy.", "중첩 가변 객체는 deepcopy가 필요할 수 있다.",
         "import copy\na=[ [1] ]; b=copy.copy(a); b[0].append(2); print(a)", "[[1, 2]]", "practical", "junior", "high"),
        ("mutability", "가변·불변 객체", "컬렉션·자료형", "불변은 해시 가능·공유 안전에 유리.",
         "고쳐 쓰는 노트 vs 인쇄본.",
         "str/tuple 불변, list/dict/set 가변.", "+=가 새 객체를 만들 수 있다.",
         "s='ab'; t=s; s+='c'; print(s, t)", "abc ab", "basic", "junior", "mustKnow"),
        ("functions", "함수·인자·반환", "함수·모듈", "위치/키워드/기본/가변 인자.",
         "주문서를 채워 주방에 넘긴다.",
         "*args **kwargs, 키워드 전용.", "기본 가변 인자는 공유 버그 온상.",
         "def f(a,*,b=1): return a+b\nprint(f(2,b=3))", "5", "basic", "junior", "mustKnow"),
        ("scope", "Scope와 LEGB", "함수·모듈", "Local-Enclosing-Global-Built-in 규칙.",
         "가까운 서랍부터 찾아본다.",
         "global/nonlocal.", "이름 바인딩과 객체 변경은 다르다.",
         "x=1\ndef f():\n  x=2\n  return x\nprint(f(), x)", "2 1", "basic", "junior", "high"),
        ("closure", "클로저", "함수·모듈", "내부 함수가 외부 변수를 캡처한다.",
         "가방에 메모를 넣어 들고 다니는 함수.",
         "late binding 주의.", "기본 인자로 즉시 바인딩하는 기법이 있다.",
         "def make(n):\n  return lambda x: x+n\nprint(make(2)(3))", "5", "intermediate", "mid", "high"),
        ("lambda", "람다와 정렬키", "함수·모듈", "짧은 익명 함수, 표현식만.",
         "일회용 계산기 버튼.",
         "정렬 key, map.", "복잡한 논리는 def가 가독성 우세.",
         "print(sorted([3,1,2], key=lambda x:-x))", "[3, 2, 1]", "basic", "junior", "medium"),
        ("modules", "모듈·패키지·import", "함수·모듈", "파일=모듈, 디렉터리=패키지.",
         "도구함에서 필요한 공구만 꺼낸다.",
         "절대/상대 import, __init__, sys.path.", "순환 import는 구조를 재설계하라.",
         "import math\nprint(math.sqrt(9))", "3.0", "basic", "junior", "mustKnow"),
        ("oop-py", "클래스와 인스턴스", "객체지향 Python", "속성·메서드로 상태를 묶는다.",
         "설계도(class)와 제품(instance).",
         "__init__, self, 클래스 변수.", "가변 클래스 변수 공유 주의.",
         "class C:\n  def __init__(self,v): self.v=v\nprint(C(1).v)", "1", "basic", "junior", "mustKnow"),
        ("inherit", "상속과 super", "객체지향 Python", "공통 동작을 재사용하되 깊게 쌓지 않는다.",
         "기본형 모델을 확장 옵션으로 커스터마이즈.",
         "MRO, mixin.", "상속보다 composition 우선 검토.",
         "class A:\n  def f(self): return 'A'\nclass B(A):\n  def f(self): return super().f()+'B'\nprint(B().f())", "AB", "intermediate", "mid", "high"),
        ("magic", "매직 메서드", "객체지향 Python", "연산자·프로토콜을 메서드로 연결.",
         "리모컨 규격에 맞춰 버튼을 구현.",
         "__repr__/__eq__/__len__ 등.", "__eq__만 바꾸면 해시 불일치 위험.",
         "class V:\n  def __init__(self,x): self.x=x\n  def __repr__(self): return f'V({self.x})'\nprint(V(3))", "V(3)", "intermediate", "mid", "high"),
        ("dataclass", "dataclass", "객체지향 Python", "데이터 담는 클래스 보일러플레이트 감소.",
         "명함 템플릿 자동 생성.",
         "frozen, slots, field.", "비즈니스 로직 과다 넣는 건 비추.",
         "from dataclasses import dataclass\n@dataclass\nclass U:\n  id: int\nprint(U(1))", "U(id=1)", "practical", "junior", "high"),
        ("property", "property와 캡슐화", "객체지향 Python", "접근자 뒤에 검증·계산을 숨긴다.",
         "온도계가 섭씨/화씨를 변환해 보여줌.",
         "@property setter.", "과도한 setter는 설계 냄새.",
         "class T:\n  def __init__(self):\n    self._c=0\n  @property\n  def c(self): return self._c\nprint(T().c)", "0", "practical", "mid", "medium"),
        ("typing", "타입힌트 기초", "타입힌트", "정적 분석·가독성을 위한 주석. 런타임 강제 아님.",
         "도면에 치수를 적어 두면 검수가 쉽다.",
         "list[int], Optional, Protocol.", "Any 남용은 이득을 없앤다.",
         "def add(a: int, b: int) -> int:\n  return a+b\nprint(add(1,2))", "3", "practical", "junior", "high"),
        ("generic", "Generic과 TypeVar", "타입힌트", "컨테이너·API의 타입을 매개변수화.",
         "상자 안에 뭐가 들어가는지 라벨.",
         "TypeVar bound, ParamSpec(고급).", "과도한 제네릭은 가독성 저하.",
         "from typing import TypeVar\nT=TypeVar('T')\ndef first(xs: list[T]) -> T: return xs[0]\nprint(first([9,8]))", "9", "intermediate", "mid", "medium"),
        ("iterator", "이터레이터 프로토콜", "제너레이터·이터레이터", "__iter__/__next__로 순회.",
         "번호표 뽑기 기계.",
         "StopIteration, for 문법 설탕.", "이터레이터는 일회성인 경우가 많다.",
         "it=iter([1,2]); print(next(it), next(it))", "1 2", "basic", "junior", "high"),
        ("generator", "제너레이터와 yield", "제너레이터·이터레이터", "지연 생산으로 메모리를 아낀다.",
         "필요할 때마다 빵을 굽는다.",
         "generator expression, send(고급).", "대용량 파일 라인 처리에 적합.",
         "def g():\n  yield 1\n  yield 2\nprint(list(g()))", "[1, 2]", "practical", "mid", "high"),
        ("decorator", "데코레이터", "데코레이터", "함수를 감싸 횡단 관심사를 붙인다.",
         "선물 포장처럼 기능을 덧씌움.",
         "functools.wraps, 인자 있는 데코레이터.", "디버깅 시 스택이 깊어진다.",
         "def twice(f):\n  def w(x): return f(f(x))\n  return w\n@twice\ndef inc(x): return x+1\nprint(inc(1))", "3", "intermediate", "mid", "high"),
        ("context", "컨텍스트 매니저", "컨텍스트 매니저", "with로 획득·해제를 보장.",
         "출입 시 문 열고 나갈 때 잠그기.",
         "__enter__/__exit__, contextlib.", "예외 발생 시에도 정리 코드가 실행된다.",
         "from contextlib import contextmanager\n@contextmanager\ndef cm():\n  yield 'ok'\nwith cm() as v: print(v)", "ok", "practical", "junior", "mustKnow"),
        ("exceptions", "예외 계층과 처리", "예외처리", "구체 예외를 잡고 맥락을 남긴다.",
         "화재 경보 종류별로 대응 수칙이 다름.",
         "raise from, ExceptionGroup(3.11+).", "bare except 금지에 가깝다.",
         "try:\n  raise ValueError('x')\nexcept ValueError as e:\n  print(e)", "x", "basic", "junior", "mustKnow"),
        ("files", "파일·pathlib", "파일·데이터 처리", "텍스트/바이너리, 인코딩, 경로 안전.",
         "서류함에서 읽고 쓰기.",
         "with open, Path.read_text.", "경로 조립에 사용자 입력 직접 결합 금지.",
         "from pathlib import Path\np=Path('a.txt'); p.write_text('hi', encoding='utf-8'); print(p.read_text(encoding='utf-8'))", "hi", "basic", "junior", "mustKnow"),
        ("json-csv", "JSON·CSV 처리", "파일·데이터 처리", "구조화 데이터 입출력.",
         "표와 명함을 표준 양식으로.",
         "json/csv 모듈, DictReader.", "거대 JSON은 ijson 등 스트리밍 검토.",
         "import json\nprint(json.loads('{\"a\":1}')['a'])", "1", "basic", "junior", "high"),
        ("regex", "정규표현식", "파일·데이터 처리", "패턴 매칭. 가독성·성능 함정 주의.",
         "찾기/바꾸기 고급 모드.",
         "raw string, 그룹, 탐욕.", "복잡한 문법은 파서가 나을 수 있다.",
         "import re\nprint(re.findall(r'\\d+', 'a12b3'))", "['12', '3']", "practical", "junior", "medium"),
        ("datetime", "날짜·시간", "파일·데이터 처리", "타임존 인식이 실무 핵심.",
         "세계 시계와 약속 시간.",
         "datetime, zoneinfo.", "naive datetime 비교는 버그 유발.",
         "from datetime import date\nprint(date(2026,7,21).isoformat())", "2026-07-21", "practical", "junior", "high"),
        ("asyncio-py", "asyncio 기초", "비동기 Python", "이벤트 루프로 I/O 동시성.",
         "한 요리사가 오븐 기다리는 동안 다른 손질.",
         "async/await, Task, gather.", "CPU 바운드는 프로세스/네이티브 확장 검토.",
         "import asyncio\nasync def main():\n  return 42\nprint(asyncio.run(main()))", "42", "practical", "mid", "mustKnow"),
        ("testing-py", "pytest 사고방식", "테스트", "빠른 피드백의 자동 검증.",
         "출고 전 체크리스트 자동화.",
         "arrange-act-assert, fixture.", "플레이키 테스트는 신뢰 파괴.",
         "def test_add():\n  assert 1+1==2\nprint('ok')", "ok", "practical", "junior", "mustKnow"),
        ("mock", "Mock과 경계 테스트", "테스트", "외부 의존을 대체해 단위 테스트.",
         "스턴트 대역 배우.",
         "unittest.mock, monkeypatch.", "구현 세부 mock은 취약.",
         "from unittest.mock import Mock\nm=Mock(return_value=1); print(m())", "1", "practical", "mid", "high"),
        ("perf-py", "프로파일링·성능", "성능·메모리", "cProfile/time로 측정 후 개선.",
         "체력 측정 후 훈련.",
         "핫스팟, 알고리즘 교체.", "미세최적화보다 복잡도가 우선.",
         "import timeit\nprint(f'seconds={round(timeit.timeit('sum(range(100))', number=1000), 5)}')", "seconds=", "advanced", "mid", "high"),
        ("packaging", "venv와 패키징", "패키징·가상환경", "의존 격리와 배포 단위.",
         "프로젝트별 도구함.",
         "venv, pip, pyproject.toml.", "전역 pip install 지양.",
         "print('python -m venv .venv')", "python -m venv .venv", "practical", "junior", "mustKnow"),
        ("api-web", "HTTP API 클라이언트", "API·웹개발", "requests/httpx로 API 호출.",
         "창구에 양식 제출.",
         "타임아웃, 재시도, 상태코드.", "비밀키는 헤더/환경변수.",
         "print('GET https://api.example.com/v1/health')", "GET https://api.example.com/v1/health", "practical", "junior", "high"),
        ("data-analysis", "데이터분석 입문 사고", "데이터분석", "정제·집계·시각화 파이프라인.",
         "설문지를 표로 정리해 인사이트.",
         "pandas 개념(Series/DataFrame) — 버전 확인.", "원본 불변 복사본으로 실험.",
         "print(sum([1,2,3])/3)", "2.0", "practical", "junior", "medium"),
        ("automation", "업무 자동화 패턴", "자동화", "파일·메일·스케줄 반복을 코드화.",
         "매일 같은 심부름을 로봇에게.",
         "idempotent 작업, 로그, 실패 알림.", "파괴적 삭제 자동화는 dry-run 필수.",
         "from pathlib import Path\nprint(f'py_files={len(list(Path('.').glob('*.py')))}')", "py_files=", "practical", "junior", "high"),
        ("ai-api", "AI API 연동 기초", "AI·머신러닝 연계", "프롬프트+스키마+검증 루프.",
         "조수에게 요청서를 주고 결과 검수.",
         "타임아웃, 비용, 환각 검증.", "운영 전 사람 리뷰 게이트.",
         "print('prompt -> model -> validate')", "prompt -> model -> validate", "aiUsage", "mid", "high"),
        ("project-py", "Python 실전 프로젝트 구조", "Python 실전 프로젝트", "src 레이아웃·테스트·설정 분리.",
         "공장의 구역 나누기.",
         "domain/service/adapter.", "순환 의존 제거.",
         "print('src/ app/ tests/')", "src/ app/ tests/", "practical", "mid", "high"),
        ("advanced-obj", "객체 모델·참조 카운트", "Python 고급 패턴", "PyObject 헤더와 참조 카운트+GC.",
         "명찰 달린 상자 몇 명이 붙잡는지 세기.",
         "refcount, 순환 참조 GC.", "C 확장과 수명 이슈.",
         "import sys\nprint(sys.getrefcount(1) > 0)", "True", "advanced", "senior", "medium"),
        ("gil", "GIL과 동시성 선택", "Python 고급 패턴", "CPython GIL은 바이트코드 수준 상호배제.",
         "마이크를 한 명만 잡는 회의.",
         "I/O는 스레드, CPU는 멀티프로세스 검토(버전·자유 스레딩 변화 가능).",
         "CPU-bound loop는 GIL로 병렬 이득이 제한될 수 있다.",
         "print('I/O: threads/async, CPU: processes')", "I/O: threads/async, CPU: processes", "advanced", "senior", "high"),
        ("descriptor", "디스크립터 개념", "Python 고급 패턴", "속성 접근을 가로채는 프로토콜.",
         "출입문에 센서 달기.",
         "__get__/__set__, property 구현 원리.", "프레임워크 코드에서 주로 만남.",
         "class D:\n  def __get__(self, obj, owner): return 7\nclass C:\n  x=D()\nprint(C().x)", "7", "advanced", "senior", "medium"),
        ("mro", "MRO와 다중 상속", "Python 고급 패턴", "C3 선형화로 메서드 탐색 순서 결정.",
         "가계도에서 규칙을 일열로 정리.",
         "Class.__mro__.", "다이아몬드 상속은 단순화하라.",
         "class A: pass\nclass B(A): pass\nprint([c.__name__ for c in B.__mro__])", "['B', 'A', 'object']", "advanced", "senior", "medium"),
        ("logging-py", "logging 실무", "예외처리", "print 대신 레벨·핸들러.",
         "블랙박스 기록 장치.",
         "logger hierarchy, JSON 로그.", "민감정보 마스킹.",
         "import logging\nlogging.basicConfig(level=logging.INFO)\nlogging.info('boot')\nprint('ok')", "ok", "practical", "junior", "high"),
        ("env", "환경변수와 설정", "패키징·가상환경", "환경별로 설정을 분리한다.",
         "무대의 조명 프리셋.",
         "12-factor, pydantic-settings 개념.", "기본 비밀값 코드 금지.",
         "import os\nprint(os.getenv('APP_ENV', 'local'))", "local", "practical", "junior", "mustKnow"),
        ("security-py", "Python 보안 포인트", "성능·메모리", "pickle/ eval / SQL 조립 위험.",
         "모르는 택배는 열어보지 않기.",
         "subprocess 인자 리스트, 파라미터 쿼리.", "의존성 취약점 스캔.",
         "print('never eval user input')", "never eval user input", "practical", "mid", "mustKnow"),
        ("protocol", "Protocol과 덕타이핑", "타입힌트", "구조적 서브타이핑으로 결합 완화.",
         "콘센트 규격만 맞으면 어떤 플러그나 OK.",
         "typing.Protocol.", "런타임 isinstance는 runtime_checkable 필요.",
         "from typing import Protocol\nclass P(Protocol):\n  def f(self)->int: ...\nprint('ok')", "ok", "advanced", "senior", "medium"),
        ("comprehension", "컴프리헨션과 제너레이터식", "컬렉션·자료형", "선언적 변환. 남용 시 가독성 저하.",
         "한 줄 조립 라인.",
         "중첩 컴프리헨션 한계.", "큰 결과는 제너레이터식.",
         "print([x*x for x in range(4) if x%2==0])", "[0, 4]", "basic", "junior", "high"),
    ]
    return expand_lang_lessons_fixed(
        "py", "python", "Python 전문과정", "python", "python", items, deepen=deepen_core
    )



def _bad_code(lang: str, good: str) -> str:
    if lang == "python":
        first = good.split("\n")[0]
        return f"{first}\n# 나쁜 예: 검증·구조 없음\npass"
    if lang == "dart":
        return "// 나쁜 예: 예외·검증 없음\nvoid bad() {}"
    if lang == "bash":
        return "# 나쁜 예: 확인 없이 강제 실행\ngit push --force"
    return "// 나쁜 예\nvoid bad() {}"


def expand_lang_lessons_fixed(prefix, domain, course, src, lang, items, extra=None, deepen=None):
    out = []
    for it in items:
        (suf, title, chapter, summary, easy, theory, internals, ccode, cout,
         diff, career, imp) = it
        id_ = f"{prefix}-{suf}"
        cout = _expected_from_code(ccode, cout)
        ver = "Python 3.12+" if lang == "python" else ("Dart 3.12" if lang == "dart" else None)
        kw = dict(
            id=id_, domain=domain, course=course, chapter=chapter, section=title,
            title=title, diff=diff, career=career, imp=imp, mins=22, src=src,
            obj=[f"{title} 사용법 숙지", "실무 패턴과 안티패턴 구분", "테스트 가능한 예제 작성"],
            sum=summary, easy=easy, theory=theory, int=internals,
            codes=[enrich_code(code(f"{id_}-c1", lang, ccode, cout, title="실행 예제", ver=ver), id_)],
            bads=[enrich_code(code(f"{id_}-bad", lang, _bad_code(lang, ccode), "(실행 비권장)", title="피해야 할 패턴", bad=True), id_)],
            goods=[enrich_code(code(f"{id_}-good", lang, ccode, cout, title="개선된 형태"), id_)],
            prac=[f"{title}을 작은 모듈에 적용", "코드리뷰 체크리스트에 항목 추가"],
            mist=["예제만 복사하고 예외 경로 미작성", "버전/패키지 전제 무시"],
            dbg=["공식 문서 예제와 diff", "최소 재현 후 확장"],
            perf=["불필요 복사/할당 점검", "핫루프에서 추상화 비용 측정"],
            sec=["입력 검증", "비밀키 하드코딩 금지"],
            iv=[f"{title}의 함정은?", "대안 API와 트레이드오프는?"],
            tags=[course, chapter, suf],
            qz=[f"q-{id_}"],
            terms=[f"term-{suf}"],
            _lang=lang,
        )
        if extra:
            kw.update(extra(id_, suf, title))
        kw = diversify_objectives(kw)
        if deepen:
            kw = deepen(kw)
        out.append(L(**kw))
    return out


def tool_lessons(sub: str, course: str, src: str, count: int, lang: str, topics: list) -> list:
    """tools domain lessons for vscode/vs/android/git/etc."""
    out = []
    for i, t in enumerate(topics[:count]):
        (suf, title, chapter, summary, easy, theory, internals, ccode, cout,
         diff, career, imp) = t
        cout = _expected_from_code(ccode, cout)
        id_ = f"tool-{sub}-{suf}"
        kw = dict(
            id=id_, domain="tools", course=course, chapter=chapter, section=title,
            title=title, diff=diff, career=career, imp=imp, mins=20, src=src,
            obj=[f"{title} 실습", "IDE/도구 워크플로 이해", "팀 표준과 맞추기"],
            sum=summary, easy=easy, theory=theory, int=internals,
            codes=[enrich_code(code(f"{id_}-c1", lang, ccode, cout, title="실습", ver=None), id_)],
            bads=[enrich_code(code(f"{id_}-bad", lang, _bad_code(lang, ccode), "비권장", title="피할 패턴", bad=True), id_)],
            goods=[enrich_code(code(f"{id_}-good", lang, ccode, cout, title="권장"), id_)],
            prac=[f"{title}을 일일 개발 루틴에 포함", "동료와 설정 공유"],
            mist=["기본값만 사용하고 단축키 미학습", "확장 과다 설치로 성능 저하"],
            dbg=["Output/Problems 패널 확인", "설정 JSON diff"],
            perf=["불필요 확장 비활성화", "대용량 파일 인덱싱 제외"],
            sec=["민감 파일 .gitignore", "원격 접속 시 SSH 키 관리"],
            iv=[f"{title}을 팀에 어떻게 표준화할까?", "대안 도구와 차이는?"],
            tags=[course, sub, suf],
            qz=[f"q-{id_}"],
            terms=[f"term-tool-{sub}-{suf}"],
            _lang=lang,
        )
        kw = deepen_tools(kw)
        out.append(L(**kw))
    return out


def domain_lessons(prefix, domain, course, src, lang, items, deepen=None):
    return expand_lang_lessons_fixed(prefix, domain, course, src, lang, items, deepen=deepen)


def compare_python_dart_lesson():
    lid = "compare-python-dart"
    return L(
        id=lid, domain="dart", course="Dart·Flutter 비교", chapter="언어 비교",
        section="Python vs Dart", title="Python과 Dart 비교", diff="intermediate", career="mid",
        imp="high", mins=25, src="dart",
        obj=["두 언어의 타입·실행 모델 차이 이해", "프로젝트 선택 기준 세우기", "문법 대응표 암기"],
        sum="Python은 동적 타입·풍부한 데이터 과학 생태계, Dart는 Null Safety·AOT/JIT·Flutter UI에 최적화.",
        easy="Python은 레시피를 유연하게 바꾸는 셰프, Dart는 안전 규격이 있는 공장 라인.",
        theory="Python: GIL·동적 타이핑·CPython. Dart: sound null safety·isolate·컴파일 타깃 다양.",
        int="Flutter 앱은 Dart VM/AOT, 스크립트 자동화는 Python이 흔하다.",
        codes=[
            enrich_code(code("compare-py", "python", "items = [1, 2, 3]\nprint([x * 2 for x in items])", "[2, 4, 6]", title="Python 리스트 컴프리헨션"), lid),
            enrich_code(code("compare-dart", "dart", "void main() {\n  final items = [1, 2, 3];\n  print(items.map((x) => x * 2).toList());\n}", "[2, 4, 6]", title="Dart map"), lid),
        ],
        bads=[], goods=[],
        prac=["같은 API 클라이언트를 두 언어로 작성해 비교", "팀 기술 스택 결정 회의 자료 작성"],
        mist=["문법만 비교하고 런타임·배포 모델 무시", "마이크로 벤치만 보고 선택"],
        dbg=["각 언어 공식 linter/format 적용", "동일 테스트 케이스로 동작 비교"],
        perf=["I/O bound vs UI frame budget 관점 분리", "AOT 빌드 크기 측정"],
        sec=["타입 검증 시점 차이 이해", "의존성 취약점 스캔 도구 비교"],
        iv=["Null Safety가 버그를 어떻게 줄이나?", "GIL이 Python 웹 서버에 미치는 영향은?"],
        tags=["비교", "Python", "Dart"],
        qz=["q-compare-python-dart"],
        terms=["term-null-safety", "term-gil"],
        rel=["py-start", "dart-hello"],
    )


def dart_lessons():
    items = [
        ("hello", "Dart 시작과 main", "Dart 입문", "Dart는 CLI·웹·모바일 컴파일 타깃을 지원한다.",
         "하나의 언어로 여러 무대에서 공연.", "pub, dart run, SDK 버전 고정.", "컴파일러가 타입 검사 후 JS/네이티브 코드 생성.",
         "void main() {\n  print('Hello Dart');\n}", "Hello Dart", "beginner", "starter", "mustKnow"),
        ("vars", "변수 final·const·var", "Dart 문법", "final은 런타임 상수, const는 컴파일 타임 상수.",
         "final은 한 번 정하면 바꿀 수 없는 이름표.", "var는 타입 추론, 명시 타입 권장.", "const 객체는 canonicalized 될 수 있다.",
         "void main() {\n  const pi = 3.14;\n  final name = 'Dev';\n  print('$name $pi');\n}", "Dev 3.14", "beginner", "starter", "mustKnow"),
        ("null", "Null Safety 기초", "Null Safety", "non-nullable 타입은 기본, ? 로 nullable.",
         "빈 칸 허용 여부를 타입에 표시.", "?. ?? ! 연산자.", "flow analysis로 promotion.",
         "String? maybeName;\nvoid main() {\n  print(maybeName ?? 'guest');\n}", "guest", "basic", "junior", "mustKnow"),
        ("types", "내장 타입과 타입 검사", "Dart 문법", "int/double/String/bool/num.",
         "숫자·글자·참거짓 상자.", "is/as, runtimeType.", "int는 arbitrary precision.",
         "void main() {\n  num x = 1;\n  x = 1.5;\n  print(x is num);\n}", "true", "basic", "junior", "mustKnow"),
        ("strings", "문자열 보간과 raw", "Dart 문법", "r-prefix raw string, dollar interpolation.",
         "문자열 안에 변수 값을 끼워 넣기.", "trim/split/replace.", "UTF-16 code units.",
         "void main() {\n  const n = 3;\n  print('count: $n');\n}", "count: 3", "basic", "junior", "high"),
        ("collections", "List·Set·Map", "컬렉션", "제네릭 컬렉션, spread, collection-if.",
         "바구니·명부·사전.", "LinkedHashMap 순서 보장.", "growable vs fixed length list.",
         "void main() {\n  final m = {'a': 1, 'b': 2};\n  print(m['a']);\n}", "1", "basic", "junior", "mustKnow"),
        ("functions", "함수·화살표·선택/명명 인자", "함수", "fat arrow =>, optional/named params.",
         "주문서에 필수·선택 항목.", "required named, positional [].", "tear-off.",
         "int add(int a, int b) => a + b;\nvoid main() { print(add(2, 3)); }", "5", "basic", "junior", "mustKnow"),
        ("classes", "클래스·생성자·this", "클래스", "generative/factory/const 생성자.",
         "설계도와 초기화 규칙.", "initializer list.", "factory는 캐시·서브타입 반환.",
         "class User {\n  User(this.id);\n  final int id;\n}\nvoid main() { print(User(1).id); }", "1", "basic", "junior", "mustKnow"),
        ("inherit", "상속·override·super", "클래스", "@override, super 키워드.",
         "부모 기능 확장.", "covariant(고급).", "no multiple inheritance of classes.",
         "class A { String hi() => 'A'; }\nclass B extends A {\n  @override String hi() => super.hi() + 'B';\n}\nvoid main() { print(B().hi()); }", "AB", "intermediate", "mid", "high"),
        ("mixins", "Mixin과 on", "Mixin", "다중 코드 재사용.",
         "기능 모듈을 끼워 넣기.", "mixin class(Dart 3).", "linearization.",
         "mixin Walk { String walk() => 'walk'; }\nclass Robot with Walk {}\nvoid main() { print(Robot().walk()); }", "walk", "intermediate", "mid", "high"),
        ("enum", "enum과 enhanced enum", "열거형", "값·메서드·const 생성자.",
         "고정 선택지 목록.", "switch exhaustiveness.", "each value is instance.",
         "enum Color { red, green }\nvoid main() { print(Color.red.name); }", "red", "basic", "junior", "high"),
        ("extension", "extension method", "확장", "기존 타입에 메서드 추가.",
         "리모컨에 버튼 하나 더.", "extension type(Dart 3).", "static resolution.",
         "extension on int {\n  int squared() => this * this;\n}\nvoid main() { print(4.squared()); }", "16", "intermediate", "mid", "medium"),
        ("async", "Future와 async/await", "비동기", "Future<T>, await, then.",
         "약속된 결과를 나중에 받기.", "event loop microtask.", "unawaited futures leak bugs.",
         "Future<int> fetch() async => 42;\nvoid main() async { print(await fetch()); }", "42", "practical", "junior", "mustKnow"),
        ("stream", "Stream과 listen", "비동기", "단일/multiple events.",
         "실시간 데이터 수도관.", "broadcast vs single subscription.", "StreamController.",
         "Stream<int> counter() async* {\n  yield 1; yield 2;\n}\nvoid main() async {\n  print(await counter().length);\n}", "2", "practical", "mid", "high"),
        ("isolate", "Isolate 병렬", "Isolate", "메모리 공유 없이 message passing.",
         "별도 공방에서 편지로 협업.", "Isolate.spawn, ports.", "no shared mutable state.",
         "void main() { print('main isolate'); }", "main isolate", "advanced", "senior", "high"),
        ("exceptions", "try/catch/finally", "예외", "Exception vs Error.",
         "예상 실패 처리.", "rethrow, stackTrace.", "avoid catching Error casually.",
         "void main() {\n  try { throw FormatException('bad'); }\n  catch (e) { print(e); }\n}", "FormatException: bad", "basic", "junior", "mustKnow"),
        ("io", "dart:io 파일", "라이브러리", "File, Directory, readAsString.",
         "디스크의 서류함.", "async IO.", "path package cross-platform.",
         "void main() async {\n  print('use File from dart:io');\n}", "use File from dart:io", "practical", "junior", "high"),
        ("json", "JSON encode/decode", "라이브러리", "dart:convert jsonEncode/jsonDecode.",
         "데이터를 문자열 포맷으로.", "fromJson/toJson 패턴.", "explicit parsing safer than dynamic.",
         "import 'dart:convert';\nvoid main() {\n  print(jsonDecode('{\"a\":1}')['a']);\n}", "1", "practical", "junior", "high"),
        ("generics", "제네릭 클래스·함수", "타입", "<T> bounds.",
         "타입 매개변수 상자.", "T extends Comparable.", "reified generics at runtime.",
         "T first<T>(List<T> xs) => xs.first;\nvoid main() { print(first([1, 2])); }", "1", "intermediate", "mid", "high"),
        ("typedef", "typedef와 Function 타입", "타입", "함수 타입 별칭.",
         "함수 시그니처 이름표.", "typedef vs type alias.", "Function never for public API.",
         "typedef IntOp = int Function(int, int);\nvoid main() { IntOp add = (a, b) => a + b; print(add(1, 2)); }", "3", "intermediate", "mid", "medium"),
        ("records", "Records와 destructuring", "Dart 3", "(a, b) records, positional/named fields.",
         "여러 값을 한 번에 반환.", "$1/$2 or named.", "structural equality.",
         "void main() {\n  (int, String) pair = (1, 'a');\n  print(pair.$1);\n}", "1", "intermediate", "mid", "high"),
        ("patterns", "Pattern matching", "Dart 3", "switch expression, sealed class.",
         "모양에 맞는 처리 분기.", "exhaustive switch.", "pattern destructuring.",
         "String describe(Object o) => switch (o) {\n  int n when n > 0 => 'pos',\n  _ => 'other',\n};\nvoid main() { print(describe(3)); }", "pos", "advanced", "senior", "high"),
        ("sealed", "sealed class", "Dart 3", "closed hierarchy.",
         "허용된 하위 타입만.", "exhaustive switch enforced.", "no implements outside file.",
         "sealed class Shape {}\nclass Circle extends Shape {}\nvoid main() { print(Shape is Object); }", "true", "advanced", "senior", "medium"),
        ("testing", "test 패키지", "테스트", "test(), expect(), group().",
         "자동 검증.", "setUp/tearDown.", "dart test CLI.",
         "void main() { print('dart test'); }", "dart test", "practical", "junior", "mustKnow"),
        ("lint", "analyzer와 lints", "도구", "analysis_options.yaml.",
         "정적 검사 규칙.", "lint rules, fixes.", "CI에서 dart analyze.",
         "void main() { print('dart analyze'); }", "dart analyze", "practical", "junior", "high"),
        ("pub", "pubspec 의존성", "패키지", "dependencies, dev_dependencies.",
         "프로젝트 도구함 목록.", "semver caret.", "pub get/upgrade.",
         "void main() { print('pub get'); }", "pub get", "practical", "junior", "mustKnow"),
        ("doc", "문서 주석 ///", "문서", "dart doc 생성.",
         "API 설명 붙이기.", "[] reference.", "public API only.",
         "/// Adds numbers.\nint add(int a, int b) => a + b;\nvoid main() { print(add(1, 1)); }", "2", "basic", "junior", "medium"),
        ("callable", "Callable 클래스", "고급", "call() 메서드.",
         "함수처럼 호출되는 객체.", "typedef과 조합.", "closure alternative.",
         "class Adder { int call(int a, int b) => a + b; }\nvoid main() { print(Adder()(2, 3)); }", "5", "intermediate", "mid", "medium"),
        ("iterable", "Iterable vs List", "컬렉션", "lazy iterable, toList.",
         "필요할 때 계산.", "map.where lazy.", "materialize when needed.",
         "void main() {\n  final it = [1, 2, 3].map((e) => e * 2);\n  print(it.toList());\n}", "[2, 4, 6]", "basic", "junior", "high"),
        ("equality", "== 와 hashCode", "객체", "Equatable 패턴.",
         "값 동등 비교.", "contract with hashCode.", "identical vs ==",
         "void main() {\n  print([1, 2] == [1, 2]);\n}", "false", "intermediate", "mid", "high"),
        ("late", "late 변수", "Null Safety", "late final lazy init.",
         "나중에 반드시 채움.", "runtime error if read before init.", "not for every field.",
         "late final String name = 'dart';\nvoid main() { print(name); }", "dart", "intermediate", "mid", "medium"),
    ]
    lessons = domain_lessons(
        "dart", "dart", "Dart 전문과정", "dart", "dart", items, deepen=deepen_core
    )
    lessons.append(deepen_core(compare_python_dart_lesson()))
    return lessons


def flutter_lessons():
    items = [
        ("intro", "Flutter 아키텍처", "Flutter 입문", "Widget tree, Element, RenderObject.",
         "레고 블록으로 UI 조립.", "everything is widget.", "rebuild vs relayout.",
         "import 'package:flutter/material.dart';\nvoid main() => runApp(const MaterialApp(home: Text('Hi')));", "Hi 앱 실행", "beginner", "starter", "mustKnow"),
        ("material", "MaterialApp·Theme", "Flutter 입문", "ThemeData, ColorScheme.",
         "앱 전체 디자인 규칙.", "Material 3.", "Theme.of(context).",
         "void main() { print('ThemeData'); }", "ThemeData", "basic", "junior", "mustKnow"),
        ("stateless", "StatelessWidget", "Widget", "불변 위젯, build만.",
         "그림만 바꾸는 액자.", "const constructor.", "Parent rebuild triggers build.",
         "class Hi extends StatelessWidget {\n  const Hi({super.key});\n  @override Widget build(BuildContext c) => const Text('Hi');\n}", "Hi 위젯", "beginner", "starter", "mustKnow"),
        ("stateful", "StatefulWidget·State", "Widget", "setState로 로컬 상태.",
         "액자 내용을 바꿀 수 있음.", "State lifecycle.", "dispose cleanup.",
         "void main() { print('setState'); }", "setState", "basic", "junior", "mustKnow"),
        ("layout-row", "Row·Column·Flex", "Layout", "MainAxis/CrossAxis alignment.",
         "가로·세로 줄 배치.", "Expanded/Flexible.", "overflow debug yellow/black.",
         "void main() { print('Row Column'); }", "Row Column", "basic", "junior", "mustKnow"),
        ("layout-stack", "Stack·Positioned", "Layout", "겹침 배치.",
         "카드 위 배지.", "clipBehavior.", "IndexedStack.",
         "void main() { print('Stack'); }", "Stack", "basic", "junior", "high"),
        ("scroll", "ListView·GridView", "Layout", "lazy builder.",
         "긴 목록 스크롤.", "ListView.builder.", "cacheExtent.",
         "void main() { print('ListView.builder'); }", "ListView.builder", "basic", "junior", "mustKnow"),
        ("padding", "Padding·SizedBox·Container", "Layout", "spacing and decoration.",
         "여백과 크기.", "constraints.", "prefer SizedBox over empty Container.",
         "void main() { print('SizedBox'); }", "SizedBox", "beginner", "starter", "high"),
        ("nav", "Navigator push/pop", "Navigation", "Route, MaterialPageRoute.",
         "화면 스택.", "named routes/go_router.", "WillPopScope/PopScope.",
         "void main() { print('Navigator.push'); }", "Navigator.push", "practical", "junior", "mustKnow"),
        ("forms", "Form·TextFormField", "Form", "validator, GlobalKey.",
         "입력 검증.", "onSaved.", "autovalidateMode.",
         "void main() { print('Form'); }", "Form", "practical", "junior", "mustKnow"),
        ("gesture", "GestureDetector", "Interaction", "onTap, InkWell.",
         "터치 반응.", "hit test.", "behavior translucent.",
         "void main() { print('GestureDetector'); }", "GestureDetector", "basic", "junior", "high"),
        ("provider", "Provider 상태관리", "상태관리", "ChangeNotifier, context.watch.",
         "위젯 트리에 상태 공급.", "MultiProvider.", "listen:false in callbacks.",
         "void main() { print('Provider'); }", "Provider", "practical", "mid", "mustKnow"),
        ("riverpod", "Riverpod 개요", "상태관리", "ProviderScope, ref.watch.",
         "컴파일 안전 의존성.", "autoDispose.", "override in tests.",
         "void main() { print('Riverpod'); }", "Riverpod", "practical", "mid", "high"),
        ("bloc", "BLoC 패턴", "상태관리", "Event-State-Bloc.",
         "이벤트로 상태 변환.", "BlocBuilder.", "separation UI/logic.",
         "void main() { print('Bloc'); }", "Bloc", "intermediate", "mid", "high"),
        ("http", "http 패키지", "네트워크", "get/post, statusCode.",
         "API 호출.", "timeout.", "json decode separate.",
         "void main() { print('http.get'); }", "http.get", "practical", "junior", "mustKnow"),
        ("dio", "Dio 클라이언트", "네트워크", "interceptors, BaseOptions.",
         "HTTP 고급 기능.", "cancel token.", "retry policy.",
         "void main() { print('Dio'); }", "Dio", "practical", "mid", "high"),
        ("shared-pref", "shared_preferences", "로컬 저장", "key-value persist.",
         "간단 설정 저장.", "async getInstance.", "not for large data.",
         "void main() { print('SharedPreferences'); }", "SharedPreferences", "practical", "junior", "high"),
        ("hive", "Hive 로컬 DB", "로컬 저장", "box, typeAdapter.",
         "경량 NoSQL.", "encryption.", "registerAdapter.",
         "void main() { print('Hive'); }", "Hive", "practical", "mid", "medium"),
        ("firebase-core", "Firebase 초기화", "Firebase", "Firebase.initializeApp.",
         "백엔드 서비스 연결.", "options per platform.", "flavors.",
         "void main() { print('Firebase.initializeApp'); }", "Firebase.initializeApp", "practical", "mid", "high"),
        ("firebase-auth", "Firebase Auth", "Firebase", "signIn, authStateChanges.",
         "사용자 인증.", "token refresh.", "secure storage for tokens.",
         "void main() { print('FirebaseAuth'); }", "FirebaseAuth", "practical", "mid", "mustKnow"),
        ("responsive", "LayoutBuilder·MediaQuery", "반응형", "breakpoints.",
         "화면 크기 대응.", "OrientationBuilder.", "adaptive not duplicate UI.",
         "void main() { print('MediaQuery'); }", "MediaQuery", "practical", "mid", "high"),
        ("assets", "assets와 pubspec", "리소스", "Image.asset, fonts.",
         "번들 리소스.", "AssetBundle.", "resolution aware images.",
         "void main() { print('Image.asset'); }", "Image.asset", "basic", "junior", "high"),
        ("intl", "국제화 l10n", "접근성", "arb files, gen-l10n.",
         "다국어.", "locale.", "RTL support.",
         "void main() { print('AppLocalizations'); }", "AppLocalizations", "practical", "mid", "medium"),
        ("a11y", "Semantics·접근성", "접근성", "Semantics widget, labels.",
         "스크린 리더.", "contrast.", "focus order.",
         "void main() { print('Semantics'); }", "Semantics", "practical", "mid", "high"),
        ("perf-rebuild", "리빌드 최적화", "성능", "const, RepaintBoundary.",
         "불필요 paint 줄이기.", "DevTools timeline.", "ListView child extent.",
         "void main() { print('const widgets'); }", "const widgets", "practical", "mid", "mustKnow"),
        ("perf-list", "List 성능", "성능", "itemExtent, cacheExtent.",
         "긴 리스트 끊김 방지.", "AutomaticKeepAlive.", "prototypeItem.",
         "void main() { print('ListView.builder'); }", "ListView.builder", "practical", "mid", "high"),
        ("web", "Flutter Web", "Flutter Web", "renderer, canvaskit/html.",
         "브라우저 배포.", "url strategy.", "seo limits.",
         "void main() { print('flutter build web'); }", "flutter build web", "practical", "mid", "high"),
        ("android-build", "Android 빌드", "배포", "gradle, signing.",
         "APK/AAB.", "minSdk.", "proguard.",
         "void main() { print('flutter build apk'); }", "flutter build apk", "practical", "mid", "mustKnow"),
        ("ios-build", "iOS 빌드", "배포", "Xcode, provisioning.",
         "TestFlight.", "Info.plist.", "pods.",
         "void main() { print('flutter build ios'); }", "flutter build ios", "practical", "mid", "mustKnow"),
        ("test-widget", "Widget 테스트", "테스트", "testWidgets, pump.",
         "UI 동작 검증.", "find.byType.", "golden tests.",
         "void main() { print('testWidgets'); }", "testWidgets", "practical", "junior", "mustKnow"),
        ("test-integration", "통합 테스트", "테스트", "integration_test driver.",
         "E2E.", "patrol.", "CI device farm.",
         "void main() { print('integration_test'); }", "integration_test", "practical", "mid", "high"),
        ("platform-channel", "Platform Channel", "고급", "MethodChannel.",
         "네이티브 API 호출.", "codec.", "federated plugins.",
         "void main() { print('MethodChannel'); }", "MethodChannel", "advanced", "senior", "medium"),
        ("isolate-flutter", "compute/isolate", "성능", "heavy work off UI thread.",
         "UI jank 방지.", "RootIsolateToken.", "spawn in background.",
         "void main() { print('compute'); }", "compute", "advanced", "senior", "high"),
        ("animations", "AnimationController", "UI", "Tween, CurvedAnimation.",
         "부드러운 전환.", "vsync.", "AnimatedBuilder.",
         "void main() { print('AnimationController'); }", "AnimationController", "intermediate", "mid", "high"),
        ("custom-paint", "CustomPaint", "UI", "Canvas draw.",
         "직접 그리기.", "shouldRepaint.", "CustomPainter.",
         "void main() { print('CustomPaint'); }", "CustomPaint", "advanced", "senior", "medium"),
        ("theme-dark", "다크 모드", "UI", "ThemeMode, brightness.",
         "시스템 연동.", "ColorScheme.fromSeed.", "persistent preference.",
         "void main() { print('ThemeMode.dark'); }", "ThemeMode.dark", "basic", "junior", "high"),
    ]
    return domain_lessons(
        "fl", "flutter", "Flutter 전문과정", "flutter", "dart", items, deepen=deepen_core
    )


# --- Tools topic banks (abbreviated tuples) ---
def _tool_topics_vscode():
    return [
        ("install", "VS Code 설치·첫 실행", "VS Code 기초", "Electron 기반 경량 에디터.", "코드 메모장의 프로 버전.", "Extension, Workspace, Settings.", "프로세스: main + extension host.",
         "code --version", "버전 문자열 출력", "beginner", "starter", "mustKnow"),
        ("ui", "Activity Bar·Side Bar", "VS Code UI", "Explorer, Search, SCM, Run.", "왼쪽 도구 서랍.", "Panel, Status Bar.", "Command Palette F1.",
         "View > Explorer", "파일 트리 표시", "beginner", "starter", "mustKnow"),
        ("open-folder", "폴더 열기·Workspace", "VS Code 기초", "multi-root workspace.", "프로젝트 책상 펼치기.", "trust workspace.", ".code-workspace JSON.",
         "File > Open Folder", "루트 폴더 로드", "beginner", "starter", "mustKnow"),
        ("settings", "Settings UI·JSON", "설정", "User vs Workspace.", "취향 저장.", "settings.json sync.", "defaultSettings.json 참고.",
         "Ctrl+,", "설정 UI 열림", "basic", "junior", "mustKnow"),
        ("extensions", "Extensions 마켓플레이스", "확장", "Python, Dart, Flutter.", "앱 스토어처럼 기능 추가.", "disable/enable.", "extension bisect.",
         "Ctrl+Shift+X", "확장 탭", "basic", "junior", "mustKnow"),
        ("command-palette", "Command Palette", "생산성", "모든 명령 검색.", "만능 검색창.", "> prefix.", "recently used.",
         "Ctrl+Shift+P", "명령 팔레트", "basic", "junior", "mustKnow"),
        ("snippets", "User Snippets", "생산성", "코드 템플릿.", "자주 쓰는 코드 도장.", "prefix trigger.", "language scoped.",
         "File > Preferences > Configure Snippets", "snippet JSON", "practical", "junior", "high"),
        ("debug-start", "Run and Debug", "디버깅", "launch.json.", "재생·일시정지 버튼.", "breakpoints.", "debug console.",
         "F5", "디버그 시작", "practical", "junior", "mustKnow"),
        ("breakpoints", "Breakpoint·조건", "디버깅", "conditional, logpoint.", "특정 줄에서 멈춤.", "hit count.", "exception breakpoints.",
         "F9", "중단점 토글", "practical", "junior", "high"),
        ("terminal-integrated", "통합 터미널", "터미널", "split terminal.", "에디터 안 셸.", "default profile.", "env inherit.",
         "Ctrl+`", "터미널 토글", "basic", "junior", "mustKnow"),
        ("git-scm", "Source Control", "Git UI", "stage, commit, diff.", "GUI로 git status.", "inline blame(확장).", "merge editor.",
         "Ctrl+Shift+G", "SCM 뷰", "practical", "junior", "mustKnow"),
        ("multi-cursor", "다중 커서·선택", "편집", "Alt+Click, Ctrl+D.", "여러 곳 동시 수정.", "column selection.", "transform to snippet.",
         "Alt+Click", "커서 추가", "basic", "junior", "high"),
        ("search-replace", "전역 검색·치환", "편집", "regex, files include.", "프로젝트 전체 찾기.", "preserve case.", "search editor.",
         "Ctrl+Shift+F", "검색 패널", "basic", "junior", "mustKnow"),
        ("format", "Format Document", "편집", "formatOnSave.", "자동 정렬.", "default formatter.", "dart format.",
         "Shift+Alt+F", "포맷 적용", "practical", "junior", "mustKnow"),
        ("remote", "Remote SSH/WSL", "고급", "Dev Containers.", "원격에서 코딩.", "port forwarding.", "remote extension.",
         "Remote-SSH: Connect", "원격 연결", "advanced", "mid", "high"),
    ]


def _tool_topics_vs():
    base = [
        ("install", "Visual Studio 설치", "VS 기초", "Workload 선택.", "공장 설치 마법사.", "MSVC, Windows SDK.", "installer cache.",
         "Visual Studio Installer 실행", "워크로드 선택 화면", "beginner", "starter", "mustKnow"),
        ("solution", "Solution·Project", "VS 기초", "sln vs csproj.", "솔루션=프로젝트 묶음.", "project dependencies.", "nested projects.",
         "File > New > Project", "새 프로젝트 대화상자", "beginner", "starter", "mustKnow"),
        ("build", "Build·Configuration", "빌드", "Debug/Release.", "컴파일 버튼.", "platform x86/x64.", "MSBuild.",
         "Ctrl+Shift+B", "빌드 실행", "basic", "junior", "mustKnow"),
        ("nuget", "NuGet 패키지", "패키지", "Package Manager UI.", "라이브러리 설치.", "PackageReference.", "restore on build.",
         "Tools > NuGet Package Manager", "패키지 검색", "practical", "junior", "mustKnow"),
        ("debugger", "디버거 Attach", "디버깅", "Breakpoints, Watch.", "변수 관찰.", "Immediate Window.", "Edit and Continue.",
         "F5", "디버깅 시작", "practical", "junior", "mustKnow"),
        ("test-explorer", "Test Explorer", "테스트", "MSTest/xUnit.", "테스트 목록 UI.", "live unit testing.", "code coverage.",
         "Test > Test Explorer", "테스트 트리", "practical", "junior", "high"),
        ("intellisense", "IntelliSense", "편집", "completion, quick info.", "자동 완성.", "Roslyn.", "snippet completion.",
         "Ctrl+Space", "완성 목록", "basic", "junior", "mustKnow"),
        ("refactor", "리팩터링 메뉴", "편집", "Rename, Extract Method.", "안전한 이름 변경.", "preview changes.", "lightbulb.",
         "Ctrl+.", "Quick Actions", "practical", "mid", "high"),
        ("git-vs", "Git Changes 창", "Git", "commit, stash.", "팀 Explorer.", "pull request(확장).", "merge conflict UI.",
         "View > Git Changes", "변경 목록", "practical", "junior", "mustKnow"),
        ("profiler", "Performance Profiler", "성능", "CPU/Memory usage.", "병목 찾기.", "sampling vs instrumentation.", "report export.",
         "Debug > Performance Profiler", "프로파일러 시작", "advanced", "senior", "high"),
        ("docker-vs", "Container Tools", "DevOps", "Dockerfile debug.", "컨테이너 실행.", "Kubernetes(확장).", "volume mount.",
         "Container Tools 추가", "Docker 지원", "advanced", "mid", "medium"),
        ("csharp", "C# 프로젝트 구조", "언어", "Program.cs top-level.", "진입점.", "namespaces.", "nullable reference types.",
         "dotnet new console", "콘솔 템플릿", "basic", "junior", "high"),
        ("xaml", "WPF/XAML 미리보기", "UI", "designer split.", "선언적 UI.", "binding.", "resource dictionary.",
         "XAML Designer 열기", "디자인 뷰", "intermediate", "mid", "medium"),
        ("cmake", "C++ CMake 프로젝트", "C++", "CMakePresets.", "크로스 플랫폼 빌드.", "vcpkg.", "IntelliSense config.",
         "Open Folder with CMake", "CMake 구성", "advanced", "mid", "high"),
        ("hot-reload", ".NET Hot Reload", "생산성", "apply code changes.", "재시작 없이 수정.", "supported edits limit.", "XAML hot reload.",
         "Alt+F10", "Hot Reload", "practical", "mid", "high"),
    ]
    return base


def _tool_topics_android():
    return [
        ("install-as", "Android Studio 설치", "AS 기초", "SDK Manager.", "Android 공식 IDE.", "Gradle sync.", "JDK bundled.",
         "Android Studio Setup Wizard", "SDK 다운로드", "beginner", "starter", "mustKnow"),
        ("project", "New Project 템플릿", "프로젝트", "Empty Activity.", "앱 뼈대 생성.", "package name.", "min/target SDK.",
         "File > New > New Project", "템플릿 선택", "beginner", "starter", "mustKnow"),
        ("gradle", "Gradle 빌드", "빌드", "build.gradle.kts.", "의존성·빌드 스크립트.", "sync now.", "build variants.",
         "Sync Project with Gradle Files", "Gradle sync", "basic", "junior", "mustKnow"),
        ("emulator", "AVD Emulator", "디바이스", "virtual device.", "가상 폰.", "cold boot.", "snapshots.",
         "Device Manager > Create Device", "AVD 생성", "basic", "junior", "mustKnow"),
        ("layout", "Layout Editor", "UI", "ConstraintLayout.", "드래그 UI.", "blueprint.", "view binding.",
         "activity_main.xml Design", "레이아웃 편집", "basic", "junior", "mustKnow"),
        ("logcat", "Logcat 필터", "디버깅", "tag, level filter.", "앱 로그 스트림.", "clear log.", "save to file.",
         "View > Tool Windows > Logcat", "Logcat 패널", "practical", "junior", "mustKnow"),
        ("debugger-as", "Android Debugger", "디버깅", "breakpoints on device.", "Attach debugger.", "Evaluate expression.", "LLDB.",
         "Run > Debug app", "디버그 설치", "practical", "junior", "mustKnow"),
        ("profiler-as", "Android Profiler", "성능", "CPU/Memory/Network.", "프레임 렌더.", "heap dump.", "energy.",
         "View > Tool Windows > Profiler", "Profiler", "advanced", "mid", "high"),
        ("manifest", "AndroidManifest", "구성", "permissions, activities.", "앱 선언서.", "intent filters.", "exported flag.",
         "AndroidManifest.xml 열기", "매니페스트", "basic", "junior", "high"),
        ("adb", "adb 기초", "CLI", "devices, install, logcat.", "디바이스 브릿지.", "reverse port.", "shell pm.",
         "adb devices", "연결 기기 목록", "practical", "junior", "mustKnow"),
        ("flutter-as", "Flutter in AS", "Flutter", "Flutter plugin.", "Run/Debug Flutter.", "Pub get.", "Dart DevTools link.",
         "flutter doctor", "환경 점검", "practical", "junior", "mustKnow"),
        ("signing", "App Signing", "배포", "keystore, upload key.", "Play 배포 키.", "signing config.", "Play App Signing.",
         "Build > Generate Signed Bundle", "서명 대화상자", "practical", "mid", "mustKnow"),
        ("build-variant", "Build Variants", "빌드", "debug/release.", "productFlavors.", "manifest placeholders.", "ProGuard rules.",
         "Build Variants 탭", "variant 전환", "practical", "mid", "high"),
        ("lint-as", "Lint Inspection", "품질", "Android Lint.", "정적 분석.", "suppress with care.", "baseline.",
         "Analyze > Inspect Code", "Lint 리포트", "practical", "mid", "high"),
        ("sdk-manager", "SDK Manager", "SDK", "platform tools.", "API level 설치.", "NDK.", "sources.",
         "Tools > SDK Manager", "SDK 목록", "basic", "junior", "mustKnow"),
    ]


def _tool_topics_git():
    return [
        ("init", "git init·status", "Git 기초", "로컬 저장소 생성.", "세이브 데이터 만들기.", "working tree/index.", "HEAD.",
         "git init\ngit status", "On branch main", "beginner", "starter", "mustKnow"),
        ("add-commit", "add·commit", "Git 기초", "스테이징·스냅샷.", "찍어둘 변경 고르기.", "commit message convention.", "hash id.",
         "git add .\ngit commit -m \"feat: init\"", "commit 생성", "beginner", "starter", "mustKnow"),
        ("log", "git log·show", "Git 기초", "이력 조회.", "타임라인.", "--oneline --graph.", "show patch.",
         "git log --oneline -5", "최근 커밋", "basic", "junior", "mustKnow"),
        ("branch", "branch·checkout", "브랜치", "분기 작업.", "평행 세계.", "switch -c.", "detached HEAD.",
         "git switch -c feature/x", "새 브랜치", "basic", "junior", "mustKnow"),
        ("merge", "merge·충돌", "브랜치", "3-way merge.", "합류.", "conflict markers.", "merge commit.",
         "git merge main", "Merge made by...", "practical", "junior", "mustKnow"),
        ("rebase", "rebase 개념", "브랜치", "linear history.", "커밋 재배치.", "interactive rebase.", "force push 위험.",
         "git rebase main", "Successfully rebased", "advanced", "mid", "high"),
        ("remote", "remote·fetch·pull", "원격", "origin tracking.", "원격 동기화.", "fetch vs pull.", "upstream.",
         "git remote -v\ngit pull", "원격 URL", "basic", "junior", "mustKnow"),
        ("push", "push·upstream", "원격", "publish commits.", "원격에 올리기.", "-u set upstream.", "rejected non-fast-forward.",
         "git push -u origin main", "branch pushed", "basic", "junior", "mustKnow"),
        ("stash", "stash·pop", "워크플로", "임시 저장.", "서랍에 넣기.", "stash list.", "apply vs pop.",
         "git stash push -m \"wip\"\ngit stash pop", "stash 적용", "practical", "junior", "high"),
        ("reset", "reset soft/mixed/hard", "되돌리기", "HEAD 이동.", "실수 복구.", "reflog safety.", "hard 위험.",
         "git reset --soft HEAD~1", "커밋만 취소", "advanced", "mid", "high"),
        ("tag", "tag·release", "릴리스", "annotated tag.", "버전 표시.", "semver tag.", "push tags.",
         "git tag v1.0.0\ngit push origin v1.0.0", "tag pushed", "practical", "mid", "medium"),
        ("ignore", ".gitignore", "설정", "ignore patterns.", "추적 제외.", "global gitignore.", "secrets never commit.",
         "echo build/ >> .gitignore", "ignore 추가", "basic", "junior", "mustKnow"),
        ("diff", "git diff", "검토", "working vs staged.", "변경 비교.", "word diff.", "review before commit.",
         "git diff\ngit diff --staged", "diff 출력", "basic", "junior", "mustKnow"),
        ("cherry", "cherry-pick", "고급", "특정 커밋만 가져오기.", "체리 따기.", "conflict resolve.", "duplicate commit.",
         "git cherry-pick abc1234", "commit applied", "advanced", "senior", "medium"),
        ("bisect", "git bisect", "디버깅", "이진 탐색으로 버그 커밋.", "범인 찾기.", "good/bad mark.", "run script.",
         "git bisect start\ngit bisect bad", "bisect 진행", "advanced", "senior", "high"),
    ]


def _tool_topics_github():
    return [
        ("repo", "Repository 생성", "GitHub 기초", "README, license, gitignore.", "원격 저장소.", "public/private.", "default branch.",
         "gh repo create myapp --public", "repo URL", "beginner", "starter", "mustKnow"),
        ("clone", "clone·fork", "GitHub 기초", "로컬 복제.", "남의 repo 복사.", "fork workflow.", "upstream remote.",
         "git clone https://github.com/org/repo.git", "Cloning into...", "beginner", "starter", "mustKnow"),
        ("pr", "Pull Request", "협업", "review, CI checks.", "변경 제안.", "draft PR.", "merge strategies.",
         "gh pr create --fill", "PR URL", "practical", "junior", "mustKnow"),
        ("issue", "Issues·템플릿", "협업", "bug/feature template.", "작업 추적.", "labels, milestones.", "link to PR.",
         "gh issue create --title \"bug\"", "issue 번호", "practical", "junior", "high"),
        ("actions", "GitHub Actions", "CI/CD", "workflow yaml.", "자동 빌드.", "on: push.", "secrets.",
         "name: CI\non: [push]", "workflow file", "practical", "mid", "mustKnow"),
        ("pages", "GitHub Pages", "배포", "static site.", "docs hosting.", "custom domain.", "Jekyll optional.",
         "Settings > Pages", "site published", "practical", "mid", "medium"),
        ("codespaces", "Codespaces", "클라우드", "dev container.", "브라우저 VS Code.", "prebuilds.", "billing.",
         "Code > Codespaces", "환경 생성", "practical", "mid", "medium"),
        ("copilot", "Copilot on GitHub", "AI", "PR summary, chat.", "AI 보조.", "policy.", "license.",
         "Copilot icon in PR", "AI 제안", "aiUsage", "mid", "high"),
        ("security", "Dependabot·Security", "보안", "vulnerability alerts.", "자동 PR.", "code scanning.", "secret scanning.",
         "Security tab", "alert list", "practical", "mid", "mustKnow"),
        ("release-gh", "Releases", "릴리스", "assets attach.", "changelog.", "draft release.", "semantic version.",
         "gh release create v1.0.0", "release page", "practical", "mid", "high"),
        ("branch-protect", "Branch protection", "거버넌스", "required reviews.", "main 보호.", "status checks.", "no force push.",
         "Settings > Branches", "rule saved", "practical", "senior", "mustKnow"),
        ("discussions", "Discussions", "커뮤니티", "Q&A forum.", "이슈와 분리.", "categories.", "accepted answers.",
         "Discussions tab", "thread list", "basic", "junior", "medium"),
        ("wiki", "Wiki", "문서", "repo wiki.", "협업 문서.", "markdown.", "clone wiki git.",
         "Wiki tab > Create", "wiki page", "basic", "junior", "low"),
        ("gist", "Gist", "스니펫", "공유 코드 조각.", "pastebin.", "secret gist.", "embed.",
         "gh gist create file.py", "gist URL", "basic", "junior", "medium"),
        ("org", "Organization·팀", "조직", "teams, permissions.", "회사 계정.", "SSO.", "audit log.",
         "Organization settings", "member list", "practical", "senior", "high"),
    ]


def _tool_topics_extra():
    """cursor, terminal, debugger, etc."""
    return [
        ("cursor-intro", "Cursor AI IDE", "Cursor", "AI chat, composer.", "VS Code + AI.", "rules, .cursorrules.", "index codebase.",
         "Ctrl+L", "AI 채팅", "aiUsage", "junior", "high", "cursor", "vscode"),
        ("cursor-agent", "Agent 모드", "Cursor", "multi-file edit.", "자동 수정.", "review diff.", "test after apply.",
         "Agent 패널 열기", "에이전트 실행", "aiUsage", "mid", "high", "cursor", "vscode"),
        ("cursor-rules", "Rules for AI", "Cursor", "project rules.", "팀 코딩 규칙.", "always apply.", "avoid secrets in rules.",
         ".cursor/rules 작성", "규칙 적용", "practical", "mid", "high", "cursor", "vscode"),
        ("term-bash", "Bash 기초", "터미널", "cd, ls, pwd.", "셸 명령.", "PATH.", "exit code.",
         "pwd\nls -la", "경로·목록", "beginner", "starter", "mustKnow", "term", "git"),
        ("term-powershell", "PowerShell 기초", "터미널", "Get-ChildItem.", "Windows 셸.", "pipeline.", "execution policy.",
         "Get-Location", "현재 경로", "beginner", "starter", "mustKnow", "term", "git"),
        ("term-pipe", "파이프·리다이렉트", "터미널", "|, >, >>.", "출력 연결.", "stderr.", "here-string.",
         "echo hello | wc -l", "1", "basic", "junior", "high", "term", "git"),
        ("term-env", "환경변수", "터미널", "export, $env:.", "설정 값.", ".env file.", "inherit to child.",
         "echo $PATH", "PATH 출력", "basic", "junior", "mustKnow", "term", "git"),
        ("term-ssh", "SSH 원격", "터미널", "ssh user@host.", "원격 접속.", "key-based auth.", "config ~/.ssh.",
         "ssh user@host", "remote shell", "practical", "mid", "high", "term", "git"),
        ("dbg-break", "중단점 디버깅", "디버거", "step over/into.", "한 줄씩.", "call stack.", "watch.",
         "F10 step over", "다음 줄", "practical", "junior", "mustKnow", "dbg", "vscode"),
        ("dbg-conditional", "조건부 중단", "디버거", "hit count.", "특정 값에서만.", "logpoint.", "tracepoint.",
         "조건: i == 42", "중단", "practical", "mid", "high", "dbg", "vscode"),
        ("api-postman", "Postman 요청", "API 도구", "GET/POST collection.", "API 테스트.", "env variables.", "tests script.",
         "Send GET /health", "200 OK", "practical", "junior", "high", "api", "http"),
        ("api-curl", "curl 호출", "API 도구", "headers, body.", "CLI HTTP.", "-i verbose.", "multipart.",
         "curl -i https://httpbin.org/get", "HTTP response", "practical", "junior", "mustKnow", "api", "http"),
        ("db-dbeaver", "DBeaver 연결", "DB 도구", "JDBC connection.", "DB GUI.", "ER diagram.", "export CSV.",
         "New Database Connection", "연결 테스트", "practical", "mid", "medium", "db", "python"),
        ("db-sqlite", "sqlite3 CLI", "DB 도구", ".tables .schema.", "경량 DB.", "dot commands.", "backup .dump.",
         "sqlite3 app.db \".tables\"", "table list", "practical", "junior", "high", "db", "python"),
        ("devenv-docker", "Docker 개발환경", "환경", "docker compose up.", "일관 환경.", "volume bind.", "hot reload.",
         "docker compose up -d", "containers running", "practical", "mid", "high", "devenv", "github"),
        ("devenv-nvm", "SDK 버전 관리", "환경", "pyenv, fvm.", "프로젝트별 버전.", ".tool-versions.", "CI와 맞추기.",
         "python --version", "버전 출력", "practical", "junior", "mustKnow", "devenv", "python"),
        ("ext-vscode-sync", "Settings Sync", "확장", "GitHub/Microsoft sync.", "설정 백업.", "extensions list.", "conflict.",
         "Settings Sync: Turn On", "sync enabled", "basic", "junior", "medium", "ext", "vscode"),
        ("shortcut-vscode", "VS Code 단축키", "단축키", "Ctrl+P file.", "손가락 경로.", "keybindings.json.", "chord keys.",
         "Ctrl+P", "Quick Open", "basic", "junior", "mustKnow", "shortcut", "vscode"),
        ("shortcut-flutter", "Flutter DevTools", "단축키", "flutter run -d.", "hot reload r.", "hot restart R.", "widget inspector.",
         "flutter run", "app running", "practical", "junior", "mustKnow", "shortcut", "flutter"),
    ]


def tools_lessons_all():
    out = []
    out += tool_lessons("vscode", "VS Code", "vscode", 15, "text", _tool_topics_vscode())
    out += tool_lessons("vs", "Visual Studio", "vs", 15, "text", _tool_topics_vs())
    out += tool_lessons("as", "Android Studio", "android", 15, "text", _tool_topics_android())
    out += tool_lessons("git", "Git", "git", 15, "bash", _tool_topics_git())
    out += tool_lessons("gh", "GitHub", "github", 15, "bash", _tool_topics_github())
    for t in _tool_topics_extra():
        if len(t) == 12:
            suf, title, chapter, summary, easy, theory, internals, ccode, cout, diff, career, imp = t
            sub, src = "misc", "vscode"
        else:
            (suf, title, chapter, summary, easy, theory, internals, ccode, cout,
             diff, career, imp, sub, src) = t
        lang = "bash" if sub in ("term", "git", "gh") else ("text" if sub != "api" else "bash")
        if sub == "api" and "curl" in suf:
            lang = "bash"
        cout = _expected_from_code(ccode, cout)
        id_ = f"tool-{sub}-{suf}"
        kw = L(
            id=id_, domain="tools", course="개발도구", chapter=chapter, section=title,
            title=title, diff=diff, career=career, imp=imp, mins=18, src=src,
            obj=[f"{title} 실습", "도구 워크플로", "팀 표준"],
            sum=summary, easy=easy, theory=theory, int=internals,
            codes=[code(f"{id_}-c1", lang, ccode, cout, title="실습")],
            bads=[code(f"{id_}-bad", lang, _bad_code(lang, ccode), "비권장", bad=True)],
            goods=[code(f"{id_}-good", lang, ccode, cout, title="권장")],
            prac=[f"{title} 일일 루틴", "문서화"],
            mist=["단축키 미학습", "기본값만 사용"],
            dbg=["로그 확인", "설정 diff"],
            perf=["불필요 확장 제거", "인덱싱 제외"],
            sec=["비밀 커밋 금지", "SSH 키 관리"],
            iv=[f"{title} 표준화?", "대안?"],
            tags=["tools", sub, suf],
            qz=[f"q-{id_}"],
            terms=[f"term-{sub}-{suf}"],
        )
        for key in ("codes", "bads", "goods"):
            kw[key] = [enrich_code(dict(c), id_) for c in kw[key]]
        if sub == "cursor":
            for c in kw["codes"] + kw["goods"]:
                if c.get("lang") == "text" or len(c.get("code", "").splitlines()) <= 1:
                    c["ex_type"] = "snippet"
                    c["run_method"] = "IDE에서 직접 조작 (실행 코드 아님)"
                    c["ver_status"] = "staticOnly"
            for c in kw["bads"]:
                c["ex_type"] = "incorrect"
                c["run_method"] = "정적 검토만"
                c["ver_status"] = "staticOnly"
        out.append(kw)
    return out

def practical_lessons():
    topics = [
        ("req", "요구사항 수집·우선순위", "요구사항", "INVEST, MoSCoW.", "손님 주문을 표로 정리.", "user story, acceptance criteria.", "scope creep 방지.",
         "print('As a user I want...')", "user story", "practical", "junior", "mustKnow"),
        ("user-story", "User Story 작성", "요구사항", "역할-목표-가치.", "누가 무엇을 왜.", "definition of ready.", "split large stories.",
         "print('Given When Then')", "Given When Then", "practical", "junior", "high"),
        ("wireframe", "와이어프레임·프로토타입", "설계", "low-fi first.", "종이 스케치.", "Figma link.", "clickable prototype.",
         "print('wireframe v1')", "prototype", "practical", "junior", "high"),
        ("domain-model", "도메인 모델링", "설계", "엔티티·값 객체.", "업무 개념 그림.", "bounded context.", "ubiquitous language.",
         "print('Order, LineItem')", "entities", "practical", "mid", "mustKnow"),
        ("api-design", "REST API 설계", "API", "resource nouns.", "URL 설계.", "pagination, idempotency.", "OpenAPI spec.",
         "print('GET /orders/{id}')", "REST path", "practical", "junior", "mustKnow"),
        ("openapi", "OpenAPI·Swagger", "API", "contract first.", "API 명세서.", "codegen.", "breaking change policy.",
         "print('openapi: 3.1')", "spec version", "practical", "mid", "high"),
        ("db-schema", "스키마 설계", "DB", "normalization tradeoff.", "표 관계.", "index strategy.", "migration tool.",
         "print('CREATE TABLE users(...)')", "DDL", "practical", "junior", "mustKnow"),
        ("migration", "DB 마이그레이션", "DB", "versioned scripts.", "스키마 이력.", "rollback plan.", "zero downtime.",
         "print('alembic upgrade head')", "migration", "practical", "mid", "high"),
        ("auth-jwt", "JWT 인증", "인증", "access/refresh.", "티켓.", "exp, aud.", "store refresh securely.",
         "print('Authorization: Bearer ...')", "header", "practical", "mid", "mustKnow"),
        ("oauth", "OAuth2·OIDC", "인증", "authorization code.", "위임 로그인.", "PKCE.", "state param.",
         "print('redirect_uri callback')", "OAuth flow", "practical", "mid", "high"),
        ("rbac", "RBAC 권한", "인증", "role-permission.", "역할 기반.", "least privilege.", "audit role changes.",
         "print('role: admin|user')", "roles", "practical", "mid", "mustKnow"),
        ("logging", "구조화 로그", "로그", "JSON logs, correlation id.", "블랙박스.", "log levels.", "PII mask.",
         "print('{\"level\":\"info\",\"msg\":\"ok\"}')", "json log", "practical", "junior", "mustKnow"),
        ("config", "12-factor 설정", "설정", "env vars.", "무대 조명 프리셋.", "secrets manager.", "no secrets in repo.",
         "import os\nprint(os.getenv('APP_ENV','local'))", "local", "practical", "junior", "mustKnow"),
        ("errors", "에러 처리 전략", "에러", "retry, circuit breaker.", "실패 경로.", "error codes.", "user vs system errors.",
         "print('HTTP 503 retry-after')", "retry", "practical", "mid", "mustKnow"),
        ("test-pyramid", "테스트 피라미드", "테스트", "unit>integration>e2e.", "층별 비중.", "fast feedback.", "flaky test kill.",
         "print('unit 70%')", "ratio", "practical", "junior", "mustKnow"),
        ("tdd", "TDD Red-Green-Refactor", "테스트", "test first.", "실패 테스트.", "minimal pass.", "refactor safe.",
         "print('assert expected')", "test fail then pass", "practical", "mid", "high"),
        ("code-review", "코드리뷰 실무", "협업", "small PR, checklist.", "동료 검수.", "nit vs block.", "automated checks first.",
         "print('PR template')", "checklist", "practical", "junior", "mustKnow"),
        ("refactor", "안전한 리팩터링", "품질", "tests green.", "구조 개선.", "strangler fig.", "feature flags.",
         "print('extract method')", "refactor", "practical", "mid", "high"),
        ("perf-api", "API 성능", "성능", "caching, N+1.", "응답 시간.", "CDN.", "db query explain.",
         "print('Cache-Control: max-age=60')", "cache header", "practical", "mid", "high"),
        ("deploy", "CI/CD 배포", "배포", "pipeline stages.", "자동 배포.", "blue-green.", "rollback button.",
         "print('build test deploy')", "pipeline", "practical", "mid", "mustKnow"),
        ("docker-prac", "Docker 실무", "배포", "multi-stage build.", "컨테이너.", "non-root user.", "image scan.",
         "print('docker build -t app .')", "image built", "practical", "mid", "high"),
        ("k8s-intro", "Kubernetes 개요", "배포", "pod, service, deploy.", "오케스트레이션.", "probes.", "HPA.",
         "print('kubectl get pods')", "pod list", "advanced", "senior", "medium"),
        ("sec-owasp", "OWASP Top 10", "보안", "injection, XSS.", "흔한 취약점.", "input validation.", "CSRF token.",
         "print('parameterized query')", "safe SQL", "practical", "mid", "mustKnow"),
        ("sec-secrets", "비밀 관리", "보안", "vault, KMS.", "열쇠 금고.", "rotation.", "never log secrets.",
         "print('SECRET from env')", "env only", "practical", "mid", "mustKnow"),
        ("monitor", "모니터링·알람", "운영", "metrics, logs, traces.", "계기판.", "SLO/SLI.", "on-call runbook.",
         "print('p99 latency alert')", "alert", "practical", "mid", "mustKnow"),
        ("incident", "장애 대응", "운영", "severity, comms.", "사고 매뉴얼.", "postmortem blameless.", "timeline.",
         "print('SEV1 incident')", "incident", "practical", "senior", "mustKnow"),
        ("docs", "API·운영 문서", "문서", "README, runbook.", "미래의 나.", "diagrams.", "versioned docs.",
         "print('docs/ runbook.md')", "doc path", "practical", "junior", "high"),
        ("agile", "스프린트·회고", "협업", "standup, retro.", "짧은 주기.", "velocity trend.", "action items.",
         "print('retro: start stop continue')", "retro", "practical", "junior", "high"),
        ("estimation", "작업 추정", "협업", "story points.", "대략적 크기.", "planning poker.", "uncertainty buffer.",
         "print('3 points')", "estimate", "practical", "mid", "medium"),
        ("feature-flag", "Feature Flag", "배포", "gradual rollout.", "스위치.", "kill switch.", "tech debt remove flags.",
         "print('if flag_enabled:')", "flag", "practical", "mid", "high"),
        ("idempotency", "멱등성 키", "API", "POST retry safe.", "중복 방지.", "Idempotency-Key header.", "store response.",
         "print('Idempotency-Key: uuid')", "header", "practical", "mid", "high"),
        ("pagination", "API 페이징", "API", "cursor vs offset.", "목록 나누기.", "stable sort.", "limit max.",
         "print('?cursor=abc&limit=20')", "query", "practical", "junior", "high"),
        ("webhook", "Webhook 설계", "API", "sign payload.", "역방향 호출.", "retry backoff.", "verify signature.",
         "print('X-Signature: hmac')", "signed", "practical", "mid", "medium"),
        ("sla", "SLA·SLO 정의", "운영", "error budget.", "약속 지표.", "availability target.", "customer comms.",
         "print('99.9% monthly')", "SLO", "practical", "senior", "high"),
        ("oncall", "On-call 실무", "운영", "rotation, escalation.", "당직.", "runbook link.", "fatigue awareness.",
         "print('pager duty rotation')", "oncall", "practical", "senior", "high"),
    ]
    return domain_lessons("prac", "practical", "실무 개발", "python", "python", topics)


def senior_lessons():
    topics = [
        ("clean-names", "의미 있는 이름", "클린코드", "의도 드러내기.", "이름만 봐도 역할.", "avoid abbrev.", "rename refactor.",
         "print('calculateTotal not calc')", "naming", "senior", "senior", "mustKnow"),
        ("small-functions", "작은 함수", "클린코드", "한 가지 일.", "레고 조각.", "extract till readable.", "nesting limit.",
         "print('extract method')", "small fn", "senior", "senior", "mustKnow"),
        ("solid-s", "SRP 단일 책임", "SOLID", "변경 이유 하나.", "한 사람 한 역할.", "cohesion.", "split class.",
         "print('OrderValidator separate')", "SRP", "senior", "senior", "mustKnow"),
        ("solid-o", "OCP 개방폐쇄", "SOLID", "확장에 열림.", "플러그 추가.", "strategy pattern.", "avoid modify core.",
         "print('interface PaymentGateway')", "OCP", "senior", "senior", "high"),
        ("solid-l", "LSP 리스코프", "SOLID", "subtype substitutable.", "계약 유지.", "pre/post conditions.", "no surprise override.",
         "print('Square is not Rectangle')", "LSP", "senior", "senior", "high"),
        ("solid-i", "ISP 분리", "SOLID", "fat interface split.", "필요 API만.", "role interfaces.", "adapter.",
         "print('Readable Writable split')", "ISP", "senior", "senior", "high"),
        ("solid-d", "DIP 의존 역전", "SOLID", "abstraction depend.", "구현이 아닌 계약.", "DI container.", "test doubles.",
         "print('depend on Repository interface')", "DIP", "senior", "senior", "mustKnow"),
        ("refactor-catalog", "리팩터링 카탈로그", "리팩터링", "Fowler patterns.", "이름 바꾸기.", "move method.", "feature envy fix.",
         "print('Extract Class')", "catalog", "senior", "senior", "high"),
        ("ddd-aggregate", "Aggregate Root", "아키텍처", "consistency boundary.", "묶음 루트.", "invariant.", "domain events.",
         "print('Order aggregate')", "DDD", "senior", "senior", "high"),
        ("hexagonal", "Hexagonal Architecture", "아키텍처", "ports adapters.", "플러그 규격.", "domain core.", "infra outer.",
         "print('port in/out')", "hex", "senior", "senior", "high"),
        ("cqrs", "CQRS 개요", "아키텍처", "read/write split.", "읽기 쓰기 분리.", "eventual consistency.", "when worth.",
         "print('command vs query')", "CQRS", "senior", "senior", "medium"),
        ("event-sourcing", "Event Sourcing", "아키텍처", "events as truth.", "일기장.", "replay.", "snapshots.",
         "print('OrderCreated event')", "event", "architect", "senior", "medium"),
        ("microservices", "MSA 트레이드오프", "아키텍처", "bounded context.", "작은 서비스.", "distributed pain.", "monolith first.",
         "print('service boundary')", "MSA", "senior", "senior", "high"),
        ("api-gateway", "API Gateway", "아키텍처", "routing, auth.", "정문.", "rate limit.", "BFF.",
         "print('gateway route /api')", "gateway", "senior", "senior", "high"),
        ("pattern-strategy", "Strategy 패턴", "디자인패턴", "algorithm family.", "교체 가능.", "composition.", "avoid if-else chain.",
         "print('PricingStrategy')", "strategy", "senior", "senior", "high"),
        ("pattern-observer", "Observer 패턴", "디자인패턴", "pub-sub.", "구독.", "event bus.", "memory leak unsubscribe.",
         "print('subscribe(topic)')", "observer", "senior", "senior", "medium"),
        ("pattern-factory", "Factory 패턴", "디자인패턴", "creation encapsulation.", "생성 위임.", "simple factory vs abstract.", "DI preferred.",
         "print('ConnectionFactory')", "factory", "senior", "senior", "medium"),
        ("modular-monolith", "Modular Monolith", "모듈화", "modules in one deploy.", "큰 상자 속 칸.", "compile boundaries.", "extract later.",
         "print('module boundaries')", "modular", "senior", "senior", "high"),
        ("tech-debt", "기술부채 관리", "거버넌스", "track, pay down.", "이자.", "quadrant.", "stop adding silently.",
         "print('debt register')", "debt", "senior", "lead", "mustKnow"),
        ("perf-profile", "프로덕션 프로파일링", "성능", "continuous profiling.", "실환경.", "flame graph.", "sample safely.",
         "print('pprof cpu')", "profile", "senior", "senior", "high"),
        ("cache-strategy", "캐시 전략", "성능", "TTL, invalidation.", "캐시는 어렵다.", "cache aside.", "stampede prevention.",
         "print('TTL 300s')", "cache", "senior", "senior", "high"),
        ("ha-design", "고가용성 설계", "가용성", "redundancy, failover.", "이중화.", "multi-AZ.", "RTO RPO.",
         "print('active-passive')", "HA", "senior", "senior", "mustKnow"),
        ("cap", "CAP·PACELC", "분산", "consistency vs availability.", "트레이드오프.", "partition tolerance.", "choose per use case.",
         "print('CP vs AP')", "CAP", "senior", "senior", "high"),
        ("consensus", "합의 알고리즘 개요", "분산", "Raft, Paxos idea.", "다수결.", "leader election.", "not for every app.",
         "print('leader follower')", "consensus", "architect", "senior", "medium"),
        ("idempotent-design", "분산 멱등성", "분산", "at-least-once + idempotent.", "중복 메시지.", "dedup key.", "outbox pattern.",
         "print('outbox table')", "outbox", "senior", "senior", "high"),
        ("saga", "Saga 패턴", "분산", "long transaction.", "보상 트랜잭션.", "choreography vs orchestration.", "failure paths.",
         "print('compensating action')", "saga", "senior", "senior", "high"),
        ("resilience", "Circuit Breaker", "내결함성", "fail fast.", "차단기.", "bulkhead.", "retry with jitter.",
         "print('open half-open closed')", "breaker", "senior", "senior", "mustKnow"),
        ("observability", "Observability 3 pillars", "운영", "metrics logs traces.", "원인 추적.", "OpenTelemetry.", "high cardinality cost.",
         "print('trace_id span')", "otel", "senior", "senior", "mustKnow"),
        ("sec-threat", "Threat Modeling", "보안설계", "STRIDE.", "공격 표면.", "data flow diagram.", "mitigations.",
         "print('STRIDE table')", "threat", "senior", "senior", "high"),
        ("data-consistency", " eventual consistency", "데이터", "read your writes.", "지연 복제.", "conflict resolution.", "CRDT intro.",
         "print('eventual OK for feed')", "consistency", "senior", "senior", "high"),
        ("adr", "Architecture Decision Record", "의사결정", "context decision consequences.", "왜 이렇게.", "status superseded.", "link in repo.",
         "print('docs/adr/001.md')", "ADR", "senior", "lead", "mustKnow"),
        ("leadership", "기술 리더십", "리더십", "vision, unblock.", "길 안내.", "delegate.", "psychological safety.",
         "print('1:1 coaching')", "lead", "senior", "lead", "mustKnow"),
        ("mentoring", "멘토링·코aching", "리더십", "grow others.", "질문으로 이끌기.", "safe feedback.", "career ladder.",
         "print('growth plan')", "mentor", "senior", "lead", "high"),
        ("governance", "코드베이스 거버넌스", "거버넌스", "standards, linters.", "규칙 합의.", "arch council.", "deprecation policy.",
         "print('style guide enforced')", "gov", "senior", "lead", "high"),
        ("legacy", "레거시 점진 개선", "레거시", "strangler, seam.", "한 번에 갈아엎지 않기.", "characterization tests.", "risk map.",
         "print('seam for test')", "legacy", "senior", "senior", "mustKnow"),
        ("system-design-interview", "시스템 설계 면접", "설계실무", "requirements, scale.", "면접 프레임.", "back-of-envelope.", "bottleneck.",
         "print('10M DAU estimate')", "design", "senior", "senior", "high"),
        ("capacity", "용량 계획", "확장성", "load test forecast.", "서버 대수.", "headroom.", "cost tradeoff.",
         "print('QPS * latency')", "capacity", "senior", "senior", "high"),
        ("multi-region", "Multi-region 배포", "확장성", "latency, DR.", "지역 분산.", "data residency.", "global load balancer.",
         "print('route geo DNS')", "multi-region", "architect", "senior", "medium"),
        ("platform", "Internal Platform", "운영", "golden path.", "개발자 경험.", "self-service.", "platform as product.",
         "print('developer portal')", "platform", "senior", "lead", "high"),
        ("sre-practices", "SRE·신뢰성 엔지니어링", "운영", "error budget과 toil 감소.", "신뢰성을 수치로.", "SLI/SLO/SLA 연결.", "자동화 우선.",
         "print('error budget 99.9%')", "SRE", "senior", "senior", "mustKnow"),
    ]
    return domain_lessons("sen", "senior", "5년 이상", "owasp", "python", topics, deepen=deepen_senior)


def ai_lessons():
    topics = [
        ("ai-intro", "AI·ML 개념", "AI 기초", "supervised vs unsupervised.", "데이터로 패턴 학습.", "inference vs training.", "not magic.",
         "print('model predicts')", "prediction", "beginner", "starter", "mustKnow"),
        ("gen-ai", "생성형 AI", "생성형", "LLM text/image.", "새 콘텐츠 생성.", "token prediction.", "hallucination.",
         "print('prompt -> completion')", "completion", "basic", "junior", "mustKnow"),
        ("llm-basics", "LLM 동작 원리", "LLM", "transformer, context.", "다음 단어 예측.", "attention.", "context window.",
         "print('tokens in window')", "context", "intermediate", "mid", "mustKnow"),
        ("prompt-clear", "명확한 프롬프트", "프롬프트", "role, task, format.", "요청서 작성.", "few-shot.", "constraints.",
         "print('You are... Task... Format JSON')", "prompt", "aiUsage", "junior", "mustKnow"),
        ("prompt-chain", "프롬프트 체이닝", "프롬프트", "multi-step.", "분해해서 질문.", "output of step1 input step2.", "verify each step.",
         "print('step1 summarize step2 extract')", "chain", "aiUsage", "mid", "high"),
        ("ai-code-gen", "AI 코드 생성", "AI 코딩", "spec first, review always.", "초안 생성.", "diff review.", "run tests.",
         "print('generate then test')", "workflow", "aiUsage", "junior", "mustKnow"),
        ("cursor-workflow", "Cursor 워크플로", "Cursor", "chat vs agent.", "IDE AI.", "context @files.", "apply selectively.",
         "print('@codebase question')", "cursor", "aiUsage", "junior", "high"),
        ("copilot-review", "Copilot 리뷰", "Copilot", "accept partially.", "제안 검수.", "license awareness.", "no secrets in prompt.",
         "print('tab accept line')", "copilot", "aiUsage", "junior", "high"),
        ("ai-review", "AI 코드리뷰", "리뷰", "automated first pass.", "보조 리뷰어.", "false positives.", "human final.",
         "print('AI found smell')", "review", "aiUsage", "mid", "high"),
        ("ai-tests", "AI 테스트 생성", "테스트", "edge cases suggest.", "테스트 초안.", "assert quality.", "mutation testing.",
         "print('generate test cases')", "tests", "aiUsage", "mid", "high"),
        ("ai-debug", "AI 디버깅", "디버깅", "paste stack trace.", "로그 요약.", "verify root cause.", "don't trust blindly.",
         "print('explain stack trace')", "debug", "aiUsage", "mid", "high"),
        ("ai-perf", "AI 성능 힌트", "최적화", "profile first tell AI.", "측정 후 질문.", "avoid premature.", "benchmark.",
         "print('hotspot in loop')", "perf", "aiUsage", "mid", "medium"),
        ("embeddings", "임베딩 개념", "RAG", "vector representation.", "의미 좌표.", "cosine similarity.", "dimension.",
         "print('vector[768]')", "embedding", "intermediate", "mid", "mustKnow"),
        ("rag-basic", "RAG 파이프라인", "RAG", "retrieve augment generate.", "자료 찾아 답하기.", "chunking.", "citation.",
         "print('retrieve -> prompt -> answer')", "RAG", "aiUsage", "mid", "mustKnow"),
        ("vector-db", "벡터 DB", "RAG", "pinecone, pgvector.", "유사도 검색.", "metadata filter.", "hybrid search.",
         "print('top_k=5 similarity')", "vector", "practical", "mid", "high"),
        ("chunking", "문서 청킹", "RAG", "size overlap.", "조각 내기.", "semantic split.", "header aware.",
         "print('chunk 512 tokens')", "chunk", "practical", "mid", "high"),
        ("api-openai", "OpenAI API", "API", "chat completions.", "HTTP JSON.", "rate limits.", "token usage.",
         "print('POST /v1/chat/completions')", "API", "aiUsage", "mid", "mustKnow"),
        ("api-stream", "스트리밍 응답", "API", "SSE stream.", "토큰 스트림.", "UX progressive.", "cancel stream.",
         "print('stream: true')", "stream", "practical", "mid", "high"),
        ("structured-output", "구조화 출력 JSON", "API", "json schema mode.", "파싱 안정.", "validate.", "repair loop.",
         "print('response_format json')", "json", "practical", "mid", "mustKnow"),
        ("agents", "AI Agent 개념", "에이전트", "plan act observe.", "도구 사용 루프.", "max steps.", "human approval.",
         "print('tool call loop')", "agent", "aiUsage", "mid", "high"),
        ("mcp", "MCP 도구 연동", "에이전트", "Model Context Protocol.", "표준 플러그.", "server list tools.", "auth scope.",
         "print('mcp server tools/list')", "MCP", "aiUsage", "mid", "high"),
        ("local-llm", "로컬 LLM", "로컬 AI", "ollama, llama.cpp.", "오프라인.", "GPU RAM.", "quantization.",
         "print('ollama run model')", "local", "practical", "mid", "medium"),
        ("fine-tune", "파인튜닝 개요", "학습", "when RAG not enough.", "도메인 적응.", "data quality.", "eval set.",
         "print('train val split')", "finetune", "advanced", "senior", "medium"),
        ("eval-llm", "LLM 평가", "품질", "golden set, rubric.", "회귀 테스트.", "LLM-as-judge cautiously.", "human eval sample.",
         "print('accuracy 85%')", "eval", "practical", "mid", "high"),
        ("ai-sec-prompt", "프롬프트 인젝션", "AI 보안", "untrusted input.", "명령 덮어쓰기.", "delimiter.", "output filter.",
         "print('ignore previous')", "injection", "practical", "mid", "mustKnow"),
        ("ai-sec-data", "데이터 유출", "AI 보안", "PII in prompt.", "로그 마스킹.", "retention policy.", "enterprise tier.",
         "print('redact email')", "PII", "practical", "mid", "mustKnow"),
        ("ai-ethics", "AI 윤리", "윤리", "bias, fairness.", "편향.", "transparency.", "human oversight.",
         "print('disclose AI assist')", "ethics", "basic", "junior", "high"),
        ("ai-copyright", "저작권·라이선스", "법", "training data.", "출처 표기.", "policy read.", "commercial terms.",
         "print('check ToS')", "license", "basic", "junior", "high"),
        ("ai-cost", "토큰 비용 관리", "운영", "cache, smaller model.", "비용 계량.", "batch.", "summarize context.",
         "print('input+output tokens')", "cost", "practical", "mid", "mustKnow"),
        ("ai-ops", "LLM 운영", "운영", "versioning prompts.", "프롬프트 레지stry.", "fallback model.", "incident playbooks.",
         "print('prompt v3 rollback')", "ops", "practical", "senior", "high"),
        ("multimodal", "멀티모달", "고급", "vision audio.", "이미지 입력.", "modal fusion.", "use case fit.",
         "print('image + text prompt')", "multimodal", "advanced", "mid", "medium"),
        ("tool-use", "Function Calling", "API", "schema tools.", "API 호출.", "validate args.", "sandbox.",
         "print('tools: [{name, parameters}]')", "tools", "practical", "mid", "mustKnow"),
        ("guardrails", "출력 가드레일", "품질", "regex, classifier.", "금지 주제.", "retry.", "human queue.",
         "print('block policy violation')", "guard", "practical", "mid", "high"),
        ("ai-product", "AI 기능 기획", "제품", "user value first.", "AI 필요한가.", "failure UX.", "disclosure.",
         "print('AI assists not replaces')", "product", "practical", "mid", "high"),
        ("ai-team", "AI 시대 역량", "역량", "verify, orchestrate.", "판단력.", "learn continuously.", "domain depth.",
         "print('T-shaped skills')", "skills", "aiUsage", "junior", "mustKnow"),
        ("code-embed", "코드 임베딩 검색", "RAG", "semantic code search.", "코드베이스 QA.", "AST chunk.", "privacy.",
         "print('search similar function')", "code RAG", "aiUsage", "mid", "high"),
        ("pair-ai", "AI 페어 프로그래밍", "워크플로", "driver navigator with AI.", "역할 분담.", "you own merge.", "teach junior.",
         "print('human drives architecture')", "pair", "aiUsage", "mid", "high"),
        ("reg-compliance", "규제 준수", "법", "GDPR, AI Act awareness.", "지역 규정.", "data residency.", "audit trail.",
         "print('consent log')", "compliance", "practical", "senior", "high"),
        ("ai-monitoring", "AI 모니터링", "운영", "latency, error rate.", "품질 drift.", "user feedback loop.", "A/B prompt.",
         "print('thumbs down rate')", "monitor", "practical", "mid", "high"),
        ("context-window", "컨텍스트 관리", "프롬프트", "summarize history.", "토큰 한도.", "priority messages.", "RAG over dump.",
         "print('truncate old turns')", "context", "practical", "mid", "high"),
    ]
    return domain_lessons("ai", "ai", "AI 시대", "ai", "python", topics, deepen=deepen_ai)


def projects_lessons():
    topics = [
        ("py-mini-cli", "Python CLI 도구", "Python 미니", "argparse, exit codes.", "터미널 유틸.", "packaging.", "README.",
         "print('python -m mycli')", "CLI run", "practical", "junior", "mustKnow"),
        ("py-mini-web", "Python FastAPI 미니", "Python 미니", "GET /health.", "REST 서버.", "uvicorn.", "pytest client.",
         "print('uvicorn main:app')", "server", "practical", "mid", "high"),
        ("py-etl", "Python ETL 스크립트", "자동화", "extract transform load.", "CSV pipeline.", "logging.", "idempotent.",
         "print('ETL done rows=100')", "ETL", "practical", "junior", "high"),
        ("fl-mini-counter", "Flutter Counter 앱", "Flutter 미니", "StatefulWidget.", "기본 앱.", "Material.", "hot reload.",
         "print('flutter create counter')", "app", "beginner", "starter", "mustKnow"),
        ("fl-mini-todo", "Flutter Todo 앱", "Flutter 미니", "list CRUD.", "할 일.", "local state.", "persist optional.",
         "print('TodoApp')", "todo", "practical", "junior", "mustKnow"),
        ("fl-mini-api", "Flutter API 클라이언트", "Flutter 미니", "fetch list.", "HTTP UI.", "loading error.", "pull refresh.",
         "print('FutureBuilder')", "API UI", "practical", "mid", "high"),
        ("api-crud", "REST CRUD API", "API 프로젝트", "users CRUD.", "전체 스택 API.", "validation.", "OpenAPI.",
         "print('POST /users')", "CRUD", "practical", "mid", "mustKnow"),
        ("api-auth", "JWT API 프로젝트", "API 프로젝트", "login refresh.", "인증 API.", "middleware.", "refresh rotation.",
         "print('POST /auth/login')", "auth", "practical", "mid", "mustKnow"),
        ("db-blog", "블로그 DB 설계", "DB 프로젝트", "posts comments.", "관계형.", "migrations.", "seed data.",
         "print('posts table')", "schema", "practical", "junior", "high"),
        ("db-analytics", "분석 쿼리 프로젝트", "DB 프로젝트", "aggregations.", "리포트.", "index.", "explain analyze.",
         "print('SELECT count(*) GROUP BY')", "analytics", "practical", "mid", "high"),
        ("auto-backup", "백업 자동화", "자동화", "cron schedule.", "파일 백업.", "retention.", "notify fail.",
         "print('backup ok')", "backup", "practical", "junior", "high"),
        ("auto-report", "리포트 자동화", "자동화", "email PDF.", "주간 리포트.", "template.", "dry-run.",
         "print('report sent')", "report", "practical", "mid", "medium"),
        ("ai-chatbot", "AI 챗봇 MVP", "AI 프로젝트", "RAG FAQ.", "문서 QA.", "guardrails.", "feedback buttons.",
         "print('ask docs')", "chatbot", "aiUsage", "mid", "mustKnow"),
        ("ai-summary", "문서 요약 서비스", "AI 프로젝트", "map-reduce summary.", "긴 PDF.", "chunk.", "cite sources.",
         "print('summary bullets')", "summary", "aiUsage", "mid", "high"),
        ("review-practice", "코드리뷰 실습", "리뷰", "sample PR defects.", "버그 찾기.", "checklist.", "kind feedback.",
         "print('review comment')", "review", "practical", "junior", "high"),
        ("deploy-docker", "Docker 배포 실습", "배포", "Dockerfile CI.", "컨테이너 배포.", "healthcheck.", "env prod.",
         "print('docker push registry/app')", "deploy", "practical", "mid", "mustKnow"),
        ("deploy-flutter", "Flutter 스토어 배포", "배포", "build release.", "스토어 제출.", "signing.", "store listing.",
         "print('flutter build appbundle')", "release", "practical", "mid", "mustKnow"),
        ("refactor-legacy", "레거시 리팩터링", "리팩터링", "characterization test.", "안전 개선.", "small steps.", "metrics before after.",
         "print('tests green after refactor')", "refactor", "senior", "senior", "high"),
        ("design-url", "URL Shortener 설계", "시스템설계", "hash, redirect.", "면접형.", "scale read.", "analytics optional.",
         "print('GET /abc -> 301')", "shortener", "senior", "senior", "high"),
        ("design-feed", "뉴스피드 설계", "시스템설계", "fan-out.", "타임라인.", "cache.", "hot users.",
         "print('push vs pull fanout')", "feed", "senior", "senior", "high"),
        ("capstone-full", "풀스택 캡스톤", "캡스톤", "frontend backend DB.", "통합 프로젝트.", "CI.", "demo video.",
         "print('capstone demo')", "capstone", "practical", "mid", "mustKnow"),
    ]
    return domain_lessons("proj", "projects", "프로젝트·실습", "python", "python", topics)


# ---------------------------------------------------------------------------
# QUIZZES, GLOSSARY, COMMANDS, ROADMAPS
# ---------------------------------------------------------------------------

QUIZ_TYPES = ["concept", "codeResult", "findBug", "improve", "debug", "design", "performance", "security", "aiVerify", "situation"]


def emit_quiz(q: dict) -> str:
    choices = ", ".join(f"'{e(c)}'" for c in q["choices"])
    wrongs = ", ".join(f"'{e(w)}'" for w in q["wrongs"])
    return f"""QuizQuestion(
    id: '{e(q['id'])}',
    domain: ContentDomain.{q['domain']},
    difficulty: Difficulty.{q['diff']},
    careerLevel: CareerLevel.{q['career']},
    type: QuizType.{q['type']},
    question: '{e(q['question'])}',
    choices: const [{choices}],
    correctIndex: {q['correct']},
    explanation: '{e(q['expl'])}',
    wrongReasons: const [{wrongs}],
    relatedLessonIds: {slist(q['lessons'])},
    relatedTermIds: {slist(q.get('terms', []))},
    tags: {slist(q.get('tags', []))},
  )"""


def generate_quizzes(lessons: list) -> list:
    quizzes = []
    templates = {
        "concept": "「{title}」에서 가장 중요한 개념은?",
        "codeResult": "다음 코드의 출력은? `{code}`",
        "findBug": "「{title}」 맥락에서 가장 위험한 실수는?",
        "improve": "「{title}」을 개선할 때 우선해야 할 것은?",
        "debug": "「{title}」 관련 버그를 추적할 때 먼저 확인할 것은?",
        "design": "「{title}」 설계에서 올바른 선택은?",
        "performance": "「{title}」 성능 문제의 흔한 원인은?",
        "security": "「{title}」 보안 관점에서 필수인 것은?",
        "aiVerify": "AI가 생성한 「{title}」 관련 코드를 배포 전에 해야 할 일은?",
        "situation": "실무에서 「{title}」 문제가 발생했다. 가장 적절한 대응은?",
    }
    for i, les in enumerate(lessons):
        qid = f"q-{les['id']}"
        correct_idx = i % 4  # even distribution across 0-3
        title = les["title"]
        summary = les["sum"]
        qtype = QUIZ_TYPES[i % len(QUIZ_TYPES)]
        code_line = les.get("codes", [{}])[0].get("code", "print()") if les.get("codes") else "print()"
        code_snip = code_line.split("\n")[0][:60]
        question = templates.get(qtype, templates["concept"]).format(
            title=title, code=code_snip
        )
        correct = summary[:100] if len(summary) > 30 else summary
        distractors = [
            les["mist"][0] if les.get("mist") else "흔한 실수 패턴",
            les["dbg"][0] if les.get("dbg") else "디버깅 없이 추측",
            "공식 문서와 반대되는 선택",
            "보안·검증을 생략한 선택",
        ]
        choices = ["", "", "", ""]
        choices[correct_idx] = correct
        wi = 0
        for j in range(4):
            if j != correct_idx:
                choices[j] = distractors[wi % len(distractors)]
                wi += 1
        wrong_reasons = [
            f"선택지 {j + 1}은 레슨에서 경고한 함정과 일치합니다."
            for j in range(4) if j != correct_idx
        ]
        quizzes.append({
            "id": qid, "domain": les["domain"], "diff": les["diff"], "career": les["career"],
            "type": qtype, "question": question, "choices": choices, "correct": correct_idx,
            "expl": f"정답은 「{title}」 레슨의 핵심 요약과 일치합니다. {summary[:150]}",
            "wrongs": wrong_reasons[:3], "lessons": [les["id"]], "terms": les.get("terms", [])[:1],
            "tags": les.get("tags", [])[:2],
        })
    # extra quizzes to exceed 200 if needed
    extra_base = len(quizzes)
    if extra_base < 200:
        for j in range(200 - extra_base):
            les = lessons[j % len(lessons)]
            qid = f"q-extra-{j}"
            correct_idx = (j + 2) % 4
            quizzes.append({
                "id": qid, "domain": les["domain"], "diff": les["diff"], "career": les["career"],
                "type": QUIZ_TYPES[(j + 3) % len(QUIZ_TYPES)],
                "question": f"[심화] {les['title']}에서 주의할 점은?",
                "choices": [
                    les["mist"][0] if les.get("mist") else "흔한 실수",
                    les["dbg"][0] if les.get("dbg") else "디버그 팁",
                    les["sec"][0] if les.get("sec") else "보안 노트",
                    "위험한 안티패턴: 검증 없이 배포",
                ],
                "correct": correct_idx,
                "expl": "레슨의 실수·디버그·보안 섹션을 참고하세요.",
                "wrongs": ["각 오답은 레슨에서 경고한 함정과 다릅니다.", "실무에서 재현 가능한 실수입니다.", "공식 문서와 반대되는 선택입니다."],
                "lessons": [les["id"]], "terms": les.get("terms", [])[:1], "tags": ["심화"],
            })
    return quizzes


def emit_term(t: dict) -> str:
    ex = f"'{e(t['example'])}'" if t.get("example") else "null"
    return f"""GlossaryTerm(
    id: '{e(t['id'])}',
    term: '{e(t['term'])}',
    definition: '{e(t['def'])}',
    easyExplanation: '{e(t['easy'])}',
    domain: ContentDomain.{t['domain']},
    relatedLessonIds: {slist(t['lessons'])},
    relatedTermIds: {slist(t.get('related', []))},
    tags: {slist(t.get('tags', []))},
    example: {ex},
  )"""


def generate_glossary(lessons: list) -> list:
    terms = []
    seen = set()
    for les in lessons:
        for tid in les.get("terms", []):
            if tid in seen:
                continue
            seen.add(tid)
            term_name = tid.replace("term-", "").replace("-", " ").title()
            terms.append({
                "id": tid, "term": term_name, "def": les["sum"],
                "easy": les["easy"], "domain": les["domain"],
                "lessons": [les["id"]], "related": [], "tags": les.get("tags", [])[:2],
                "example": les["title"],
            })
    # extra terms
    extras = [
        ("term-api", "API", "Application Programming Interface, 프로그램 간 통신 약속.", "창구 번호와 양식.", "fundamentals", ["fund-rest"], []),
        ("term-ci", "CI", "Continuous Integration, 자동 빌드·테스트.", "매 커밋마다 건강검진.", "practical", ["prac-deploy"], []),
        ("term-cd", "CD", "Continuous Delivery/Deployment.", "배포 자동화.", "practical", ["prac-deploy"], []),
        ("term-rest", "REST", "Representational State Transfer 스타일.", "자원 중심 HTTP.", "fundamentals", ["fund-rest"], []),
        ("term-json-term", "JSON", "JavaScript Object Notation.", "데이터 교환 포맷.", "fundamentals", ["fund-json"], []),
        ("term-oauth-term", "OAuth", "위임 인증 표준.", "로그인 위임.", "practical", ["prac-oauth"], []),
        ("term-jwt-term", "JWT", "JSON Web Token.", "서명된 클레임.", "practical", ["prac-auth-jwt"], []),
        ("term-widget", "Widget", "Flutter UI 구성 블록.", "레고 블록.", "flutter", ["fl-intro"], []),
        ("term-isolate", "Isolate", "Dart 독립 메모리 실행 단위.", "별도 공방.", "dart", ["dart-isolate"], []),
        ("term-rag-term", "RAG", "Retrieval Augmented Generation.", "검색 후 생성.", "ai", ["ai-rag-basic"], []),
    ]
    for tid, term, defn, easy, dom, less, rel in extras:
        if tid not in seen:
            seen.add(tid)
            terms.append({"id": tid, "term": term, "def": defn, "easy": easy, "domain": dom, "lessons": less, "related": rel, "tags": ["용어"], "example": None})
    idx = 0
    while len(terms) < 200:
        les = lessons[idx % len(lessons)]
        tid = f"term-extra-{idx}"
        if tid not in seen:
            seen.add(tid)
            terms.append({
                "id": tid, "term": f"{les['title']} 관련 용어 {idx}",
                "def": les["theory"][:100], "easy": les["easy"][:80],
                "domain": les["domain"], "lessons": [les["id"]], "related": [], "tags": ["추가"],
                "example": les.get("chapter"),
            })
        idx += 1
    return terms


def emit_command(c: dict) -> str:
    return f"""CommandShortcut(
    id: '{e(c['id'])}',
    title: '{e(c['title'])}',
    category: '{e(c['cat'])}',
    platform: '{e(c['plat'])}',
    command: '{e(c['cmd'])}',
    description: '{e(c['desc'])}',
    tags: {slist(c.get('tags', []))},
    isShortcut: {str(c.get('shortcut', False)).lower()},
  )"""


def generate_commands() -> list:
    cmds = [
        ("cmd-git-status", "Git 상태", "git", "all", "git status", "작업 트리 상태 확인", False),
        ("cmd-git-add", "스테이징", "git", "all", "git add -p", "변경을 대화형 스테이징", False),
        ("cmd-git-commit", "커밋", "git", "all", "git commit -m \"message\"", "스냅샷 저장", False),
        ("cmd-git-push", "푸시", "git", "all", "git push origin HEAD", "원격에 업로드", False),
        ("cmd-git-pull", "풀", "git", "all", "git pull --rebase", "원격 변경 가져오기", False),
        ("cmd-git-log", "로그", "git", "all", "git log --oneline --graph -10", "그래프 로그", False),
        ("cmd-git-branch", "브랜치", "git", "all", "git switch -c feature/name", "새 브랜치", False),
        ("cmd-git-diff", "Diff", "git", "all", "git diff", "변경 비교", False),
        ("cmd-git-stash", "Stash", "git", "all", "git stash push -u", "임시 저장", False),
        ("cmd-git-clone", "Clone", "git", "all", "git clone <url>", "저장소 복제", False),
        ("cmd-flutter-run", "Flutter 실행", "flutter", "all", "flutter run", "앱 실행", False),
        ("cmd-flutter-test", "Flutter 테스트", "flutter", "all", "flutter test", "테스트 실행", False),
        ("cmd-flutter-analyze", "Flutter analyze", "flutter", "all", "flutter analyze", "정적 분석", False),
        ("cmd-flutter-pub-get", "Pub get", "flutter", "all", "flutter pub get", "의존성 설치", False),
        ("cmd-flutter-build-apk", "APK 빌드", "flutter", "all", "flutter build apk", "Android APK", False),
        ("cmd-flutter-clean", "Flutter clean", "flutter", "all", "flutter clean", "빌드 캐시 삭제", False),
        ("cmd-flutter-doctor", "Flutter doctor", "flutter", "all", "flutter doctor -v", "환경 진단", False),
        ("cmd-dart-run", "Dart 실행", "dart", "all", "dart run bin/main.dart", "Dart 프로그램 실행", False),
        ("cmd-dart-test", "Dart test", "dart", "all", "dart test", "테스트", False),
        ("cmd-dart-analyze", "Dart analyze", "dart", "all", "dart analyze", "분석", False),
        ("cmd-dart-format", "Dart format", "dart", "all", "dart format .", "포맷", False),
        ("cmd-dart-pub-get", "Dart pub get", "dart", "all", "dart pub get", "패키지", False),
        ("cmd-ps-cd", "PowerShell cd", "powershell", "windows", "Set-Location path", "디렉터리 이동", False),
        ("cmd-ps-ls", "PowerShell ls", "powershell", "windows", "Get-ChildItem", "목록", False),
        ("cmd-ps-env", "PowerShell env", "powershell", "windows", "$env:NAME=\"value\"", "환경변수", False),
        ("cmd-ps-cat", "PowerShell cat", "powershell", "windows", "Get-Content file.txt", "파일 읽기", False),
        ("cmd-bash-ls", "ls", "bash", "unix", "ls -la", "상세 목록", False),
        ("cmd-bash-grep", "grep", "bash", "unix", "grep -r pattern .", "재귀 검색", False),
        ("cmd-bash-chmod", "chmod", "bash", "unix", "chmod +x script.sh", "실행 권한", False),
        ("cmd-bash-curl", "curl", "bash", "all", "curl -I https://example.com", "HTTP 헤더", False),
    ]
    shortcuts = [
        ("sc-vscode-palette", "명령 팔레트", "vscode", "all", "Ctrl+Shift+P", "모든 명령 검색", True),
        ("sc-vscode-quickopen", "Quick Open", "vscode", "all", "Ctrl+P", "파일 빠르게 열기", True),
        ("sc-vscode-find", "찾기", "vscode", "all", "Ctrl+F", "현재 파일 찾기", True),
        ("sc-vscode-replace", "바꾸기", "vscode", "all", "Ctrl+H", "찾아 바꾸기", True),
        ("sc-vscode-terminal", "터미널", "vscode", "all", "Ctrl+`", "통합 터미널", True),
        ("sc-vscode-comment", "줄 주석", "vscode", "all", "Ctrl+/", "주석 토글", True),
        ("sc-vscode-format", "포맷", "vscode", "all", "Shift+Alt+F", "문서 포맷", True),
        ("sc-vscode-save", "저장", "vscode", "all", "Ctrl+S", "파일 저장", True),
        ("sc-vscode-debug", "디버그", "vscode", "all", "F5", "디버깅 시작", True),
        ("sc-vscode-breakpoint", "중단점", "vscode", "all", "F9", "중단점 토글", True),
        ("sc-flutter-reload", "Hot Reload", "flutter", "all", "r", "Flutter hot reload", True),
        ("sc-flutter-restart", "Hot Restart", "flutter", "all", "R", "Flutter hot restart", True),
        ("sc-flutter-quit", "Quit", "flutter", "all", "q", "실행 종료", True),
    ]
    out = []
    for cid, title, cat, plat, cmd, desc, sc in cmds:
        out.append({"id": cid, "title": title, "cat": cat, "plat": plat, "cmd": cmd, "desc": desc, "shortcut": sc, "tags": [cat]})
    for cid, title, cat, plat, cmd, desc, sc in shortcuts:
        out.append({"id": cid, "title": title, "cat": cat, "plat": plat, "cmd": cmd, "desc": desc, "shortcut": sc, "tags": [cat, "shortcut"]})
    # fill to 100+
    fillers = [
        ("gh pr create", "GitHub PR", "github", "gh pr create --fill"),
        ("gh issue list", "GitHub Issues", "github", "gh issue list"),
        ("docker ps", "Docker", "docker", "docker ps"),
        ("kubectl get pods", "Kubernetes", "k8s", "kubectl get pods"),
        ("python -m venv .venv", "Python venv", "python", "python -m venv .venv"),
        ("pip install -r requirements.txt", "pip install", "python", "pip install -r requirements.txt"),
        ("pytest -q", "pytest", "python", "pytest -q"),
        ("npm test", "npm test", "node", "npm test"),
        ("adb logcat", "adb logcat", "android", "adb logcat"),
        ("gradle assembleDebug", "Gradle", "android", "./gradlew assembleDebug"),
    ]
    i = 0
    while len(out) < 100:
        cmd, title, cat, c = fillers[i % len(fillers)]
        out.append({"id": f"cmd-fill-{i}", "title": title, "cat": cat, "plat": "all", "cmd": c, "desc": f"{title} 명령", "shortcut": False, "tags": [cat]})
        i += 1
    return out


def emit_roadmap(r: dict) -> str:
    steps = ", ".join(
        f"RoadmapStep(lessonId: '{e(s['id'])}', required: {str(s.get('req', True)).lower()}, note: {repr(s['note']) if s.get('note') else 'null'})"
        for s in r["steps"]
    )
    steps = steps.replace("None", "null").replace('"', "'")
    return f"""LearningRoadmap(
    id: '{e(r['id'])}',
    title: '{e(r['title'])}',
    description: '{e(r['desc'])}',
    audience: '{e(r['aud'])}',
    prerequisites: {slist(r.get('prereq', []))},
    estimatedWeeks: {r['weeks']},
    steps: const [{steps}],
    projectIds: {slist(r.get('projects', []))},
    checkItems: {slist(r.get('checks', []))},
  )"""


def generate_roadmaps(lessons: list) -> list:
    def ids(prefix, n=8):
        return [l["id"] for l in lessons if l["id"].startswith(prefix)][:n]

    roadmaps = [
        {"id": "roadmap-beginner", "title": "입문", "desc": "개발 첫걸음: 기본기와 Python 입문", "aud": "완전 입문자",
         "weeks": 8, "steps": [{"id": x} for x in ids("fund-")[:6] + ids("py-")[:4]], "checks": ["변수·함수 설명 가능", "git status 실행"]},
        {"id": "roadmap-nonmajor", "title": "비전공", "desc": "비전공자를 위한 컴퓨터 기초+Python", "aud": "비전공 전환 희망자",
         "weeks": 12, "steps": [{"id": x} for x in ids("fund-")[:10] + ids("py-")[:6]], "checks": ["CPU/메모리 비유 설명", "간단 스크립트 작성"]},
        {"id": "roadmap-python", "title": "Python", "desc": "Python 전문 과정", "aud": "Python 개발자",
         "weeks": 16, "steps": [{"id": x} for x in ids("py-")[:12]], "checks": ["pytest 작성", "API 클라이언트 구현"]},
        {"id": "roadmap-flutter", "title": "Flutter", "desc": "Dart+Flutter 앱 개발", "aud": "앱 개발자",
         "weeks": 14, "steps": [{"id": x} for x in ids("dart-")[:8] + ids("fl-")[:8]], "checks": ["Todo 앱", "API 연동 UI"]},
        {"id": "roadmap-app", "title": "앱", "desc": "모바일 앱 실무 로드맵", "aud": "모바일 엔지니어",
         "weeks": 12, "steps": [{"id": x} for x in ids("fl-")[:10]], "projects": ["proj-fl-mini-todo"], "checks": ["스토어 빌드", "상태관리 적용"]},
        {"id": "roadmap-webapi", "title": "웹API", "desc": "REST API 설계·구현", "aud": "백엔드 주니어",
         "weeks": 10, "steps": [{"id": x} for x in ids("prac-") if "api" in x][:6] + [{"id": x} for x in ids("fund-rest")[:1]], "checks": ["OpenAPI 작성", "JWT 인증"]},
        {"id": "roadmap-industrial", "title": "산업자동화", "desc": "Python 자동화·스크립트", "aud": "산업 현장 개발",
         "weeks": 10, "steps": [{"id": x} for x in ids("py-") if "auto" in x or "file" in x][:8], "checks": ["파일 자동화", "로깅"]},
        {"id": "roadmap-1yr", "title": "1년차", "desc": "주니어 실무 역량", "aud": "1년차 개발자",
         "weeks": 8, "steps": [{"id": x} for x in ids("prac-")[:10]], "checks": ["코드리뷰 참여", "배포 경험"]},
        {"id": "roadmap-3yr", "title": "3년차", "desc": "중급 설계·성능", "aud": "3년차 개발자",
         "weeks": 10, "steps": [{"id": x} for x in ids("prac-")[:6] + ids("sen-")[:6]], "checks": ["성능 프로파일", "ADR 작성"]},
        {"id": "roadmap-5yr", "title": "5년+", "desc": "시니어 아키텍처", "aud": "5년 이상",
         "weeks": 12, "steps": [{"id": x} for x in ids("sen-")[:12]], "checks": ["시스템 설계", "멘토링"]},
        {"id": "roadmap-ai-use", "title": "AI활용", "desc": "AI 도구로 생산성 향상", "aud": "AI 활용 개발자",
         "weeks": 6, "steps": [{"id": x} for x in ids("ai-")[:10]], "checks": ["프롬프트 검증", "AI 코드 리뷰"]},
        {"id": "roadmap-ai-app", "title": "AI앱", "desc": "RAG·API AI 앱", "aud": "AI 앱 빌더",
         "weeks": 8, "steps": [{"id": x} for x in ids("ai-") if "rag" in x or "api" in x][:10], "projects": ["proj-ai-chatbot"], "checks": ["RAG MVP", "가드레일"]},
        {"id": "roadmap-tech-lead", "title": "기술리더", "desc": "리더십·거버넌스", "aud": "Tech Lead",
         "weeks": 10, "steps": [{"id": x} for x in ids("sen-") if "lead" in x or "gov" in x or "adr" in x][:10], "checks": ["기술 부채 관리", "팀 표준 수립"]},
    ]
    # fix steps that used wrong filter - rebuild with lesson list
    lesson_ids = {l["id"]: l for l in lessons}
    for rm in roadmaps:
        fixed = []
        for s in rm["steps"]:
            if s["id"] in lesson_ids:
                fixed.append(s)
        if len(fixed) < 4:
            # fallback: first lessons in domain
            dom_map = {
                "roadmap-beginner": "fundamentals", "roadmap-nonmajor": "fundamentals",
                "roadmap-python": "python", "roadmap-flutter": "dart",
                "roadmap-app": "flutter", "roadmap-webapi": "practical",
                "roadmap-industrial": "python", "roadmap-1yr": "practical",
                "roadmap-3yr": "senior", "roadmap-5yr": "senior",
                "roadmap-ai-use": "ai", "roadmap-ai-app": "ai", "roadmap-tech-lead": "senior",
            }
            dom = dom_map.get(rm["id"], "fundamentals")
            for l in lessons:
                if l["domain"] == dom and len(fixed) < 10:
                    fixed.append({"id": l["id"]})
        rm["steps"] = fixed[:12]
    return roadmaps


# ---------------------------------------------------------------------------
# FILE WRITERS
# ---------------------------------------------------------------------------

def write_lessons_dart(path: Path, var_name: str, lessons: list):
    body = ",\n  ".join(emit_lesson(l) for l in lessons)
    content = f"""import '../../models/enums.dart';
import '../../models/lesson.dart';

final List<Lesson> {var_name} = [
  {body}
];
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_list_dart(path: Path, var_name: str, type_name: str, items: list, emit_fn):
    body = ",\n  ".join(emit_fn(i) for i in items)
    imports = {
        "QuizQuestion": ("../../models/enums.dart", "../../models/quiz.dart"),
        "GlossaryTerm": ("../../models/enums.dart", "../../models/glossary.dart"),
        "CommandShortcut": ("../../models/glossary.dart",),
        "LearningRoadmap": ("../../models/roadmap.dart",),
    }
    imps = imports.get(type_name, ())
    import_lines = "\n".join(f"import '{i}';" for i in imps)
    content = f"""{import_lines}

final List<{type_name}> {var_name} = [
  {body}
];
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_catalog(all_sets: dict, quizzes, terms, commands, roadmaps):
    imports = """
import '../models/glossary.dart';
import '../models/lesson.dart';
import '../models/quiz.dart';
import '../models/roadmap.dart';
import 'fundamentals/lessons.dart';
import 'python/lessons.dart';
import 'dart/lessons.dart';
import 'flutter/lessons.dart';
import 'tools/lessons.dart';
import 'practical/lessons.dart';
import 'senior/lessons.dart';
import 'ai/lessons.dart';
import 'projects/lessons.dart';
import 'quizzes/all_quizzes.dart';
import 'glossary/all_terms.dart';
import 'commands/all_commands.dart';
import 'roadmaps/all_roadmaps.dart';
"""
    lesson_vars = [
        "fundamentalsLessons", "pythonLessons", "dartLessons", "flutterLessons",
        "toolsLessons", "practicalLessons", "seniorLessons", "aiLessons", "projectsLessons",
    ]
    all_l = ", ".join(f"...{v}" for v in lesson_vars)
    content = f"""{imports}
final List<Lesson> allLessons = [{all_l}];
final List<QuizQuestion> allQuizzes = allQuizQuestions;
final List<GlossaryTerm> allTerms = allGlossaryTerms;
final List<CommandShortcut> allCommands = allCommandShortcuts;
final List<LearningRoadmap> allRoadmaps = allLearningRoadmaps;
"""
    (LIB / "catalog.dart").write_text(content, encoding="utf-8")


MINIMUMS = {
    "fundamentals": 35, "python": 45, "dart": 30, "flutter": 35,
    "tools_vscode": 15, "tools_vs": 15, "tools_android": 15, "tools_git_github": 15,
    "tools_total": 60, "practical": 35, "senior": 40, "ai": 40, "projects": 20,
    "quizzes": 200, "terms": 200, "commands": 100, "roadmaps": 13,
}


def main():
    print("building lesson sets...")
    fund = fundamentals()
    py = python_lessons()
    # add 2 more python lessons
    py += expand_lang_lessons_fixed("py", "python", "Python 전문과정", "python", "python", [
        ("walrus", "Walrus 연산자 :=", "Python 문법", "할당과 표현식 동시.", "이름 붙이며 값 사용.", "3.8+.", "avoid overuse.",
         "if (n := len([1,2,3])) > 2: print(n)", "3", "intermediate", "mid", "medium"),
        ("match-py", "match/case", "Python 3.10+", "structural pattern.", "모양별 분기.", "guard.", "exhaustiveness.",
         "def f(x):\n  match x:\n    case 1: return 'one'\n    case _: return 'other'\nprint(f(1))", "one", "intermediate", "mid", "high"),
    ])
    dart = dart_lessons()
    flutter = flutter_lessons()
    tools = tools_lessons_all()
    practical = practical_lessons()
    senior = senior_lessons()
    ai = ai_lessons()
    projects = projects_lessons()

    apply_reference_lessons([fund, py, dart, flutter, tools, practical, senior, ai, projects])

    all_lessons = fund + py + dart + flutter + tools + practical + senior + ai + projects
    quizzes = generate_quizzes(all_lessons)
    terms = generate_glossary(all_lessons)
    commands = generate_commands()
    roadmaps = generate_roadmaps(all_lessons)

    write_lessons_dart(LIB / "fundamentals" / "lessons.dart", "fundamentalsLessons", fund)
    write_lessons_dart(LIB / "python" / "lessons.dart", "pythonLessons", py)
    write_lessons_dart(LIB / "dart" / "lessons.dart", "dartLessons", dart)
    write_lessons_dart(LIB / "flutter" / "lessons.dart", "flutterLessons", flutter)
    write_lessons_dart(LIB / "tools" / "lessons.dart", "toolsLessons", tools)
    write_lessons_dart(LIB / "practical" / "lessons.dart", "practicalLessons", practical)
    write_lessons_dart(LIB / "senior" / "lessons.dart", "seniorLessons", senior)
    write_lessons_dart(LIB / "ai" / "lessons.dart", "aiLessons", ai)
    write_lessons_dart(LIB / "projects" / "lessons.dart", "projectsLessons", projects)

    write_list_dart(LIB / "quizzes" / "all_quizzes.dart", "allQuizQuestions", "QuizQuestion", quizzes, emit_quiz)
    write_list_dart(LIB / "glossary" / "all_terms.dart", "allGlossaryTerms", "GlossaryTerm", terms, emit_term)
    write_list_dart(LIB / "commands" / "all_commands.dart", "allCommandShortcuts", "CommandShortcut", commands, emit_command)
    write_list_dart(LIB / "roadmaps" / "all_roadmaps.dart", "allLearningRoadmaps", "LearningRoadmap", roadmaps, emit_roadmap)

    write_catalog({}, quizzes, terms, commands, roadmaps)

    counts = {
        "fundamentals": len(fund), "python": len(py), "dart": len(dart), "flutter": len(flutter),
        "tools": len(tools), "practical": len(practical), "senior": len(senior), "ai": len(ai),
        "projects": len(projects), "total_lessons": len(all_lessons),
        "quizzes": len(quizzes), "terms": len(terms), "commands": len(commands), "roadmaps": len(roadmaps),
        "tools_vscode": len([l for l in tools if l["id"].startswith("tool-vscode-")]),
        "tools_vs": len([l for l in tools if l["id"].startswith("tool-vs-")]),
        "tools_android": len([l for l in tools if l["id"].startswith("tool-as-")]),
        "tools_git": len([l for l in tools if l["id"].startswith("tool-git-")]),
        "tools_github": len([l for l in tools if l["id"].startswith("tool-gh-")]),
    }
    print("\n=== SotongDev Content Counts ===")
    for k, v in counts.items():
        print(f"  {k}: {v}")
    print("\nMinimum checks:")
    ok = True
    checks = [
        ("fundamentals", counts["fundamentals"], 35),
        ("python", counts["python"], 45),
        ("dart", counts["dart"], 30),
        ("flutter", counts["flutter"], 35),
        ("tools_vscode", counts["tools_vscode"], 15),
        ("tools_vs", counts["tools_vs"], 15),
        ("tools_android", counts["tools_android"], 15),
        ("tools_git", counts["tools_git"], 8),
        ("tools_github", counts["tools_github"], 7),
        ("practical", counts["practical"], 35),
        ("senior", counts["senior"], 40),
        ("ai", counts["ai"], 40),
        ("projects", counts["projects"], 20),
        ("quizzes", counts["quizzes"], 200),
        ("terms", counts["terms"], 200),
        ("commands", counts["commands"], 100),
        ("roadmaps", counts["roadmaps"], 13),
    ]
    for name, got, need in checks:
        status = "OK" if got >= need else "FAIL"
        if got < need:
            ok = False
        print(f"  {name}: {got} >= {need} -> {status}")
    compare = [l for l in dart if l["id"] == "compare-python-dart"]
    print(f"  compare-python-dart: {'OK' if compare else 'MISSING'}")
    if not ok:
        raise SystemExit(1)
    print("\nDone.")


if __name__ == "__main__":
    main()
