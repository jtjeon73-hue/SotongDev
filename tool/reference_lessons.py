# -*- coding: utf-8 -*-
"""Hand-crafted reference lessons — quality bar for phase-2 deepening."""
from __future__ import annotations

from deepen_content import enrich_code

REVIEWED = "2026-07-22"


def _patch_code(c: dict, **meta) -> dict:
    c = dict(c)
    for k, v in meta.items():
        if k == "ex_type":
            c["ex_type"] = v
        elif k == "run_method":
            c["run_method"] = v
        elif k == "ver_status":
            c["ver_status"] = v
    return c


def _code(cid, lang, body, out, *, title=None, expl=None, ver=None, fn=None, bad=False, lesson_id=None):
    c = {
        "id": cid,
        "lang": lang,
        "code": body.strip(),
        "out": out.strip(),
        "title": title,
        "expl": expl,
        "ver": ver,
        "fn": fn,
        "bad": bad,
    }
    return enrich_code(c, lesson_id or cid.rsplit("-", 1)[0])


def fund_cpu() -> dict:
    lid = "fund-cpu"
    demo = '''"""cpu_cycle_demo.py — CPU-bound loop (결과는 항상 동일)"""
def sum_upto(n: int) -> int:
    total = 0
    for i in range(n):
        total += i  # 매 반복: fetch 덧셈 명령 실행
    return total

if __name__ == "__main__":
    n = 10_000
    result = sum_upto(n)
    print(f"result={result} iterations={n}")'''

    timing = '''import time

def busy(n: int) -> int:
    s = 0
    for i in range(n):
        s += i
    return s

n = 200_000
t0 = time.perf_counter()
v = busy(n)
ms = (time.perf_counter() - t0) * 1000
print(f"value={v} elapsed_ms={ms:.2f}")'''

    bad = '''# 나쁜 예: 클럭(GHz) 숫자만 보고 성능 판단
ghz = 3.2
print(f"this CPU is {ghz}GHz so it is always fast")'''

    good = '''import time

def work(n: int) -> tuple[int, float]:
    t0 = time.perf_counter()
    total = sum(i for i in range(n))
    elapsed = time.perf_counter() - t0
    return total, elapsed

total, sec = work(100_000)
print(f"total={total} seconds={sec:.4f}")'''

    return {
        "id": lid,
        "domain": "fundamentals",
        "course": "개발자 기본지식",
        "chapter": "컴퓨터 기본구조",
        "section": "CPU와 명령 실행 사이클",
        "title": "CPU와 명령 실행 사이클",
        "diff": "beginner",
        "career": "starter",
        "imp": "mustKnow",
        "mins": 45,
        "src": "os",
        "obj": [
            "Fetch-Decode-Execute 사이클과 PC·IR·레지스터 역할 설명",
            "클럭·IPC·캐시 미스·분기 예측이 체감 성능에 미치는 영향 분석",
            "CPU-bound 코드를 측정하고 개선 방향을 제시",
        ],
        "sum": "CPU는 명령을 Fetch→Decode→Execute로 처리하며, 클럭만으로 성능을 판단할 수 없고 IPC·메모리·분기 패턴이 함께 작용한다.",
        "easy": "CPU는 주방장처럼 레시피(명령)를 읽고(Fetch), 해석하고(Decode), 실제로 조리(Execute)한다. 손이 느리면(클럭) 전체가 느려지지만, 한 번에 여러 요리를 못 하면(IPC 낮음) 클럭이 높아도 답답할 수 있다.",
        "theory": (
            "【왜 필요한가】웹 API가 느린데 DB는 빠르다, 같은 알고리즘이 언어마다 다르다는 말을 들을 때 "
            "CPU·메모리·I/O 중 어디가 병목인지 구분하려면 실행 모델이 필요하다. "
            "【핵심 용어】PC(Program Counter): 다음 명령 주소. IR(Instruction Register): 현재 명령. "
            "ALU: 산술/논리 연산. 레지스터 파일: 피연산자 임시 저장. IPC(Instructions Per Cycle): 사이클당 완료 명령 수. "
            "【단계별 처리 흐름】1) PC가 가리키는 주소에서 명령 Fetch 2) opcode·피연산수 Decode "
            "3) ALU/FPU에서 Execute 4) 필요 시 Memory access 5) 결과 Write-back 후 PC 증가. "
            "【파이프라인】여러 단계를 겹쳐 실행. 분기 예측 실패 시 파이프라인 플러시로 수십 사이클 손실. "
            "【실무 연결】핫 루프 프로파일링, 불필요 분기 제거, 캐시 친화적 메모리 접근이 실제 지연을 줄인다."
        ),
        "int": (
            "L1 명령 캐시(L1i)와 데이터 캐시(L1d)는 코어에 인접. L2/L3는 공유. "
            "out-of-order 실행은 의존성 없는 명령을 먼저 처리해 스톨을 줄인다. "
            "Python for 루프도 결국 CPython 바이트코드→네이티브 기계어로 CPU에서 실행된다."
        ),
        "codes": [
            _code(
                f"{lid}-c1", "python", demo,
                "result=49995000 iterations=10000",
                title="CPU-bound 루프 — 결정적 결과",
                expl="sum_upto는 n*(n-1)/2 공식과 동일. 10000번 반복의 덧셈·비교가 CPU에서 순차 실행됨.",
                ver="Python 3.12+", fn="cpu_cycle_demo.py", lesson_id=lid,
            ),
            _code(
                f"{lid}-c2", "python", timing,
                "value=19999000000 elapsed_ms=",
                title="측정 예제 — elapsed는 환경마다 다름",
                expl="perf_counter()로 wall time 측정. value=는 고정, elapsed_ms=는 머신·부하에 따라 변한다.",
                ver="Python 3.12+", lesson_id=lid,
            ),
        ],
        "bads": [
            _code(
                f"{lid}-bad", "python", bad,
                "(실행 비권장 — 안티패턴 학습용)",
                title="클럭만 보는 잘못된 판단",
                expl="GHz는 클럭 속도일 뿐 IPC·캐시·워크로드 특성을 반영하지 않는다.",
                bad=True, lesson_id=lid,
            ),
        ],
        "goods": [
            _code(
                f"{lid}-good", "python", good,
                "total=4999950000 seconds=",
                title="측정 기반 성능 판단",
                expl="동일 n에 대해 seconds=를 비교해야 한다. 알고리즘·자료구조 변경 전후로 수치를 남긴다.",
                lesson_id=lid,
            ),
        ],
        "prac": [
            "프로파일러(flame graph)에서 CPU-bound 함수와 I/O wait 구간을 분리해 팀에 공유",
            "분기가 많은 파서를 lookup table로 바꾼 뒤 실행 시간·branch-misses 비교",
            "동일 데이터에 O(n²) vs O(n log n) 구현을 작성하고 측정 로그를 PR에 첨부",
        ],
        "mist": [
            "마케팅 스펙의 GHz만 보고 서버 사양을 결정",
            "디스크 I/O 대기를 CPU 병목으로 오인해 알고리즘만 최적화",
            "마이크로 벤치 하나로 전체 서비스 성능을 결론",
        ],
        "dbg": [
            "Linux: perf stat -e cycles,instructions,branch-misses ./app",
            "Python: cProfile + snakeviz로 핫 함수 확인",
            "측정 전후 동일 입력·동일 환경(백그라운드 부하) 유지",
        ],
        "perf": [
            "행 우선(matrix) 순회로 캐시 미스 감소",
            "예측 가능한 분기 패턴 유지, 루프 내 가상 호출 최소화",
            "SIMD/벡터화 가능 영역은 라이브러리(numpy 등) 활용 검토",
        ],
        "sec": [
            "Spectre/Meltdown: 추측 실행의 부작용 — 민감 데이터 타이밍 채널 주의",
            "상수 시간 비교가 필요한 암호 연산에서 분기 기반 early return 지양",
        ],
        "iv": [
            "연습: IPC가 1보다 작은 상황을 두 가지 쓰고, 각각 완화 방법을 적으시오. → 정답 방향: 메모리 스톨, 분기 미스, 슈퍼스칼라 활용 부족 등",
            "연습: for 루프 1억 회가 느릴 때 확인할 체크리스트 3가지를 적으시오. → 정답 방향: 알고리즘 복잡도, I/O 혼입, GIL/인터프리터 오버헤드",
            "다음 학습: fund-memory(캐시·페이지 폴트), fund-perf-basics(측정 방법)",
        ],
        "rel": ["fund-memory", "fund-perf-basics", "fund-thread"],
        "tags": ["컴퓨터 기본구조", "CPU", "기본기"],
        "qz": ["q-fund-cpu"],
        "terms": ["term-cpu"],
        "reviewed_at": REVIEWED,
        "review_status": "verified",
    }


