# -*- coding: utf-8 -*-
from pathlib import Path

items = [
    ("learning", "시작·학습관리", [
        "홈·대시보드", "맞춤형 학습 로드맵", "오늘 학습일정", "연속 학습",
        "즐겨찾기", "퀴즈·시험", "용어집", "전체 검색",
    ]),
    ("fundamentals", "개발자 기본지식", [
        "컴퓨터 기본구조", "운영체제", "프로세스와 스레드", "메모리", "파일시스템",
        "네트워크", "HTTP 기초", "데이터 표현", "자료구조", "알고리즘", "객체지향",
        "함수형 프로그래밍", "병렬·동시·비동기", "예외와 오류처리", "정규표현식",
        "소프트웨어 생명주기",
    ]),
    ("python", "Python", [
        "Python 입문", "Python 문법", "변수·자료형", "함수와 모듈", "객체지향 Python",
        "예외처리", "파일·입출력 처리", "타입힌트", "내장·표준 라이브러리", "순자료구조",
        "컨텍스트 매니저", "비동기 Python", "테스트", "성능·메모리", "패키징·환경변수",
        "API·웹개발", "데이터분석", "자동화", "AI·머신러닝 활용", "Python 미니 프로젝트",
        "Python 심화 연습",
    ]),
    ("dart_flutter", "Dart·Flutter", [
        "Dart 입문", "Dart 문법", "Null Safety", "변수", "함수와 클래스",
        "클래스·객체·상속", "열거형", "확장·Mixin", "Future와 Stream", "Isolate",
        "예외처리", "패키지·라이브러리", "Dart 테스트", "Flutter 입문", "Widget",
        "Layout", "상태관리", "Navigation", "Form·입력검증", "네트워크·API", "로컬 저장",
        "Firebase", "반응형 UI", "성능 최적화", "Flutter Web", "Android·iOS 배포",
        "접근성", "Flutter 테스트", "Flutter 미니 프로젝트", "Dart·Flutter 심화 연습",
    ]),
    ("tools", "개발도구·IDE", [
        "VS Code", "Visual Studio", "Android Studio", "Cursor AI", "터미널·명령줄",
        "Git", "GitHub", "디버거 활용", "API 테스트 도구", "데이터베이스 도구",
        "개발환경 구성", "확장 프로그램 관리", "단축키·생산성",
    ]),
    ("practical", "실무 개발", [
        "요구사항 분석", "화면·기능 설계", "데이터 모델링", "API 설계", "데이터베이스",
        "인증·권한", "로그", "설정관리", "에러처리", "테스트 전략", "코드리뷰",
        "리팩터링", "성능 최적화", "배포", "보안 실무", "모니터링", "장애대응", "문서화",
        "팀워크·커뮤니케이션", "프로젝트 관리실무",
    ]),
    ("senior", "5년 이상", [
        "클린코드", "SOLID", "리팩터링", "아키텍처", "디자인 패턴", "모듈화",
        "대규모 코드 관리", "기술부채", "성능 분석", "가용성 설계", "분산시스템 기초",
        "확장성", "내결함성", "운영 가능성", "보안설계", "데이터 일관성", "의사결정 기록",
        "기술리더십", "멘토링", "코드베이스 거버넌스", "레거시 개선", "시스템 설계 실무",
    ]),
    ("ai", "AI 시대", [
        "AI 기본개념", "생성형 AI", "LLM 기본개념", "프롬프트 작성", "AI 코드 생성",
        "Cursor 활용", "GitHub Copilot 활용", "AI 코드리뷰", "AI 테스트 작성", "AI 디버깅",
        "AI 최적화", "RAG", "임베딩·벡터검색", "AI API 연동", "에이전트 설계",
        "MCP·도구연동", "로컬 AI", "AI 보안", "저작권·윤리·법", "AI 운영 실무",
        "AI 개발 워크플로", "AI 시대 개발자 역량",
    ]),
    ("projects", "프로젝트", [
        "Python 미니프로젝트", "Flutter 미니프로젝트", "API 프로젝트", "데이터베이스 프로젝트",
        "자동화 프로젝트", "AI 연동 프로젝트", "코드리뷰 실습", "배포 실습", "리팩터링 실습",
        "시스템 설계 실습",
    ]),
    ("resources", "자료·관리", [
        "학습 통계", "명령어 모음", "단축키 모음", "코드 스니펫 모음", "실무체크리스트 모음",
        "인터뷰질문 모음", "자료 출처", "업데이트 이력",
    ]),
]

ROUTES = {
    1: "/",
    2: "/roadmap",
    3: "/today",
    4: "/progress",
    5: "/bookmarks",
    6: "/quizzes",
    7: "/glossary",
    8: "/search",
    75: "/compare/python-dart",
    163: "/progress",
    164: "/glossary",
    165: "/glossary",
    166: "/search",
    167: "/search",
    168: "/search",
    169: "/settings",
    170: "/settings",
}

PROJECT_ROUTES = {
    153: "/project/python-mini",
    154: "/project/flutter-mini",
    155: "/project/api",
    156: "/project/database",
    157: "/project/automation",
    158: "/project/ai",
    159: "/project/code-review",
    160: "/project/deploy",
    161: "/project/refactor",
    162: "/project/system-design",
}

DOMAIN_RANGES = [
    (9, 24, "/domain/fundamentals"),
    (25, 45, "/domain/python"),
    (46, 74, "/domain/dart"),
    (76, 88, "/domain/tools"),
    (89, 108, "/domain/practical"),
    (109, 130, "/domain/senior"),
    (131, 152, "/domain/ai"),
]


def route_for(n: int) -> str:
    if n in ROUTES:
        return ROUTES[n]
    if n in PROJECT_ROUTES:
        return PROJECT_ROUTES[n]
    for start, end, route in DOMAIN_RANGES:
        if start <= n <= end:
            return route
    if n == 75:
        return "/compare/python-dart"
    return f"/menu/menu-{n:02d}"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'")


lines = [
    "import '../models/menu.dart';",
    "",
    "MenuItem _item(int n, String title, String route, {String? prefix}) {",
    "  return MenuItem(",
    "    id: 'menu-${n.toString().padLeft(2, '0')}',",
    "    number: n,",
    "    title: title,",
    "    route: route,",
    "    lessonPrefix: prefix,",
    "  );",
    "}",
    "",
    "final List<MenuGroup> menuCatalog = [",
]

num = 0
for gid, gtitle, titles in items:
    lines.append(f"  MenuGroup(id: '{gid}', title: '{esc(gtitle)}', items: [")
    for title in titles:
        num += 1
        route = route_for(num)
        prefix = f"menu-{num:02d}" if num >= 9 else None
        if prefix:
            lines.append(
                f"    _item({num}, '{esc(title)}', '{route}', prefix: '{prefix}'),"
            )
        else:
            lines.append(f"    _item({num}, '{esc(title)}', '{route}'),")
    lines.append("  ]),")

lines.extend([
    "];",
    "",
    "MenuItem? menuItemById(String id) {",
    "  for (final g in menuCatalog) {",
    "    for (final item in g.items) {",
    "      if (item.id == id) return item;",
    "    }",
    "  }",
    "  return null;",
    "}",
    "",
    "MenuItem? menuItemByNumber(int number) {",
    "  for (final g in menuCatalog) {",
    "    for (final item in g.items) {",
    "      if (item.number == number) return item;",
    "    }",
    "  }",
    "  return null;",
    "}",
])

out = Path(__file__).resolve().parents[1] / "lib" / "data" / "menu_catalog.dart"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {num} items -> {out}")
