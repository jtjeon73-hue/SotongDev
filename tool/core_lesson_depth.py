# -*- coding: utf-8 -*-
"""Topic-specific textbook-depth content for phase-1 core lessons."""
from __future__ import annotations

# lesson_id -> depth fields (theory, internals, prac, mist, dbg, perf, sec, iv, code_expl, obj)
CORE_DEPTH: dict[str, dict] = {}

def _entry(
    lid: str,
    *,
    theory: str,
    internals: str,
    prac: list[str],
    mist: list[str],
    dbg: list[str],
    perf: list[str],
    sec: list[str],
    iv: list[str],
    code_expl: str,
    obj: list[str] | None = None,
    sum_: str | None = None,
    easy: str | None = None,
    bad_code: str | None = None,
    good_code: str | None = None,
) -> None:
    CORE_DEPTH[lid] = {
        "theory": theory,
        "internals": internals,
        "prac": prac,
        "mist": mist,
        "dbg": dbg,
        "perf": perf,
        "sec": sec,
        "iv": iv,
        "code_expl": code_expl,
        "obj": obj or [],
        "sum": sum_,
        "easy": easy,
        "bad_code": bad_code,
        "good_code": good_code,
    }


# ── 개발 기본 (10) ──────────────────────────────────────────

_entry(
    "fund-cpu",
    sum_="CPU는 Fetch-Decode-Execute 사이클로 명령을 실행하며, 클럭·IPC·파이프라인이 실효 성능을 결정한다.",
    theory=(
        "【이번 강의에서 배우는 것】명령 실행 사이클, 레지스터·ALU·PC 역할, 클럭과 IPC, 파이프라인·분기 예측이 처리량에 미치는 영향. "
        "【왜 필요한가】같은 3GHz CPU라도 워크로드마다 체감 속도가 다른 이유를 설명하려면 실행 모델을 알아야 한다. "
        "【핵심 개념】PC(Program Counter)는 다음 명령 주소, IR은 현재 명령, 레지스터 파일은 피연산자 저장. "
        "【동작 원리】Fetch→Decode→Execute→Memory access→Write-back. 슈퍼스칼라는 한 사이클에 여러 명령을 동시 디스패치. "
        "【데이터 흐름】메모리에서 명령 로드 → 디코더가 opcode 분해 → ALU/부동소수 유닛 연산 → 결과를 레지스터/메모리에 기록. "
        "【실무 연결】핫 루프 최적화, 브랜치 예측 실패(mispredict) 비용, 캐시 미스가 CPU 유휴를 만드는 패턴."
    ),
    internals=(
        "명령 캐시(L1i)와 데이터 캐시(L1d)는 CPU 코어에 밀착. L2/L3는 공유. "
        "분기 예측기가 틀리면 파이프라인 플러시로 수십 사이클 손실. "
        "out-of-order 실행은 의존성 없는 명령을 먼저 처리해 스톨을 줄인다."
    ),
    prac=[
        "프로파일러에서 CPU-bound vs memory-bound 구간을 flame graph로 분리",
        "분기 많은 파서를 lookup table로 바꿔 mispredict 감소 측정",
        "동일 알고리즘을 O(n²)과 O(n log n)으로 바꿔 CPU 시간 비교",
    ],
    mist=["클럭만 보고 성능 판단", "I/O 대기를 CPU 병목으로 오인", "마이크로 벤치 하나로 전체 판단"],
    dbg=["perf stat으로 cycles/instructions/branch-misses 확인", "샘플링 프로파일러로 핫 함수 특정"],
    perf=["캐시 친화적 순회(행 우선)", "불필요 분기 제거", "SIMD/벡터화 가능 영역 탐색"],
    sec=["Spectre/Meltdown류 취약점은 추측 실행 부작용", "타이밍 공격에 민감한 분기 패턴 주의"],
    iv=["IPC가 1 미만이면 어떤 상황인가?", "파이프라인과 멀티코어의 차이는?"],
    code_expl="print만 실행해도 Python 인터프리터가 바이트코드를 CPU가 실행하는 기계어로 변환해 처리함을 상기.",
)

_entry(
    "fund-memory",
    theory=(
        "【핵심】프로세스마다 독립 가상 주소 공간. MMU가 가상→물리 변환. "
        "【페이지】고정 크기(보통 4KB) 블록으로 메모리 관리. 페이지 테이블은 VPN→PFN 매핑. "
        "【TLB】변환 캐시. TLB miss 시 페이지 테이블 walk 비용 발생. "
        "【페이지 폴트】필요 페이지가 RAM에 없으면 OS가 디스크(swap)에서 로드하거나 할당. "
        "【실무】메모리 누수는 가상 주소만 늘고 RSS가 계속 증가하는 패턴으로 관측."
    ),
    internals="다단계 페이지 테이블(x86-64 4/5 level). Copy-on-Write는 fork 후 첫 쓰기 시에만 복사. huge page(2MB)는 TLB 효율 향상.",
    prac=["RSS/VSS 차이를 top/htop으로 설명", "OOM killer 로그 분석", "컨테이너 memory limit 초과 시 동작 재현"],
    mist=["포인터=물리주소로 오해", "swap 없으면 메모리 무한으로 착각", "가상메모리를 디스크 전용으로만 이해"],
    dbg=["/proc/PID/maps로 매핑 확인", "valgrind/ASan으로 heap corruption 탐지"],
    perf=["불필요 large allocation 피하기", "메모리 풀·객체 재사용", "NUMA 인식 배치(서버)"],
    sec=["ASLR로 예측 주소 공격 완화", "W^X(쓰기 xor 실행) 정책"],
    iv=["TLB miss와 cache miss 차이?", "왜 4KB 페이지가 표준인가?"],
    code_expl="list 3개 생성은 힙에 연속/분산 객체가 생기고, len은 O(1) 메타데이터 조회임을 설명.",
)

_entry(
    "fund-stack-heap",
    theory=(
        "【스택】함수 호출마다 스택 프레임(지역 변수, 반환 주소, saved registers) push. LIFO. 자동 해제. "
        "【힙】동적 할당(malloc/new). 수명은 개발자/GC가 관리. 단편화·누수 위험. "
        "【왜 구분】스택은 빠르지만 크기 제한(스택 오버플로). 힙은 유연하지만 할당 비용·동기화 비용. "
        "【재귀】깊은 재귀는 스택 프레임 누적으로 stack overflow. tail call 최적화는 환경 의존. "
        "【Python】대부분 객체는 힙. 지역 변수명은 참조(포인터)만 스택에."
    ),
    internals="스택은 보통 스레드당 1~8MB. guard page로 overflow 탐지. 힙 할당자(tcmalloc/jemalloc)는 arena/slab으로 단편화 완화.",
    prac=["재귀 깊이 제한 실험 후 iterative로 전환", "valgrind로 leak 확인", "C extension에서 stack vs heap 버그 사례 공유"],
    mist=["큰 배열을 스택에 선언", "참조와 값 혼동", "GC 있다고 leak 없다고 가정"],
    dbg=["stack trace로 overflow 지점 확인", "heap profiler로 할당 핫스팟"],
    perf=["스택 할당 가능한 작은 버퍼 우선", "불필요 boxing 줄이기"],
    sec=["스택 버퍼 오버플로로 RIP 제어(네이티브)", "use-after-free는 힙 취약점"],
    iv=["스택 프레임에 무엇이 들어가나?", "왜 heap fragmentation이 생기나?"],
    code_expl="재귀 f(3)는 f(2), f(1), f(0) 프레임이 스택에 쌓였다가 반환 시 pop됨을 단계별 설명.",
)

