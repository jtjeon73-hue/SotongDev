import 'dart:io';

import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/models/enums.dart';
import 'package:sotong_dev/models/lesson.dart';

enum ContentGrade { a, b, c, d }

class GradeResult {
  GradeResult({
    required this.lesson,
    required this.grade,
    required this.score,
    required this.reasons,
  });

  final Lesson lesson;
  final ContentGrade grade;
  final int score;
  final List<String> reasons;
}

const _templatePhrases = [
  '매우 중요합니다',
  '자주 사용됩니다',
  '잘 이해해 두는 것이 좋습니다',
  '다음 예제를 살펴보겠습니다',
  '상황에 맞게 사용해야 합니다',
  '핵심 개념 이해',
  '다음 단계 학습 경로 파악',
  '코드리뷰 체크리스트에 항목 추가',
  '작은 모듈에 적용',
];

String _domainGroup(ContentDomain d) {
  return switch (d) {
    ContentDomain.fundamentals => '개발 기본',
    ContentDomain.python => 'Python',
    ContentDomain.dart => 'Dart',
    ContentDomain.flutter => 'Flutter',
    ContentDomain.tools => '개발도구',
    ContentDomain.practical => '실무 개발',
    ContentDomain.senior => '5년 이상 경력',
    ContentDomain.ai => 'AI 개발',
    ContentDomain.projects => '프로젝트',
    ContentDomain.resources => '자료·관리',
    ContentDomain.learning => '학습관리',
  };
}

double _jaccard(String a, String b) {
  final sa = a
      .toLowerCase()
      .replaceAll(RegExp(r'[^\w가-힣\s]'), ' ')
      .split(RegExp(r'\s+'))
      .where((w) => w.length > 1)
      .toSet();
  final sb = b
      .toLowerCase()
      .replaceAll(RegExp(r'[^\w가-힣\s]'), ' ')
      .split(RegExp(r'\s+'))
      .where((w) => w.length > 1)
      .toSet();
  if (sa.isEmpty || sb.isEmpty) return 0;
  final inter = sa.intersection(sb).length;
  final union = sa.union(sb).length;
  return inter / union;
}

GradeResult gradeLesson(Lesson lesson) {
  var score = 0;
  final reasons = <String>[];

  final bodyLen =
      lesson.summary.length +
      lesson.theory.length +
      lesson.internals.length +
      lesson.easyExplanation.length;
  final paragraphCount = [
    lesson.theory,
    lesson.internals,
    lesson.easyExplanation,
    lesson.summary,
  ].where((t) => t.contains('.') || t.contains('。') || t.contains('\n')).length;

  if (bodyLen >= 1200) {
    score += 25;
  } else if (bodyLen >= 700) {
    score += 18;
    reasons.add('본문 분량 보통($bodyLen자)');
  } else if (bodyLen >= 350) {
    score += 10;
    reasons.add('본문 분량 짧음($bodyLen자)');
  } else {
    score += 2;
    reasons.add('본문 분량 매우 짧음($bodyLen자)');
  }

  if (paragraphCount >= 4) {
    score += 8;
  } else {
    reasons.add('문단·섹션 부족');
  }

  if (lesson.theory.length >= 400) {
    score += 15;
  } else if (lesson.theory.length >= 200) {
    score += 8;
  } else if (lesson.theory.length >= 80) {
    score += 4;
    reasons.add('이론 설명 짧음');
  } else {
    reasons.add('이론 설명 매우 짧음');
  }

  if (lesson.internals.length >= 120) {
    score += 10;
  } else if (lesson.internals.length >= 60) {
    score += 5;
  } else {
    reasons.add('내부 동작 설명 부족');
  }

  if (lesson.codeExamples.isNotEmpty) score += 8;
  if (lesson.badExamples.isNotEmpty && lesson.improvedExamples.isNotEmpty) {
    score += 10;
  } else {
    reasons.add('잘못된/개선 예제 쌍 부족');
  }

  final explained = [
    ...lesson.codeExamples,
    ...lesson.improvedExamples,
  ].where((c) => (c.explanation ?? '').length >= 20).length;
  if (explained > 0) {
    score += 8;
  } else {
    reasons.add('코드 해설 없음');
  }

  if (lesson.practicalCases.length >= 3) {
    score += 8;
  } else if (lesson.practicalCases.isNotEmpty) {
    score += 4;
  } else {
    reasons.add('실무 사례 부족');
  }

  if (lesson.commonMistakes.length >= 2 && lesson.debugTips.length >= 2) {
    score += 6;
  } else {
    reasons.add('오류·디버깅 내용 부족');
  }

  if (lesson.performanceNotes.isNotEmpty || lesson.securityNotes.isNotEmpty) {
    score += 4;
  }

  if (lesson.interviewQuestions.length >= 2) score += 4;

  final sim = _jaccard(lesson.summary, lesson.theory);
  if (sim > 0.55) {
    score -= 12;
    reasons.add('요약·이론 중복 의심(${(sim * 100).toStringAsFixed(0)}%)');
  }

  var templateHits = 0;
  final allText =
      '${lesson.summary} ${lesson.theory} ${lesson.easyExplanation} '
      '${lesson.objectives.join(' ')} ${lesson.practicalCases.join(' ')}';
  for (final p in _templatePhrases) {
    if (allText.contains(p)) templateHits++;
  }
  if (templateHits >= 3) {
    score -= 10;
    reasons.add('템플릿 문구 반복($templateHits건)');
  } else if (templateHits >= 1) {
    score -= 4;
  }

  if (lesson.theory.contains('【') && lesson.theory.contains('】')) {
    score += 6;
  }

  score = score.clamp(0, 100);

  final grade = switch (score) {
    >= 75 => ContentGrade.a,
    >= 55 => ContentGrade.b,
    >= 35 => ContentGrade.c,
    _ => ContentGrade.d,
  };

  return GradeResult(
    lesson: lesson,
    grade: grade,
    score: score,
    reasons: reasons,
  );
}