def py_start() -> dict:
    lid = "py-start"
    main_demo = '''"""hello_main.py — 직접 실행 vs import 차이"""
import sys

def main() -> None:
    print("hello", __name__)
    print("python", sys.version_info.major, sys.version_info.minor)

if __name__ == "__main__":
    main()'''

    dis_demo = '''import dis

def add(a: int, b: int) -> int:
    return a + b

if __name__ == "__main__":
    print(dis.code_info(add))
    dis.dis(add)'''

    bad = '''# 나쁜 예: import 시에도 부수효과 실행
print("side effect on import")
import urllib.request
urllib.request.urlopen("https://example.com")  # 네트워크·보안 위험'''

    good = '''def main() -> None:
    print("hello", __name__)

if __name__ == "__main__":
    main()'''

    return {
        "id": lid,
        "domain": "python",
        "course": "Python 전문과정",
        "chapter": "Python 시작",
        "section": "Python 시작과 실행 모델",
        "title": "Python 시작과 실행 모델",
        "diff": "beginner",
        "career": "starter",
        "imp": "mustKnow",
        "mins": 50,
        "src": "python",
        "obj": [
            "CPython이 소스를 바이트코드로 컴파일·실행하는 과정 설명",
            "__main__ 가드와 venv·pyproject 기반 프로젝트 구조 적용",
            "REPL·스크립트·모듈 실행 방식 차이를 실습으로 확인",
        ],
        "sum": "CPython은 .py → AST → 바이트코드(.pyc) → eval loop 순으로 실행하며, __name__과 venv로 실행 맥락·의존성을 분리한다.",
        "easy": "요리 레시피(.py)를 로봇(CPython)이 중간 언어(바이트코드)로 번역해 한 줄씩 실행한다. 직접 요리할 때(__main__)와 도서관에서 빌려올 때(import) 이름표가 달라진다.",
        "theory": (
            "【왜 필요한가】ModuleNotFoundError, venv 혼동, import 시 부수효과 버그는 모두 실행 모델을 모를 때 발생한다. "
            "【실행 경로】python script.py → 토크나이즈/파싱 → AST → compile() → code object → ceval 루프. "
            "【__name__】직접 실행: '__main__'. import: 모듈명(예: mypkg.util). CLI와 라이브러리 분리에 필수. "
            "【venv】python -m venv .venv 후 .venv/Scripts/python 사용 → site-packages 격리. "
            "【pyproject.toml】PEP 621 메타데이터, 의존성, scripts entry 정의. "
            "【단계별 흐름】1) 인터프리터 시작 2) 모듈 로드·바이트코드 생성/캐시 3) top-level 실행 4) main() 호출."
        ),
        "int": (
            "ceval.c가 opcode(LOAD_FAST, BINARY_ADD 등) 디스패치. .pyc는 __pycache__에 mtime 기반 캐시. "
            "GIL: 한 프로세스에서 한 스레드만 바이트코드 실행(기본). I/O 대기 중에는 해제."
        ),
        "codes": [
            _code(
                f"{lid}-c1", "python", main_demo,
                "hello __main__",
                title="직접 실행 — __main__ 확인",
                expl="if __name__ == '__main__' 블록 안에서만 main() 호출. import 시에는 실행되지 않음.",
                ver="Python 3.12+", fn="hello_main.py", lesson_id=lid,
            ),
            _code(
                f"{lid}-c2", "python", dis_demo,
                "LOAD_FAST",
                title="바이트코드 확인 — dis 모듈",
                expl="dis.dis()는 함수가 컴파일된 opcode 시퀀스를 보여준다. 성능·동작 이해의 출발점.",
                ver="Python 3.12+", lesson_id=lid,
            ),
        ],
        "bads": [
            _code(
                f"{lid}-bad", "python", bad,
                "(실행 비권장 — 안티패턴 학습용)",
                title="import 시 네트워크 부수효과",
                expl="모듈 top-level에서 I/O 실행 시 import만으로도 네트워크·보안 사고 발생.",
                bad=True, lesson_id=lid,
            ),
        ],
        "goods": [
            _code(
                f"{lid}-good", "python", good,
                "hello __main__",
                title="__main__ 가드 패턴",
                expl="라이브러리로 import해도 main()이 자동 실행되지 않음. 테스트·재사용 안전.",
                fn="hello_main.py", lesson_id=lid,
            ),
        ],
        "prac": [
            "python -m venv .venv && .venv\\Scripts\\pip install requests 후 which python 확인",
            "동일 파일을 python script.py와 import mymod로 실행해 __name__ 출력 비교",
            "pyproject.toml에 [project.scripts] entry 추가 후 pip install -e .",
        ],
        "mist": [
            "시스템 전역 pip install로 프로젝트 간 의존성 오염",
            "if __name__ 없이 CLI 코드를 모듈 최상단에 배치",
            "__pycache__를 git에 커밋",
        ],
        "dbg": [
            "python -v import_name 으로 import 검색 경로 추적",
            "PYTHONPATH 중복·가상환경 미활성화 여부 확인",
            "python -c \"import sys; print(sys.executable)\" 로 인터프리터 경로 확인",
        ],
        "perf": [
            "무거운 import는 함수 내부로 지연(lazy import)",
            "python -O 로 assert 제거(프로덕션 전용, 디버그 정보 손실 주의)",
        ],
        "sec": [
            "python -c에 신뢰할 수 없는 문자열 실행 금지",
            "pickle·exec로 외부 입력 역직렬화 금지",
        ],
        "iv": [
            "연습: import mymod 시 __name__ 값은? → 정답: 'mymod' (파일명/패키지 경로)",
            "연습: venv 없이 global site-packages 오염을 막는 방법 2가지 → venv/conda, pip --user 지양",
            "다음 학습: py-types(자료형), py-modules(import·패키지)",
        ],
        "rel": ["py-types", "py-modules", "fund-compile"],
        "tags": ["Python", "시작", "실행모델"],
        "qz": ["q-py-start"],
        "terms": ["term-start"],
        "reviewed_at": REVIEWED,
        "review_status": "verified",
    }