_entry(
    "fund-compile",
    theory=(
        "【컴파일】소스→(전처리)→컴파일→어셈블→링크→실행 파일. 실행 전 오류 대부분 검출. "
        "【인터프리트】소스/바이트코드를 런타임에 한 줄씩. 배포 단순, 런타임 오버헤드. "
        "【바이트코드+VM】Java/Python/Dart 중간 표현. 플랫폼 독립 + JIT/AOT 선택. "
        "【Dart】개발 시 JIT, 릴리스는 AOT로 네이티브 코드. Flutter 앱 크기·시작 속도에 영향. "
        "【비교 기준】시작 지연, 피크 성능, 배포 형태, 타입 검사 시점."
    ),
    internals="CPython은 .py→bytecode(.pyc)→eval loop. PyPy는 tracing JIT. Dart VM은 optimizing compiler tier.",
    prac=["dis.dis로 CPython opcode 확인", "dart compile exe vs python -O 비교", "CI에서 타입체크+컴파일 단계 분리"],
    mist=["인터프리트=느리다만 기억", "JIT 장점만 보고 워밍업 비용 무시", "바이트코드=기계어라고 착각"],
    dbg=["컴파일 에러는 타입/심볼 단계에서 먼저 확인", "런타임만 나는 버그는 컴파일 타임 검증 부족 신호"],
    perf=["AOT로 startup 개선", "핫 경로만 네이티브 확장"],
    sec=["컴파일 타임에 dead code elimination으로 비밀 노출 경로 제거 검토"],
    iv=["링커는 무엇을 하나?", "JIT 워밍업이 문제되는 경우는?"],
    code_expl="lambda x:x+1 디스어셈블 결과 LOAD_FAST, BINARY_ADD 등 opcode 흐름 해설.",
)

_entry(
    "fund-process",
    theory=(
        "【프로세스】실행 중인 프로그램 인스턴스. 독립 가상 주소, 파일 디스크립터 테이블, 신호 핸들러. "
        "【PCB】OS가 관리하는 메타데이터(pid, 상태, 스케줄링 정보, 메모리 맵). "
        "【상태】New→Ready→Running→Waiting(I/O)→Terminated. "
        "【컨텍스트 스위치】Running→Ready 시 레지스터·PC 저장, 다른 프로세스 복원. 비용은 μs 단위지만 빈번하면 누적. "
        "【fork/exec】Unix 모델: fork로 복제 후 exec로 프로그램 교체."
    ),
    internals="스케줄러(CFS 등)가 time slice 할당. Waiting은 interrupt/DMA 완료 시 깨움. zombie는 자식 종료 후 부모가 wait 안 한 상태.",
    prac=["os.getpid()로 다중 프로세스 워커 실험", "docker container=격리된 프로세스 트리로 설명", "orphan/zombie 재현(교육용)"],
    mist=["스레드=프로세스 혼동", "fork 후 파일 디스크립터 상속 간과", "PID 재사용 타이밍 오해"],
    dbg=["ps aux, pstree로 상태 확인", "strace로 syscall 추적"],
    perf=["프로세스당 오버헤드 vs 스레드", "너무 잦은 fork는 피하고 worker pool"],
    sec=["프로세스 격리가 컨테이너 보안 기반", "least privilege로 자식 프로세스 권한 제한"],
    iv=["컨텍스트 스위치 비용 요소는?", "왜 멀티프로세스가 안전한가?"],
    code_expl="getpid()는 현재 프로세스 PCB의 pid 필드를 syscall로 조회해 반환함.",
)

_entry(
    "fund-thread",
    theory=(
        "【스레드】같은 프로세스 주소 공간 공유. 독립 스택·레지스터. 생성 비용 < 프로세스. "
        "【공유 자원】힙, 전역 변수, 파일 디스크립터 공유 → race condition. "
        "【동기화】mutex, semaphore, lock으로 임계 구역 보호. "
        "【GIL】CPython은 바이트코드 실행 상호배제로 CPU-bound 멀티스레드 이득 제한. I/O-bound는 해제되어 유효. "
        "【선택】CPU-bound→멀티프로세스/async offload, I/O-bound→스레드/async."
    ),
    internals="커널 스레드 1:1 모델이 일반적. user-level thread는 구식. futex 기반 lock.",
    prac=["threading으로 I/O 병렬", "Queue로 producer-consumer", "race 재현 후 Lock 적용"],
    mist=["스레드 수=코어 수만큼 무조건", "lock 없이 공유 리스트 append", "데드락 원인 분석 생략"],
    dbg=["threading.enumerate()", "lock ordering으로 deadlock 방지"],
    perf=["thread pool 크기=CPU+I/O 특성", "lock contention 프로파일"],
    sec=["TOCTOU race", "thread-local에 민감 데이터"],
    iv=["스레드 vs 코루틴 차이?", "왜 GIL이 존재하나?"],
    code_expl="current_thread().name은 스레드 로컬 식별자를 반환. MainThread는 메인 실행 흐름.",
)

_entry(
    "fund-async",
    theory=(
        "【동기】호출이 완료될 때까지 대기. 코드 흐름 단순, I/O에서 스레드/프로세스 블로킹. "
        "【비동기】I/O 대기 중 다른 작업 실행. 이벤트 루프가 ready 큐를 돌림. "
        "【병렬】동시에 여러 CPU 코어 사용(multiprocessing, threads+CPU work). "
        "【async/await】코루틴을 cooperative하게 스케줄. await 지점에서 제어권 반환. "
        "【주의】async가 만능 아님. CPU-bound는 여전히 블로킹. blocking call을 async 안에 넣으면 전체 정지."
    ),
    internals="이벤트 루프: ready queue + I/O multiplexer(select/epoll). microtask queue(Promise.then)는 Dart/JS에도 유사.",
    prac=["동기 requests vs asyncio httpx 지연 비교", "asyncio.gather로 N URL", "blocking sqlite를 to_thread로 격리"],
    mist=["async = parallel 오해", "time.sleep in async", "콜백 지옥 without await"],
    dbg=["asyncio debug mode", "slow callback 경고"],
    perf=["connection pool 재사용", "불필요 gather fan-out 제한"],
    sec=["async race on shared state", "cancelled task cleanup"],
    iv=["이벤트 루프 한 바퀴 순서는?", "언제 멀티프로세스가 나은가?"],
    code_expl="asyncio.run은 이벤트 루프 생성→main 코루틴 실행→루프 종료까지 관리.",
)