void main() {
  final results = allLessons.map(gradeLesson).toList();
  final byDomain = <String, Map<ContentGrade, int>>{};
  final gradeTotals = {for (final g in ContentGrade.values) g: 0};

  for (final r in results) {
    final group = _domainGroup(r.lesson.domain);
    byDomain.putIfAbsent(
      group,
      () => {for (final g in ContentGrade.values) g: 0},
    );
    byDomain[group]![r.grade] = (byDomain[group]![r.grade] ?? 0) + 1;
    gradeTotals[r.grade] = (gradeTotals[r.grade] ?? 0) + 1;
  }

  final phase1Domains = {
    ContentDomain.fundamentals,
    ContentDomain.python,
    ContentDomain.dart,
    ContentDomain.flutter,
  };
  final phase1 = results.where((r) => phase1Domains.contains(r.lesson.domain));
  final phase1Cd =
      phase1
          .where((r) => r.grade == ContentGrade.c || r.grade == ContentGrade.d)
          .toList()
        ..sort((a, b) => a.score.compareTo(b.score));

  final buf = StringBuffer()
    ..writeln('# SotongDev 콘텐츠 품질 분석 보고서')
    ..writeln()
    ..writeln('생성일: ${DateTime.now().toIso8601String().split('T').first}')
    ..writeln('전체 강의: ${allLessons.length}개')
    ..writeln()
    ..writeln('## 전체 등급 분포')
    ..writeln('| 등급 | 개수 | 설명 |')
    ..writeln('|------|------|------|')
    ..writeln('| A | ${gradeTotals[ContentGrade.a]} | 기술 교재 수준 |')
    ..writeln('| B | ${gradeTotals[ContentGrade.b]} | 기본 설명 충분, 실무 보강 필요 |')
    ..writeln('| C | ${gradeTotals[ContentGrade.c]} | 설명 짧고 예제 중심 |')
    ..writeln('| D | ${gradeTotals[ContentGrade.d]} | 형식적이거나 내용 거의 없음 |')
    ..writeln()
    ..writeln('## 분야별 A/B/C/D')
    ..writeln('| 분야 | A | B | C | D |')
    ..writeln('|------|---|---|---|---|');

  for (final entry in byDomain.entries) {
    final m = entry.value;
    buf.writeln(
      '| ${entry.key} | ${m[ContentGrade.a]} | ${m[ContentGrade.b]} | '
      '${m[ContentGrade.c]} | ${m[ContentGrade.d]} |',
    );
  }

  buf
    ..writeln()
    ..writeln('## 1차 보강 우선 대상 (개발 기본·Python·Dart·Flutter C/D)')
    ..writeln('| ID | 제목 | 등급 | 점수 | 주요 이유 |')
    ..writeln('|----|------|------|------|-----------|');

  for (final r in phase1Cd.take(60)) {
    final g = switch (r.grade) {
      ContentGrade.a => 'A',
      ContentGrade.b => 'B',
      ContentGrade.c => 'C',
      ContentGrade.d => 'D',
    };
    final reason = r.reasons.take(2).join('; ');
    buf.writeln(
      '| ${r.lesson.id} | ${r.lesson.title} | $g | ${r.score} | $reason |',
    );
  }

  final reportPath = Directory.current.path.contains('tool')
      ? '../docs/content-quality-report.md'
      : 'docs/content-quality-report.md';
  File(reportPath).writeAsStringSync(buf.toString());

  stdout.writeln('=== Content Quality Grades ===');
  stdout.writeln('A: ${gradeTotals[ContentGrade.a]}');
  stdout.writeln('B: ${gradeTotals[ContentGrade.b]}');
  stdout.writeln('C: ${gradeTotals[ContentGrade.c]}');
  stdout.writeln('D: ${gradeTotals[ContentGrade.d]}');
  stdout.writeln('Phase-1 C/D: ${phase1Cd.length}');
  stdout.writeln('Report: $reportPath');
}