def dart_async() -> dict:
    lid = "dart-async"
    demo = '''Future<String> fetchLabel() async {
  await Future.delayed(const Duration(milliseconds: 5));
  return 'user-42';
}

Future<void> main() async {
  final sw = Stopwatch()..start();
  final label = await fetchLabel();
  sw.stop();
  print('label=$label elapsed_ms=${sw.elapsedMilliseconds}');
}'''

    parallel = '''Future<int> task(int id) async {
  await Future.delayed(const Duration(milliseconds: 10));
  return id * 10;
}

Future<void> main() async {
  final results = await Future.wait([task(1), task(2), task(3)]);
  print('results=$results');
}'''

    bad = '''import 'dart:async';

// 나쁜 예: await 누락 — Future만 생성하고 결과 미사용
void broken() {
  fetchLabel(); // Unawaited future, 결과는 버려짐
}

Future<String> fetchLabel() async => 'x';'''

    good = '''import 'dart:async';

Future<String> fetchLabel() async {
  try {
    await Future.delayed(const Duration(milliseconds: 5));
    return 'user-42';
  } on TimeoutException {
    return 'guest';
  }
}

Future<void> main() async {
  final label = await fetchLabel();
  print('label=$label');
}'''

    return {
        "id": lid,
        "domain": "dart",
        "course": "Dart 전문과정",
        "chapter": "비동기",
        "section": "Future와 async/await",
        "title": "Future와 async/await",
        "diff": "practical",
        "career": "junior",
        "imp": "mustKnow",
        "mins": 55,
        "src": "dart",
        "obj": [
            "Future·async/await·이벤트 루프 동작을 단계별로 설명",
            "await 누락·async void·dispose 후 setState 등 실무 버그 예방",
            "Future.wait·timeout·try/catch로 비동기 흐름 제어",
        ],
        "sum": "Future는 한 번 완료되는 비동기 결과이며, await는 코루틴을 일시 중단해 이벤트 루프가 다른 작업을 처리하게 한다.",
        "easy": "Future는 '나중에 도착할 택배 송장'. await는 창구에서 기다리되, 대기 중에 이벤트 루프가 다른 손님을 처리한다. 손님 한 명만 있는 가게(단일 isolate)라 메모리는 공유하지만 동시에 두 줄을 서지는 않는다.",
        "theory": (
            "【왜 필요한가】네트워크·파일 I/O에서 스레드 블로킹 없이 UI 반응성을 유지하려면 비동기 모델이 필요하다. "
            "【Future】<T> 또는 오류. complete는 한 번만. then/catchError 체이닝 가능. "
            "【async/await】async 함수는 Future를 반환. await 지점에서 코루틴 suspend → 완료 시 resume. "
            "【이벤트 루프】microtask queue(우선) → event queue(Timer, I/O). "
            "【단계별 흐름】1) fetchLabel() 호출 → Future 생성 2) await에서 suspend "
            "3) delayed 완료 콜백이 microtask로 스케줄 4) resume 후 print. "
            "【Flutter】await 후 BuildContext 사용 전 mounted 검사 필수."
        ),
        "int": (
            "Dart isolate는 단일 스레드 이벤트 루프. isolate 간 메모리 공유 없음. "
            "Zone으로 비동기 오류 캡처. unawaited futures는 analyzer 경고 대상."
        ),
        "codes": [
            _code(
                f"{lid}-c1", "dart", demo,
                "label=user-42 elapsed_ms=",
                title="순차 async/await",
                expl="await fetchLabel()가 완료될 때까지 main 코루틴 suspend. label= 고정, elapsed_ms=는 환경 의존.",
                ver="Dart 3.12+", fn="async_demo.dart", lesson_id=lid,
            ),
            _code(
                f"{lid}-c2", "dart", parallel,
                "results=[10, 20, 30]",
                title="Future.wait 병렬 대기",
                expl="세 task가 I/O 대기 중 겹침. 순차 await보다 총 시간 단축(각 10ms → 약 10ms).",
                ver="Dart 3.12+", lesson_id=lid,
            ),
        ],
        "bads": [
            _code(
                f"{lid}-bad", "dart", bad,
                "(실행 비권장 — 안티패턴 학습용)",
                title="await 누락",
                expl="Future가 완료되기 전에 함수 종료. 결과 무시·예외 삼켜짐.",
                bad=True, lesson_id=lid,
            ),
        ],
        "goods": [
            _code(
                f"{lid}-good", "dart", good,
                "label=user-42",
                title="예외 처리 포함 async",
                expl="TimeoutException 등 구체 예외 처리. async void 대신 Future<void> main.",
                fn="async_demo.dart", lesson_id=lid,
            ),
        ],
        "prac": [
            "http.get에 timeout 적용 후 실패 시 fallback UI 표시",
            "Future.wait + try/catch로 부분 실패 시 사용자 메시지 분기",
            "Flutter StatefulWidget에서 await 후 if (!mounted) return;",
        ],
        "mist": [
            "public API에서 async void 사용",
            "dispose 이후 setState / context 사용",
            "then 지옥 without async/await 가독성 저하",
        ],
        "dbg": [
            "Dart DevTools Timeline에서 async gap 확인",
            "runZonedGuarded로 uncaught async error 수집",
            "analyzer: unawaited_futures 린트 활성화",
        ],
        "perf": [
            "불필요 async/await 제거(동기면 동기로)",
            "microtask 과다 enqueue 시 이벤트 굶주림 주의",
        ],
        "sec": [
            "unhandled async error가 프로세스를 죽이지 않게 Zone 처리",
            "await 후 응답 검증 없이 UI에 반영 금지",
        ],
        "iv": [
            "연습: await 없이 fetchLabel()만 호출하면 출력은? → 정답: Future 인스턴스 참조 또는 아무 것도(반환값 미사용)",
            "연습: microtask와 event queue 중 먼저 실행되는 것은? → microtask",
            "다음 학습: dart-stream(다중 이벤트), dart-isolate(CPU-bound)",
        ],
        "rel": ["dart-stream", "dart-isolate", "py-asyncio-py"],
        "tags": ["Dart", "비동기", "Future"],
        "qz": ["q-dart-async"],
        "terms": ["term-async"],
        "reviewed_at": REVIEWED,
        "review_status": "verified",
    }