_entry(
    "fund-debug",
    theory=(
        "【과학적 디버깅】1) 재현 2) 가설 3) 실험(로그/브레이크) 4) 확인 5) 회귀 테스트. "
        "【재현】최소 입력, 환경 고정, 시드 고정. flaky는 먼저 안정화. "
        "【이분 탐색】git bisect, 주석 처리로 범위 축소. "
        "【로그】상관 ID, 구조화 JSON, 레벨 구분. print 디버깅은 임시. "
        "【브레이크포인트】조건부 중단, watch, call stack으로 상태 스냅샷."
    ),
    internals="디버거는 ptrace(또는 DWARF 심볼)로 breakpoint trap. optimized build는 inline으로 라인 어긋남.",
    prac=["실패 테스트 먼저 작성", "Sentry에 breadcrumbs", "재현 docker compose"],
    mist=["증상만 고치고 원인 방치", "로그에 비밀 출력", "프로덕션에서 breakpoint"],
    dbg=["assert vs exception 선택", "rubber duck 설명"],
    perf=["과도한 로그는 I/O 병목", "sampling vs tracing"],
    sec=["스택트레이스에 PII", "디버그 모드 프로덕션 노출"],
    iv=["flaky 테스트 디버깅 순서?", "로그만으로 부족한 경우?"],
    code_expl="assert는 __debug__ True일 때만 검사. -O면 제거됨을 언급.",
)

_entry(
    "fund-ds-hash",
    theory=(
        "【해시 테이블】키→해시→버킷 인덱스. 평균 O(1) 조회/삽입. "
        "【충돌】체이닝(리스트) vs 오픈 어드레싱(선형/이차 프로빙). load factor↑면 충돌↑. "
        "【Python dict】삽입 순서 보장(3.7+). 키는 hashable(immutable). "
        "【재해시】테이블 확장 시 모든 키 재배치. amortized O(1). "
        "【실무】키 분포 편향, __hash__ 커스텀 시 충돌 공격 가능."
    ),
    internals="PyDict는 compact dict 구현. 인덱스+entries 분리. 해시 시드는 hash randomization으로 DoS 완화.",
    prac=["대용량 dict memory profile", "custom class __eq__ without __hash__ 오류", "lru_cache 내부"],
    mist=["dict 항상 O(1)로만 기억", "mutable 키 사용", "해시=보안"],
    dbg=["KeyError vs .get", "collision worst case 측정"],
    perf=["적절 initial size", "tuple key vs string key"],
    sec=["hash flooding 공격", "user-controlled keys in cache"],
    iv=["load factor란?", "왜 set도 dict 기반인가?"],
    code_expl="set 중복 제거는 해시로 동일 원소 판별. dict['a']는 해시→버킷 탐색.",
)

_entry(
    "fund-http",
    theory=(
        "【HTTP】텍스트(HTTP/1.1) 또는 바이너리(HTTP/2) 기반 요청/응답. 무상태. "
        "【메서드】GET(조회·멱등), POST(생성), PUT(교체·멱등), PATCH(부분), DELETE(멱등). "
        "【상태코드】2xx 성공, 3xx 리다이렉트, 4xx 클라이언트, 5xx 서버. "
        "【헤더】Content-Type, Authorization, Cache-Control, ETag. "
        "【HTTPS】TLS로 기밀성·무결성. 인증서 체인 검증 필수."
    ),
    internals="HTTP/2 multiplexing, HPACK 압축. HTTP/3는 QUIC(UDP). keep-alive로 TCP 핸드셰이크 재사용.",
    prac=["curl -v로 요청/응답 헤더 분석", "Postman collection", "429/503 retry-after 처리"],
    mist=["GET에 body", "상태코드만 보고 성공 판단", "TLS 검증 비활성화 습관"],
    dbg=["Charles/mitmproxy", "access log + request id"],
    perf=["캐시·CDN", "압축 gzip/br", "connection reuse"],
    sec=["CSRF, XSS는 HTTP 위 앱 취약점", "HSTS", "민감 데이터 GET 금지"],
    iv=["멱등성이 왜 중요한가?", "ETag vs Last-Modified?"],
    code_expl="GET /health는 서버가 200과 body를 반환하는 전형적 헬스체크.",
)

# ── Python (11) ──────────────────────────────────────────

_entry(
    "py-start",
    theory=(
        "【실행 모델】python script.py → lexer/parser → AST → bytecode(.pyc) → CPython eval loop. "
        "【__name__】직접 실행 시 '__main__', import 시 모듈명. if __name__=='__main__' 가드로 CLI/라이브러리 분리. "
        "【환경】venv는 site-packages 격리. pyproject.toml이 PEP 621 표준 프로젝트 메타. "
        "【대화형】REPL은 즉시 실행. 스크립트는 파일 단위. "
        "【배포】인터프리터 필요. PyInstaller 등으로 번들 가능."
    ),
    internals="ceval.c 디스패치 루프가 opcode 처리. GIL로 한 프로세스에 한 스레드만 바이트코드 실행(기본).",
    prac=["python -m venv .venv && pip install", "pyproject에 scripts entry", "__main__ 가드 패턴 적용"],
    mist=["시스템 python에 전역 pip", "상대 import in script", "pycache git 커밋"],
    dbg=["python -v import 추적", "PYTHONPATH 혼란"],
    perf=["-O 최적화", "startup: import 무거운 모듈 지연"],
    sec=["python -c untrusted", "pickle remote"],
    iv=["바이트코드와 소스 차이?", "venv vs conda?"],
    code_expl="__name__이 __main__이면 직접 실행됨. import 시에는 모듈명이 됨.",
    bad_code="import os\nos.system(input())  # 임의 명령 실행",
    good_code="if __name__ == '__main__':\n    main()",
)

_entry(
    "py-types",
    theory=(
        "【동적 타입】런타임에 객체 타입 결정. 변수는 이름→객체 참조 바인딩. "
        "【내장형】int(임의정밀), float(IEEE754), str(불변 Unicode), bool(int 서브클래스), NoneType. "
        "【진실성】빈 컨테이너, 0, None은 False. 커스텀은 __bool__/__len__. "
        "【타입 검사】isinstance 권장. type(x)==int는 서브클래스 무시. "
        "【typing】정적 힌트는 mypy/pyright용. 런타임 강제 아님."
    ),
    internals="PyObject* 헤더에 refcount+type pointer. 작은 int 캐싱(-5~256). str interning.",
    prac=["mypy strict 점진 도입", "isinstance 다형성", "Decimal로 금액"],
    mist=["is vs == 혼동", "float 금액", "타입 힌트만 믿기"],
    dbg=["type(), repr()", "NaN 비교 함정"],
    perf=["int→float 승격 비용", "str concat in loop → join"],
    sec=["타입 혼동으로 검증 우회"],
    iv=["bool이 int인 이유?", "None 단일톤?"],
    code_expl="type(1)은 int 클래스. type(1.0)은 float. 서로 다른 타입 객체.",
)

_entry(
    "py-functions",
    theory=(
        "【정의】def로 함수 객체 생성. 호출 시 새 스택 프레임. "
        "【인자】positional, keyword, *args 튜플, **kwargs dict. keyword-only는 * 뒤. "
        "【기본값】정의 시점에 한 번 평가. mutable 기본값 함정(list=[]). "
        "【반환】tuple 언패킹 다중 반환. 없으면 None. "
        "【일급 객체】함수를 변수에, 인자로, 데코레이터로 전달."
    ),
    internals="PyFunctionObject + PyCodeObject. 기본 인자는 func.__defaults__. 클로저는 __closure__.",
    prac=["dataclass 대신 pure function", "keyword-only로 API 명확화", "functools.partial"],
    mist=["mutable default", "mutable default", "*args 순서 오류", "side effect in default"],
    dbg=["inspect.signature", "pdb step into"],
    perf=["global lookup vs local", "inline hot path"],
    sec=["**kwargs로 unexpected 인자 전달"],
    iv=["*와 ** 차이?", "late binding in closure?"],
    code_expl="b=1 keyword-only. f(2,b=3)은 positional 2 + keyword b=3 → 5.",
)

_entry(
    "py-scope",
    theory=(
        "【LEGB】Local→Enclosing→Global→Built-in 순 탐색. "
        "【global】함수 안에서 모듈 전역에 바인딩. "
        "【nonlocal】중첩 함수에서 한 단계 바깥 변수 수정. "
        "【이름 vs 객체】x=1은 이름 재바인딩. x.append는 객체 변경. "
        "【comprehension】Python 3에서 list comp는 지역 스코프."
    ),
    internals="각 프레임에 f_locals, f_globals. LOAD_FAST vs LOAD_GLOBAL opcode.",
    prac=["config 모듈 패턴", "nonlocal로 카운터", "lint global 사용"],
    mist=["for 루프 변수 누출(구버전)", "global 남용", "enclosed 변수 읽기만 하고 쓰기 실패"],
    dbg=["locals(), globals()", "NameError 메시지 해석"],
    perf=["local alias for global in loop"],
    sec=["globals() 노출"],
    iv=["closure와 scope 관계?", "class body scope?"],
    code_expl="f() 내부 x=2는 local. global x는 outer x=1 유지. 반환 2, 외부 1.",
)

_entry(
    "py-asyncio-py",
    theory=(
        "【이벤트 루프】asyncio.run()이 루프 생성·실행·정리. "
        "【코루틴】async def. await로 Future/Task 완료 대기. await 중 다른 태스크 실행. "
        "【Task】asyncio.create_task로 동시 스케줄. gather로 결과 수집. "
        "【I/O】socket/DNS가 awaitable. CPU work는 run_in_executor. "
        "【금지】time.sleep, requests.get → loop 블로킹."
    ),
    internals="selector가 I/O ready 시 콜백 깨움. Task는 coroutine wrapper. CancelledError 전파.",
    prac=["httpx AsyncClient", "timeout + gather", "graceful shutdown"],
    mist=["async def without await", "nested asyncio.run", "shared list without lock"],
    dbg=["asyncio.get_event_loop().slow_callback_duration", "aiodebug"],
    perf=["limit concurrency Semaphore", "connection pool"],
    sec=["task cancellation cleanup", "SSRF in async client"],
    iv=["microtask vs Task?", "왜 requests는 blocking?"],
    code_expl="asyncio.run(main())이 coroutine을 Future로 감싸 완료까지 루프 돌림 → 42 출력.",
)

_entry(
    "py-decorator",
    theory=(
        "【개념】함수 f를 인자로 받아 새 함수 반환. @decorator는 f=decorator(f) 설탕. "
        "【용도】로깅, 타이밍, 권한, retry, 트랜잭션. "
        "【wraps】functools.wraps로 __name__/__doc__ 보존. "
        "【인자 있는 데코레이터】decorator_factory → decorator → f 3단계. "
        "【클래스】__call__로 decorator 구현 가능."
    ),
    internals="클로저로 원본 f 캡처. 스택은 decorator(wrapper)(args) 추가.",
    prac=["retry with exponential backoff", "Flask route", "pytest fixture"],
    mist=["wraps 생략", "데코레이터 순서 역전", "데코레이터에서 signature 깨짐"],
    dbg=["wrapper.__wrapped__", "inspect unwrap"],
    perf=["데코레이터 체인 깊이", "hot path에서 logging decorator"],
    sec=["decorator가 권한 검사 누락"],
    iv=["classmethod decorator 동작?", "staticmethod와 차이?"],
    code_expl="@twice로 inc가 두 번 적용: inc(1)=2, twice→2+2=3? actually inc(x)=x+1, twice applies f twice: f(f(1))=f(2)=3.",
)

_entry(
    "py-context",
    theory=(
        "【with】__enter__/__exit__로 setup/teardown. 예외 시에도 exit 호출. "
        "【contextlib】@contextmanager로 yield 기반 CM. "
        "【용도】파일, lock, DB 트랜잭션, 임시 디렉터리. "
        "【exit 인자】type, value, traceback. True 반환 시 예외 억제. "
        "【async】async with, __aenter__/__aexit__."
    ),
    internals="with는 COMPILE_WITH opcode. exit에서 예외 전파 결정.",
    prac=["open with encoding", "contextlib.suppress", "ExitStack 여러 CM"],
    mist=["exit에서 예외 삼킴", "with 없이 open", "lock 미해제"],
    dbg=["__exit__ traceback", "contextvars 디버깅"],
    perf=["CM 오버헤드 미미", "nested with depth"],
    sec=["tempfile secure", "chmod in exit"],
    iv=["generator-based CM 한계?", "async with use case?"],
    code_expl="@contextmanager def cm: yield 'ok' → with cm() as v prints v.",
)

_entry(
    "py-generator",
    theory=(
        "【제너레이터】yield로 값 생산. 호출 시 generator 객체 반환(즉시 실행 X). "
        "【상태】지역 변수·instruction pointer 보존. next()로 재개. "
        "【메모리】전체 리스트 대신 한 번에 하나. 대용량 파일 라인 처리. "
        "【제너레이터 식】(x*2 for x in range(n)) lazy. "
        "【yield from】하위 제너레이터 위임."
    ),
    internals="PyGenObject에 gi_frame. StopIteration으로 종료. send/throw(고급).",
    prac=["read large file line by line", "pipeline map/filter as gen", "itertools"],
    mist=["generator 재사용(소진)", "yield in async confusion", "list comp when gen enough"],
    dbg=["gen.gi_frame.f_lineno", " exhausted StopIteration"],
    perf=["sys.getsizeof list vs gen", "batch yield"],
    sec=["gen infinite loop DoS"],
    iv=["iterator vs generator?", "yield from vs for?"],
    code_expl="g() yield 1,2 → list(g()) materialize to [1,2].",
)

_entry(
    "py-gil",
    theory=(
        "【GIL】CPython 전역 락. 한 시점 한 스레드만 바이트코드 실행. "
        "【이유】refcount thread-safety 단순화(역사적). "
        "【영향】CPU-bound multithread scaling 나쁨. I/O wait 시 GIL 해제. "
        "【대안】multiprocessing, concurrent.futures.ProcessPoolExecutor, C extension release GIL, PyPy, nogil 실험(버전 확인). "
        "【선택】I/O→asyncio/thread, CPU→process."
    ),
    internals="sys.setswitchinterval로 GIL 전환 주기. I/O opcode 전 GIL release.",
    prac=["ProcessPoolExecutor map", "numpy C side release", "benchmark threads vs processes"],
    mist=["thread로 CPU parallel", "GIL=no concurrency", "모든 Python GIL"],
    dbg=["top에서 100% one thread", "htop CPU underutilized"],
    perf=["vectorized numpy", "numba/cython hot path"],
    sec=["race on refcount C ext bug"],
    iv=["I/O에서 thread 유효 이유?", "asyncio와 GIL?"],
    code_expl="문자열은 I/O bound work와 CPU bound work 선택 가이드 출력.",
)