def fl_intro() -> dict:
    lid = "fl-intro"
    pipeline = '''void main() {
  const phases = [
    '1.Widget.build (immutable config)',
    '2.Element.mount/update (lifecycle)',
    '3.RenderObject.layout (constraints -> size)',
    '4.RenderObject.paint (draw)',
  ];
  for (final p in phases) {
    print(p);
  }
}'''

    widget_sample = '''import 'package:flutter/material.dart';

class Greeting extends StatelessWidget {
  const Greeting({super.key, required this.name});
  final String name;

  @override
  Widget build(BuildContext context) {
    return Text('Hi $name');
  }
}

void main() {
  runApp(const MaterialApp(home: Scaffold(body: Greeting(name: 'Dev'))));
}'''

    bad = '''class Bad extends StatefulWidget {
  @override
  State createState() => _BadState();
}

class _BadState extends State<Bad> {
  @override
  Widget build(BuildContext context) {
    // 나쁜 예: build 안에서 무거운 동기 작업
    final data = List.generate(1000000, (i) => i); // UI 스레드 블로킹
    return Text('${data.length}');
  }
}'''

    good = '''class Good extends StatelessWidget {
  const Good({super.key});

  @override
  Widget build(BuildContext context) {
    return const Text('Hi', key: ValueKey('greeting'));
  }
}'''

    return {
        "id": lid,
        "domain": "flutter",
        "course": "Flutter 전문과정",
        "chapter": "Flutter 입문",
        "section": "Flutter 아키텍처",
        "title": "Flutter 아키텍처",
        "diff": "beginner",
        "career": "starter",
        "imp": "mustKnow",
        "mins": 55,
        "src": "flutter",
        "obj": [
            "Widget·Element·RenderObject 3트리 관계와 rebuild 흐름 설명",
            "const·Key·setState가 UI 갱신에 미치는 영향 구분",
            "build() 안에서 무거운 작업을 하지 않는 이유를 실습으로 확인",
        ],
        "sum": "Flutter UI는 Widget(설정) → Element(생명주기) → RenderObject(레이아웃·페인트) 3계층으로 구성되며, setState는 Element rebuild를 트리거한다.",
        "easy": "Widget은 레고 설명서(불변), Element는 조립 설명서를 붙잡는 손, RenderObject는 실제 블록 크기·위치를 정해 그리는 작업자다.",
        "theory": (
            "【왜 필요한가】'위젯을 바꿨는데 화면이 안 변한다', '리빌드가 너무 많다'는 증상은 3트리 중 어디를 건드렸는지 모를 때 발생한다. "
            "【Widget】불변 설정. build()는 가벼워야 함. const 생성자로 동일 인스턴스 재사용. "
            "【Element】Widget 인스턴스와 RenderObject 연결. mount/update/unmount. Key로 identity 유지. "
            "【RenderObject】constraints in → size out → paint. "
            "【단계별 흐름】setState() → markNeedsBuild → build() → Element가 child 비교 "
            "→ 변경 시 RenderObject layout/paint → 화면 합성. "
            "【금지】build() 내 동기 무거운 연산·네트워크 호출."
        ),
        "int": (
            "BuildOwner가 dirty element flush. PipelineOwner가 layout→paint→composite. "
            "RepaintBoundary는 별도 layer로 paint 캐시. DevTools Inspector는 Element 트리 표시."
        ),
        "codes": [
            _patch_code(
                _code(
                    f"{lid}-c1", "dart", pipeline,
                    "1.Widget.build",
                    title="렌더 파이프라인 단계 (실행 가능)",
                    expl="실제 Flutter도 이 순서로 진행. 순수 Dart로 단계 이름을 출력해 흐름을 외운다.",
                    ver="Dart 3.12+", fn="pipeline_demo.dart", lesson_id=lid,
                ),
            ),
            _patch_code(
                _code(
                    f"{lid}-c2", "dart", widget_sample,
                    "(Flutter 앱 — flutter run 필요)",
                    title="최소 MaterialApp 위젯 트리",
                    expl="runApp → root Element mount → Text 'Hi Dev' paint. Flutter SDK·프로젝트 필요.",
                    ver="Flutter 3.44", fn="lib/main.dart", lesson_id=lid,
                ),
                ex_type="widget",
                run_method="Flutter 프로젝트에서 flutter run",
                ver_status="staticOnly",
            ),
        ],
        "bads": [
            _code(
                f"{lid}-bad", "dart", bad,
                "(실행 비권장 — 안티패턴 학습용)",
                title="build()에서 무거운 동기 작업",
                expl="UI isolate가 블로킹되어 jank(프레임 드롭) 발생. compute/isolate로 분리해야 함.",
                bad=True, lesson_id=lid,
            ),
        ],
        "goods": [
            _patch_code(
                _code(
                    f"{lid}-good", "dart", good,
                    "(위젯 코드 — flutter analyze 대상)",
                    title="const StatelessWidget + Key",
                    expl="불변·const로 rebuild 비용 감소. Key로 sibling 위젯 identity 유지.",
                    lesson_id=lid,
                ),
                ex_type="widget",
                run_method="flutter analyze / flutter test",
                ver_status="staticOnly",
            ),
        ],
        "prac": [
            "DevTools Widget Inspector로 Element 트리와 rebuild 하이라이트 관찰",
            "debugPrintRebuildDirtyWidgets로 불필요 rebuild 위젯 찾기",
            "동일 화면을 const 유무로 바꿔 rebuild 횟수 비교",
        ],
        "mist": [
            "build()마다 GlobalKey() 새로 생성",
            "Widget과 Element 역할 혼동",
            "StatefulWidget 없이도 되는 상태를 과도하게 사용",
        ],
        "dbg": [
            "Flutter DevTools Performance 탭에서 frame budget(16ms) 확인",
            "debugDumpApp()으로 위젯 트리 덤프",
        ],
        "perf": [
            "const constructor 적극 사용",
            "RepaintBoundary로 자주 그려지는 subtree 분리",
            "ListView.builder로 lazy build",
        ],
        "sec": ["입력 검증", "비밀키 하드코딩 금지"],
        "iv": [
            "연습: setState 호출 시 변경되는 계층은? → Element rebuild → RenderObject layout/paint 가능",
            "연습: const Text('Hi')를 부모 rebuild 시 재생성되지 않는 이유는? → 동일 const 인스턴스 재사용",
            "다음 학습: fl-stateless, fl-stateful, fl-provider",
        ],
        "rel": ["fl-stateless", "fl-stateful", "fl-provider"],
        "tags": ["Flutter", "아키텍처", "Widget"],
        "qz": ["q-fl-intro"],
        "terms": ["term-intro"],
        "reviewed_at": REVIEWED,
        "review_status": "verified",
    }


REFERENCE_LESSONS: dict[str, dict] = {
    "fund-cpu": fund_cpu(),
    "py-start": py_start(),
    "dart-async": dart_async(),
    "fl-intro": fl_intro(),
}


def apply_reference_lessons(lesson_lists: list[list[dict]]) -> int:
    """Replace lessons that have hand-crafted reference content."""
    applied = 0
    for lessons in lesson_lists:
        for i, lesson in enumerate(lessons):
            ref = REFERENCE_LESSONS.get(lesson["id"])
            if ref:
                lessons[i] = ref
                applied += 1
    return applied