_entry(
    "py-exceptions",
    theory=(
        "【계층】BaseException → Exception → ValueError 등. KeyboardInterrupt/SystemExit는 잡지 않기. "
        "【try/except/else/finally】else는 예외 없을 때. finally는 항상. "
        "【raise from】체인 유지. __cause__. "
        "【ExceptionGroup】3.11+ 여러 예외 묶음. except* syntax. "
        "【EAFP】Easier to Ask Forgiveness. LBYL vs EAFP Pythonic."
    ),
    internals="traceback 객체 linked list. except는 타입 매칭 MRO.",
    prac=["custom exception hierarchy", "context manager + suppress", "log exc_info=True"],
    mist=["bare except", "except Exception: pass", "finally에서 return"],
    dbg=["traceback.print_exc", "pdb post_mortem"],
    perf=["exception for control flow slow"],
    sec=["정보 누출 in error message"],
    iv=["Exception vs Error?", "else 절 use case?"],
    code_expl="ValueError catch prints e. 구체 예외 먼저.",
)

_entry(
    "py-modules",
    theory=(
        "【모듈】.py 파일 하나. import 시 최상위 한 번 실행. "
        "【패키지】__init__.py(또는 namespace) 디렉터리. "
        "【import】absolute vs relative(.). from pkg import x. "
        "【sys.path】검색 경로. PYTHONPATH, site-packages. "
        "【순환 import】모듈 레벨 상호 import → Partially initialized. 구조 분리로 해결."
    ),
    internals="sys.modules 캐시. importlib machinery. .pyc invalidation by mtime.",
    prac=["src layout", "__init__에서 __all__", "lazy import in function"],
    mist=["from module import *", "circular at top level", "relative import in script"],
    dbg=["importlib.reload", "python -c import trace"],
    perf=["heavy import at startup", "TYPE_CHECKING guard"],
    sec=["import hook hijack"],
    iv=["namespace package?", "__all__ purpose?"],
    code_expl="import math → math module load, sqrt bound.",
)

# ── Dart (10) ──────────────────────────────────────────

_entry(
    "dart-hello",
    theory=(
        "【Dart】클라이언트(UI)·서버·CLI. Flutter UI, dart run, dart compile. "
        "【main】진입점. 모든 top-level은 library scope. "
        "【pub】pubspec.yaml 의존성. caret semver. pub get.lock. "
        "【컴파일】JIT(dev), AOT(release), dart2js(web). "
        "【SDK】dart --version으로 팀 고정."
    ),
    internals="VM 또는 AOT snapshot. Kernel binary intermediate. Tree shaking in release.",
    prac=["dart create cli", "fvm으로 SDK pin", "analysis_options.yaml"],
    mist=["global pub upgrade", "main 없는 script", "sdk constraint 누락"],
    dbg=["dart --observe", "print vs debugger"],
    perf=["AOT startup", "deferred loading"],
    sec=["dart:mirrors restricted in flutter"],
    iv=["JIT vs AOT tradeoff?", "pub vs npm?"],
    code_expl="main() 진입 → print stdout → Hello Dart.",
)

_entry(
    "dart-null",
    theory=(
        "【Sound null safety】기본 non-nullable. T? 만 null 허용. "
        "【연산자】?. null-aware call. ?? default. ! assert non-null(런타임 throw). "
        "【Flow analysis】if (x != null) 이후 promotion to T. "
        "【late】lazy init. late final. read before init → runtime error. "
        "【실무】API boundary에서 null parse 명시."
    ),
    internals="compiler inserts null check IR. promoted types in SSA.",
    prac=["json nullable fields", "?? chain vs early return", "required named params"],
    mist=["! 남용", "late everywhere", "Map[] without check"],
    dbg=["null check operator used on null", "flow analysis limit"],
    perf=["null check elimination after promote"],
    sec=["null deref less than C"],
    iv=["? vs late?", "required vs non-nullable?"],
    code_expl="maybeName null → ?? 'guest' → guest.",
)

_entry(
    "dart-async",
    theory=(
        "【Future】T 또는 error. complete once. "
        "【async/await】await suspend coroutine, resume on complete. "
        "【이벤트 루프】microtask queue 우선, then event queue. "
        "【then/catchError】콜백 스타일(legacy). unawaited futures 경고. "
        "【주의】async void 금지( public API). BuildContext after await → mounted check."
    ),
    internals="Dart isolate single-threaded event loop. Timer, I/O callbacks interleave.",
    prac=["Future.wait", "timeout on Future", "Stream from async*"],
    mist=["async void", "forget await", "setState after dispose"],
    dbg=["Zone for error", "dart devtools timeline"],
    perf=["unnecessary async", "microtask starvation"],
    sec=["unhandled async error"],
    iv=["Future vs Stream?", "microtask vs event?"],
    code_expl="fetch async returns 42. await in main prints 42.",
)

_entry(
    "dart-stream",
    theory=(
        "【Stream】비동기 이벤트 시퀀스. single-subscription vs broadcast. "
        "【listen】onData, onError, onDone. pause/resume. "
        "【async*】yield Stream generator. "
        "【StreamController】sink.add. close 필수. "
        "【변환】map, where, asyncMap, expand."
    ),
    internals="StreamSubscription linked to controller. backpressure via pause.",
    prac=["WebSocket channel", "Bloc stream", "cancel on dispose"],
    mist=["broadcast multiple listen miss", "controller not closed", "memory leak subscription"],
    dbg=["onCancel callback", "stream length await"],
    perf=["avoid sync map on huge stream", "buffer strategy"],
    sec=["unvalidated stream data"],
    iv=["single vs broadcast?", "StreamBuilder lifecycle?"],
    code_expl="async* yield 1,2 → length 2.",
)

_entry(
    "dart-isolate",
    theory=(
        "【Isolate】독립 메모리 heap. message passing만. no shared mutable. "
        "【spawn】Isolate.spawn(entry, message). SendPort/ReceivePort. "
        "【용도】CPU-heavy JSON parse, image encode. "
        "【Flutter】compute() wrapper. RootIsolateToken for plugins. "
        "【vs thread】race 없지만 복사 비용."
    ),
    internals="serialize message. transfer TypedData 가능. isolate group.",
    prac=["compute for heavy sort", "worker isolate pool", "benchmark copy cost"],
    mist=["shared static mutable", "spawn per tiny task", "main isolate block"],
    dbg=["Isolate.current.debugName", "timeout on receive"],
    perf=["batch messages", "transferable typed data"],
    sec=["deserialize untrusted isolate msg"],
    iv=["언제 isolate vs async?", "Flutter 왜 isolate?"],
    code_expl="main isolate prints. 별도 isolate는 별도 heap.",
)

_entry(
    "dart-classes",
    theory=(
        "【클래스】fields + methods. single inheritance. "
        "【생성자】generative 기본. named User.admin(). "
        "【factory】캐시·서브타입 반환. const 생성자는 compile-time constant. "
        "【initializer list】: field = expr before body. "
        "【this】instance reference. private _prefix library scope."
    ),
    internals="object header + fields. inline caches for method dispatch.",
    prac=["factory for cache", "const widget pattern", "immutable data class"],
    mist=["factory returns wrong type", "mutable in const", "leak this before init"],
    dbg=["constructor redirect", "stack on field init error"],
    perf=["const 객체 재사용", "avoid excessive allocation in build"],
    sec=["private is library not file"],
    iv=["factory vs generative?", "const constructor rule?"],
    code_expl="User(this.id) generative. print(User(1).id) → 1.",
)

_entry(
    "dart-functions",
    theory=(
        "【함수】top-level, method, closure. "
        "【화살표】=> expression body. "
        "【선택 인자】[a, b] optional positional. {a, b} named. required named. "
        "【tear-off】print vs (x) => print(x). "
        "【typedef】함수 타입 별칭."
    ),
    internals="closure captures context. tear-off is closure with bound receiver.",
    prac=["named params for API", "typedef for callback", "extension type callback"],
    mist=["optional positional 순서", "too many positional", "Function type public"],
    dbg=["breakpoint in closure"],
    perf=["inline small function", "avoid closure in hot loop if measurable"],
    sec=[],
    iv=["named vs optional?", "tear-off use?"],
    code_expl="add(2,3) => 5. fat arrow implicit return.",
)

_entry(
    "dart-mixins",
    theory=(
        "【Mixin】with MixinName. 다중 코드 재사용. "
        "【on】on Super restricts. linearization 순서. "
        "【mixin class】Dart 3 sealed hierarchy. "
        "【vs interface】implements는 계약, mixin은 구현 주입. "
        "【Flutter】SingleTickerProviderStateMixin."
    ),
    internals="C3 linearization. super chain resolved at compile.",
    prac=["State mixin", "JsonSerializable pattern", "on ListMixin"],
    mist=["mixin on wrong on", "diamond confusion", "state in mixin"],
    dbg=["noSuchMethod in mixin"],
    perf=["mixin method dispatch same as class"],
    sec=[],
    iv=["mixin vs abstract class?", "on 키워드?"],
    code_expl="Robot with Walk → walk() returns walk.",
)

_entry(
    "dart-patterns",
    theory=(
        "【Dart 3 patterns】switch expression, pattern matching. "
        "【sealed】closed hierarchy exhaustive switch. "
        "【destructure】(a,b) record, list [x,...y]. "
        "【guard】when clause. "
        "【실무】API result Success|Failure 모델."
    ),
    internals="pattern compile to type test + bind. exhaustiveness checker.",
    prac=["sealed Result type", "switch on record", "replace if-else chain"],
    mist=["non-exhaustive switch", "wildcard abuse", "pattern too complex"],
    dbg=["unreachable default warning"],
    perf=["switch table vs if chain"],
    sec=[],
    iv=["sealed vs enum?", "pattern vs cast?"],
    code_expl="switch 3 with int n>0 → pos.",
)

_entry(
    "dart-equality",
    theory=(
        "【==】operator equality. 기본은 identical(같은 객체). "
        "【hashCode】equal 객체면 같은 hash. hash map 키에 필수. "
        "【규칙】a==b → a.hashCode==b.hashCode. 역은 아님. "
        "【Equatable】flutter 패키지로 value equality 보일러플레이트 감소. "
        "【리스트】==는 deep 아님. element identical 비교."
    ),
    internals="identity hash vs overridden hashCode. concurrent hash map bucket.",
    prac=["Equatable in state", "Set of custom objects", "DeepCollectionEquality"],
    mist=["override == without hashCode", "mutable object as Set key", "list content compare with =="],
    dbg=["identical vs ==", "hash collision test"],
    perf=["cheap hashCode", "avoid deep equals in hot path"],
    sec=[],
    iv=["왜 hashCode 필요?", "identical when?"],
    code_expl="[1,2]==[1,2] false. 다른 heap 객체. identical만 true for same ref.",
    bad_code="class U {\n  @override bool operator ==(o) => o is U && o.id==id;\n  // hashCode 누락\n}",
    good_code="class U {\n  final int id;\n  U(this.id);\n  @override bool operator ==(Object o) => o is U && o.id==id;\n  @override int get hashCode => id.hashCode;\n}",
)

# ── Flutter (11) ──────────────────────────────────────────

_entry(
    "fl-intro",
    theory=(
        "【3 trees】Widget(config) → Element(lifecycle) → RenderObject(layout/paint). "
        "【Widget】immutable description. rebuild cheap. "
        "【Element】mount, update, unmount. key로 identity. "
        "【RenderObject】constraints in, size out. paint. "
        "【재빌드】setState/notify → element.markNeedsBuild → build() → diff → update render."
    ),
    internals="BuildOwner flushBuild. PipelineOwner layout→paint→composite. Layer tree for opacity/transform.",
    prac=["DevTools widget inspector", "why rebuild count", "const widget tree"],
    mist=["heavy work in build", "new GlobalKey each build", "confuse widget vs element"],
    dbg=["debugPrintRebuildDirtyWidgets", "timeline"],
    perf=["RepaintBoundary", "const", "ListView.builder"],
    sec=[],
    iv=["Widget immutable 이유?", "Element 없으면?"],
    code_expl="runApp → attach root element → render paragraph Hi.",
)

_entry(
    "fl-stateless",
    theory=(
        "【StatelessWidget】build만. 내부 상태 없음. "
        "【부모 데이터】constructor final fields. 부모 rebuild 시 새 config. "
        "【const】모든 필드 const면 const 생성자 → 재사용. "
        "【언제】표시만, 상태는 상위 Stateful/Provider. "
        "【테스트】pumpWidget으로 입력→출력."
    ),
    internals="Element.updateChild compares widget type+key. same type → update not replace.",
    prac=["split stateless presentation", "const Text everywhere possible", "Theme.of context"],
    mist=["stateless에 mutable field", "context in constructor", "async in build"],
    dbg=["widget tree highlight"],
    perf=["const subtree skip rebuild"],
    sec=[],
    iv=["stateless vs stateful choice?", "const 조건?"],
    code_expl="Hi extends StatelessWidget. build returns Text('Hi').",
)

_entry(
    "fl-stateful",
    theory=(
        "【StatefulWidget】Widget+State 분리. State가 mutable, Widget immutable. "
        "【setState】mark dirty → next frame build. "
        "【lifecycle】initState, didUpdateWidget, dispose. "
        "【dispose】Controller, StreamSubscription cancel. "
        "【mounted】async gap 후 if (!mounted) return."
    ),
    internals="State object lives across widget config changes. setState schedules frame callback.",
    prac=["TextEditingController dispose", "TabController vsync", "mounted guard"],
    mist=["setState after dispose", "forget dispose", "huge state object"],
    dbg=["FlutterError lifecycle", "reassemble"],
    perf=["setState minimal subtree", "ValueListenableBuilder"],
    sec=[],
    iv=["initState vs constructor?", "why two classes?"],
    code_expl="setState marks element dirty for rebuild.",
)

_entry(
    "fl-provider",
    theory=(
        "【Provider】InheritedWidget wrapper. context.watch/read. "
        "【ChangeNotifier】notifyListeners → rebuild listeners. "
        "【범위】Provider scope 트리 위치가 상태 소유권. "
        "【MultiProvider】여러 의존. "
        "【주의】watch in build, read in callback. context above provider."
    ),
    internals="InheritedElement dependOnInheritedWidget. selective rebuild via Selector.",
    prac=["ChangeNotifierProvider", "Consumer vs Selector", "Provider test override"],
    mist=["watch in onPressed", "provider too high", "notify every field change"],
    dbg=["ProviderNotFoundException", "rebuild spam"],
    perf=["Selector narrow rebuild", "Provider.value existing instance"],
    sec=[],
    iv=["Provider vs InheritedWidget?", "Riverpod 차이?"],
    code_expl="Provider wraps ChangeNotifier. watch rebuilds on notify.",
)

_entry(
    "fl-scroll",
    theory=(
        "【ListView】children vs builder. builder는 lazy. "
        "【GridView】crossAxisCount, extent. "
        "【shrinkWrap】unbounded parent 안에서. 성능 주의. "
        "【controller】ScrollController listener. "
        "【SotongDev】PageScroll 단일 primary scroll. nested scroll 피함."
    ),
    internals="Sliver protocol. cacheExtent prebuild offscreen. viewport offset.",
    prac=["ListView.builder 10k items", "CustomScrollView slivers", "RefreshIndicator"],
    mist=["ListView inside Column without height", "shrinkWrap huge list", "nested primary scroll"],
    dbg=["yellow black overflow", "scrollable.of"],
    perf=["itemExtent fixed", "prototypeItem", "addAutomaticKeepAlives"],
    sec=[],
    iv=["builder vs children?", "shrinkWrap when?"],
    code_expl="ListView.builder lazy builds visible children only.",
)

_entry(
    "fl-nav",
    theory=(
        "【Navigator】stack of Route. push/pop. "
        "【MaterialPageRoute】fullscreenDialog option. "
        "【go_router】declarative, deep link, web URL. "
        "【PopScope】willPop/back intercept. "
        "【전달】extra, path params, query."
    ),
    internals="Overlay entries. route transition animation. hero flights.",
    prac=["go_router ShellRoute", "pass result pop", "redirect auth guard"],
    mist=["nested navigator confusion", "context after pop", "memory leak route"],
    dbg=["NavigatorObserver", "route settings name"],
    perf=["heavy page in stack limit"],
    sec=["deep link validation"],
    iv=["push vs go?", "named route legacy?"],
    code_expl="Navigator.push adds route on stack. pop removes.",
)

_entry(
    "fl-perf-rebuild",
    theory=(
        "【rebuild】Element.markNeedsBuild → build(). "
        "【const】identical widget skip rebuild. "
        "【RepaintBoundary】별 layer cache paint. "
        "【DevTools】track rebuilds, timeline, memory. "
        "【anti】setState at root, anonymous closure in build."
    ),
    internals="RenderObject.markNeedsPaint vs markNeedsLayout. layer reuse.",
    prac=["const constructor audit", "Selector narrow", "ListView child extent"],
    mist=["GlobalKey abuse", "Opacity in list", "AnimatedBuilder whole tree"],
    dbg=["debugProfileBuildsEnabled", "timeline"],
    perf=["RepaintBoundary on chart", "avoid clip.antiAlias everywhere"],
    sec=[],
    iv=["repaint vs rebuild?", "const 한계?"],
    code_expl="const widgets subtree reuse when parent rebuilds.",
)

_entry(
    "fl-layout-row",
    theory=(
        "【Row/Column】Flex children. MainAxis/CrossAxis. "
        "【Expanded】flex share remaining space. "
        "【Flexible】loose vs tight fit. "
        "【overflow】unbounded width Row + long Text → yellow black. "
        "【Wrap】모바일 chip 줄바꿈."
    ),
    internals="Flex layout algorithm. constraints max width → flex distribute.",
    prac=["Expanded Text ellipsis", "LayoutBuilder responsive", "Intrinsic height"],
    mist=["Row without Expanded long text", "unbounded height Column+ListView", "Spacer in unbounded"],
    dbg=["debugPaintSizeEnabled", "overflow message"],
    perf=["deep flex nest expensive"],
    sec=[],
    iv=["Expanded vs Flexible?", "MainAxisSize.min?"],
    code_expl="Row Column flex layout main/cross axis alignment.",
)

_entry(
    "fl-test-widget",
    theory=(
        "【testWidgets】flutter test. pumpWidget, pump. "
        "【find】byType, byKey, text. "
        "【matcher】findsOneWidget, pumps. "
        "【interaction】tap, enterText, drag. "
        "【golden】screenshot compare."
    ),
    internals="WidgetTester binding test. fake async clock. platform goldens.",
    prac=["pump AndSettle", "mockito provider", "integration_test separate"],
    mist=["pump once async", "real network in widget test", "no MaterialApp wrapper"],
    dbg=["tester.printToConsole", "debugDumpApp"],
    perf=["goldens CI storage"],
    sec=[],
    iv=["widget vs integration?", "pump vs pumpAndSettle?"],
    code_expl="testWidgets pumps widget tree in test binding.",
)

_entry(
    "fl-web",
    theory=(
        "【Flutter Web】dart2js or wasm. CanvasKit vs HTML renderer. "
        "【빌드】flutter build web. base href. "
        "【URL】PathUrlStrategy hash vs path. "
        "【제한】SEO, file access, plugin support. "
        "【SotongDev】single scroll, touch scroll behavior."
    ),
    internals="DOM canvas or skwasm. service worker caching. PWA manifest.",
    prac=["firebase hosting SPA", "wasm experiment track", "renderer flag benchmark"],
    mist=["dart:io on web", "CORS ignore", "heavy CanvasKit first load"],
    dbg=["chrome devtools flutter", "wasm debug"],
    perf=["deferred loading", "tree shake icons"],
    sec=["XSS in web plugin", "CSP headers"],
    iv=["CanvasKit vs skwasm?", "SEO options?"],
    code_expl="flutter build web outputs index.html + main.dart.js.",
)

_entry(
    "fl-material",
    theory=(
        "【MaterialApp】app shell. theme, routes, locale. "
        "【ThemeData】ColorScheme, TextTheme. Material 3 fromSeed. "
        "【Theme.of(context)】inherit theme. "
        "【dark】ThemeMode system/dark/light. "
        "【Component】AppBar, Scaffold, FAB material specs."
    ),
    internals="MaterialStateProperty resolve. ink splash MaterialInkController.",
    prac=["ColorScheme.fromSeed brand", "ThemeExtension custom", "Cupertino hybrid iOS"],
    mist=["hardcoded colors", "theme not passed child", "brightness mismatch status bar"],
    dbg=["theme inspector"],
    perf=["avoid shadow expensive"],
    sec=[],
    iv=["Material vs Cupertino?", "ThemeMode?"],
    code_expl="ThemeData defines app-wide colors typography.",
)

# compare lesson
_entry(
    "compare-python-dart",
    theory=(
        "【Python】동적 타입, GIL, 풍부한 데이터/ML 생태계, 스크립트·백엔드·자동화. "
        "【Dart】sound null safety, isolate, AOT/JIT, Flutter UI 최적화. "
        "【실행】CPython 인터프리트 vs Dart AOT mobile. "
        "【타입】런타임 vs 컴파일 타임+flow analysis. "
        "【선택】팀 스택, 배포 타깃, UI 필요 여부, 성능 요구, 기존 라이브러리."
    ),
    internals="Python refcount+GIL. Dart VM optimizing compiler. FFI 서로 가능하나 주 스택은 다름.",
    prac=["동일 REST client 두 언어", "팀 기술선택 ADR", "microbench 오해 교정"],
    mist=["문법만 비교", "벤치 하나로 결론", "런타임 모델 무시"],
    dbg=["각 언어 analyzer/linter", "동일 테스트 스펙"],
    perf=["AOT startup vs Python cold start", "UI 60fps는 Dart Flutter"],
    sec=["타입 검증 시점", "dependency audit 도구"],
    iv=["Null safety 효과?", "GIL이 웹서버에?"],
    code_expl="Python comprehension vs Dart map 동일 변환 [2,4,6].",
)

# ── 추가 1차 보강 (10) ──────────────────────────────────────────

_entry(
    "py-types",
    sum_="Python은 동적 타입이지만 실행 시점에 타입이 존재하며, 내장형·진실성·타입 검사 규칙을 이해해야 한다.",
    theory=(
        "【동적 타입】변수는 이름→객체 참조. 타입은 객체에 붙음. "
        "【내장형】int(임의 정밀), float(IEEE754), str(불변 Unicode), bool(int 서브클래스), NoneType. "
        "【진실성】빈 컨테이너·0·None은 Falsy. __bool__/__len__ 커스텀. "
        "【검사】isinstance(obj, cls) 권장. type(x)==int는 서브클래스 무시. "
        "【typing】힌트는 정적 분석용. mypy/pyright와 함께 쓰면 런타임 전 오류 감소."
    ),
    internals="PyObject 헤더(refcount+type*). small int cache -5~256. str interning.",
    prac=["mypy 점진 도입", "isinstance 다형성", "Decimal로 금액"],
    mist=["is vs ==", "float 금액", "Any 남용"],
    dbg=["type(), repr()", "NaN 비교"],
    perf=["str join vs + in loop", "int→float 승격"],
    sec=["타입 혼동 검증 우회"],
    iv=["bool이 int인 이유?", "None 단일톤?"],
    code_expl="type(1), type(1.0), type('a')는 서로 다른 타입 객체.",
)

_entry(
    "py-collections",
    theory=(
        "【list】가변 순서 시퀀스. 【tuple】불변. dict key·set 원소로 사용. "
        "【set】해시 가능 원소만. 중복 제거·멤버십 O(1) 평균. "
        "【dict】3.7+ 삽입 순서 보장. 키는 hashable. "
        "【선택】순서+중복→list, 불변 레코드→tuple, 매핑→dict, 유일 집합→set."
    ),
    internals="dict/set은 hash table. list는 dynamic array over-allocate.",
    prac=["Counter, defaultdict", "dict comprehension", "frozen set"],
    mist=["list를 set key로", "mutable tuple item", "shallow copy 함정"],
    dbg=["KeyError vs get", "hash unhashable"],
    perf=["deque for queue", "set for membership"],
    sec=[],
    iv=["dict ordered 보장 버전?", "set vs list in?"],
    code_expl="set {1,2,2} → {1,2}. dict['a'] 해시 조회.",
)

_entry(
    "dart-vars",
    theory=(
        "【var】타입 추론. 명시 타입 권장(public API). "
        "【final】한 번 할당 후 재할당 불가. 런타임 상수. "
        "【const】컴파일 타임 상수. const 객체 canonicalize. "
        "【선택】변하지 않으면 final, 컴파일 타임 확정이면 const."
    ),
    internals="const 폴딩 during compilation. final field promotion in constructor.",
    prac=["final API fields", "const widget literals", "lint prefer_final"],
    mist=["var everywhere", "const with runtime value", "final late confusion"],
    dbg=["const eval error message"],
    perf=["const reduces rebuild/allocation"],
    sec=[],
    iv=["final vs const?", "var vs explicit?"],
    code_expl="const pi, final name → print Dev 3.14",
)

_entry(
    "fl-padding",
    theory=(
        "【Padding】EdgeInsets로 자식 주변 여백. "
        "【SizedBox】고정 width/height 또는 spacer. Container보다 가벼움. "
        "【Container】padding+decoration+constraints 합성. 단순 간격엔 SizedBox. "
        "【모바일】과도한 padding은 콘텐츠 영역 축소. PageScroll 단일 스크롤 유지."
    ),
    internals="RenderPadding applies offset to child layout. constraints shrink.",
    prac=["EdgeInsets.symmetric", "SafeArea", "MediaQuery padding"],
    mist=["empty Container for space", "double padding nest", "unbounded padding"],
    dbg=["yellow overflow padding"],
    perf=["prefer SizedBox over Container"],
    sec=[],
    iv=["Padding vs margin?", "SafeArea when?"],
    code_expl="SizedBox는 명시적 크기 제약만 전달하는 경량 위젯.",
)

_entry(
    "fund-variable",
    theory=(
        "【바인딩】변수는 이름→값(또는 객체 참조) 연결. Python/Dart 모두 이름은 참조. "
        "【값 vs 참조】대입은 참조 재바인딩. 객체 내용 변경은 별개. "
        "【스코프】이름은 블록/함수/모듈 단위로 가시성 결정. "
        "【불변】불변 객체(str, tuple)도 참조는 바꿀 수 있음."
    ),
    internals="CPython frame locals dict. Dart lexical scope static resolution.",
    prac=["immutable default pattern", "copy before mutate shared"],
    mist=["참조=복사", "global 남용", "shadowing"],
    dbg=["id() same object", "NameError scope"],
    perf=[],
    sec=[],
    iv=["pass by value 언어와 차이?", "shadowing bug?"],
    code_expl="x=1 binding. rebind x=2는 새 객체 연결.",
)

_entry(
    "fund-exception",
    theory=(
        "【예외】정상 흐름 밖 실패 신호. 구체 타입으로 catch. "
        "【vs 코드】-1 return보다 스택 unwinding·컨텍스트 보존. "
        "【전파】처리 못하면 caller로. finally는 정리 보장. "
        "【설계】예상 가능 실패는 Result 타입도 검토."
    ),
    internals="stack traceback linked. Python except MRO match.",
    prac=["custom hierarchy", "log exc_info", "retry only transient"],
    mist=["bare except", "swallow", "exception control flow"],
    dbg=["post mortem pdb", "cause chain"],
    perf=["exception hot path slow"],
    sec=["error message leak"],
    iv=["checked exception?", "finally return?"],
    code_expl="assert 1+1==2 passes. -O removes assert.",
)

PHASE1_DOMAINS = frozenset({"fundamentals", "python", "dart", "flutter"})
CORE_LESSON_IDS = frozenset(CORE_DEPTH.keys())
