import 'dart:io';
import 'dart:math';

import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/models/enums.dart';

enum AuditGrade {
  pass('통과'),
  supplement('보완 권장'),
  duplicateSuspect('중복 의심'),
  thinContent('내용 부족'),
  codeNeedsVerify('코드 검증 필요'),
  freshnessCheck('최신 확인 필요'),
  sourceCheck('출처 확인 필요');

  const AuditGrade(this.label);
  final String label;
}

class AuditFinding {
  AuditFinding({
    required this.grade,
    required this.category,
    required this.id,
    required this.message,
  });

  final AuditGrade grade;
  final String category;
  final String id;
  final String message;
}

void main() {
  final findings = <AuditFinding>[];
  final lessonById = {for (final l in allLessons) l.id: l};

  // --- Sentence similarity (summary vs theory) ---
  for (final lesson in allLessons) {
    final sim = _jaccardSimilarity(lesson.summary, lesson.theory);
    if (sim > 0.65) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.duplicateSuspect,
          category: 'lesson',
          id: lesson.id,
          message: 'summary/theory 유사도 ${(sim * 100).toStringAsFixed(0)}%',
        ),
      );
    }
    if (lesson.summary.length < 40 || lesson.theory.length < 80) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.thinContent,
          category: 'lesson',
          id: lesson.id,
          message:
              '요약·이론 길이 부족 (summary=${lesson.summary.length}, theory=${lesson.theory.length})',
        ),
      );
    }
    if (lesson.sources.isEmpty) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.sourceCheck,
          category: 'lesson',
          id: lesson.id,
          message: '출처 없음',
        ),
      );
    }
    if (lesson.reviewStatus == ReviewStatus.needsReview ||
        lesson.reviewStatus == ReviewStatus.versionCheck) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.freshnessCheck,
          category: 'lesson',
          id: lesson.id,
          message: '검토 상태: ${lesson.reviewStatus.label}',
        ),
      );
    }
    if (lesson.domain == ContentDomain.senior && lesson.theory.length < 200) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.thinContent,
          category: 'senior',
          id: lesson.id,
          message: '5년 이상 과정 설명 깊이 부족',
        ),
      );
    }
    for (final bad in lesson.badExamples) {
      for (final good in lesson.improvedExamples) {
        final codeSim = _normalizedCodeSimilarity(bad.code, good.code);
        if (codeSim > 0.85 && bad.isBadExample) {
          findings.add(
            AuditFinding(
              grade: AuditGrade.duplicateSuspect,
              category: 'code',
              id: bad.id,
              message: '나쁜/개선 예제 코드 유사도 ${(codeSim * 100).toStringAsFixed(0)}%',
            ),
          );
        }
      }
    }
    for (final c in [
      ...lesson.codeExamples,
      ...lesson.badExamples,
      ...lesson.improvedExamples,
    ]) {
      if (c.runMethod == null || c.runMethod!.isEmpty) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.supplement,
            category: 'code',
            id: c.id,
            message: '실행 방법 누락',
          ),
        );
      }
      if (c.exampleType == CodeExampleType.runnable &&
          c.verificationStatus == VerificationStatus.needsReview) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.codeNeedsVerify,
            category: 'code',
            id: c.id,
            message: '실행형이나 검증 미완료',
          ),
        );
      }
      if (c.exampleType == CodeExampleType.pseudocode &&
          c.expectedOutput != '(의사코드)' &&
          !c.expectedOutput.contains('비권장')) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.supplement,
            category: 'code',
            id: c.id,
            message: '의사코드인데 실행 출력처럼 표시',
          ),
        );
      }
    }
  }

  // --- Cross-lesson duplicate summaries ---
  final summaryMap = <String, List<String>>{};
  for (final l in allLessons) {
    final key = _normalize(l.summary);
    summaryMap.putIfAbsent(key, () => []).add(l.id);
  }
  for (final entry in summaryMap.entries) {
    if (entry.key.length > 30 && entry.value.length > 1) {
      for (final id in entry.value) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.duplicateSuspect,
            category: 'lesson',
            id: id,
            message: '동일 요약 공유: ${entry.value.take(3).join(", ")}',
          ),
        );
      }
    }
  }

  // --- Quiz checks ---
  final quizFingerprints = <String, List<String>>{};
  final answerDist = List.filled(4, 0);
  final typeDist = <QuizType, int>{};
  for (final q in allQuizzes) {
    answerDist[q.correctIndex]++;
    typeDist[q.type] = (typeDist[q.type] ?? 0) + 1;
    final fp = _normalize(q.question) + _normalize(q.choices.join('|'));
    quizFingerprints.putIfAbsent(fp, () => []).add(q.id);
    for (final lid in q.relatedLessonIds) {
      if (!lessonById.containsKey(lid)) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.supplement,
            category: 'quiz',
            id: q.id,
            message: '존재하지 않는 레슨 참조: $lid',
          ),
        );
      }
    }
    if (q.choices.toSet().length < q.choices.length) {
      findings.add(
        AuditFinding(
          grade: AuditGrade.duplicateSuspect,
          category: 'quiz',
          id: q.id,
          message: '보기 중복',
        ),
      );
    }
  }
  for (final entry in quizFingerprints.entries) {
    if (entry.value.length > 1) {
      for (final id in entry.value) {
        findings.add(
          AuditFinding(
            grade: AuditGrade.duplicateSuspect,
            category: 'quiz',
            id: id,
            message: '중복 퀴즈 패턴',
          ),
        );
      }
    }
  }

  // --- Stats ---
  stdout.writeln('=== SotongDev Content Quality Audit ===\n');
  _printStats();

  final byGrade = <AuditGrade, List<AuditFinding>>{};
  for (final f in findings) {
    byGrade.putIfAbsent(f.grade, () => []).add(f);
  }
  for (final grade in AuditGrade.values) {
    final list = byGrade[grade] ?? [];
    stdout.writeln('\n${grade.label}: ${list.length}');
    for (final f in list.take(8)) {
      stdout.writeln('  [${f.category}] ${f.id}: ${f.message}');
    }
    if (list.length > 8) {
      stdout.writeln('  ... 외 ${list.length - 8}건');
    }
  }

  stdout.writeln('\n퀴즈 유형별:');
  for (final e in typeDist.entries) {
    stdout.writeln('  ${e.key.label}: ${e.value}');
  }
  stdout.writeln('\n정답 번호 분포:');
  for (var i = 0; i < 4; i++) {
    stdout.writeln(
      '  ${i + 1}번: ${answerDist[i]} (${(answerDist[i] / allQuizzes.length * 100).toStringAsFixed(1)}%)',
    );
  }

  final errors = findings
      .where(
        (f) =>
            f.grade == AuditGrade.duplicateSuspect ||
            f.grade == AuditGrade.thinContent ||
            f.grade == AuditGrade.codeNeedsVerify,
      )
      .length;

  stdout.writeln('\n총 발견: ${findings.length} (중복·부족·코드검증: $errors)');
  // Audit is informational; validate_content.dart enforces hard errors
}

void _printStats() {
  final byDomain = <ContentDomain, int>{};
  final byDiff = <Difficulty, int>{};
  final byCareer = <CareerLevel, int>{};
  final byLang = <String, int>{};
  var runnable = 0, snippet = 0, pseudo = 0, incorrect = 0;
  var withSource = 0, withReview = 0, needsFresh = 0;

  for (final l in allLessons) {
    byDomain[l.domain] = (byDomain[l.domain] ?? 0) + 1;
    byDiff[l.difficulty] = (byDiff[l.difficulty] ?? 0) + 1;
    byCareer[l.careerLevel] = (byCareer[l.careerLevel] ?? 0) + 1;
    if (l.sources.isNotEmpty) withSource++;
    if (l.reviewedAt.isNotEmpty) withReview++;
    if (l.reviewStatus == ReviewStatus.needsReview ||
        l.reviewStatus == ReviewStatus.versionCheck) {
      needsFresh++;
    }
    for (final c in [
      ...l.codeExamples,
      ...l.badExamples,
      ...l.improvedExamples,
    ]) {
      byLang[c.language] = (byLang[c.language] ?? 0) + 1;
      switch (c.exampleType) {
        case CodeExampleType.runnable:
          runnable++;
        case CodeExampleType.snippet:
        case CodeExampleType.widget:
        case CodeExampleType.configuration:
        case CodeExampleType.command:
          snippet++;
        case CodeExampleType.pseudocode:
          pseudo++;
        case CodeExampleType.incorrect:
          incorrect++;
      }
    }
  }

  stdout.writeln('강의: ${allLessons.length}, 퀴즈: ${allQuizzes.length}');
  stdout.writeln(
    '분야별: ${byDomain.entries.map((e) => '${e.key.label}=${e.value}').join(", ")}',
  );
  stdout.writeln(
    '난이도별: ${byDiff.entries.map((e) => '${e.key.label}=${e.value}').join(", ")}',
  );
  stdout.writeln(
    '경력별: ${byCareer.entries.map((e) => '${e.key.label}=${e.value}').join(", ")}',
  );
  stdout.writeln(
    '언어별 코드: ${byLang.entries.map((e) => '${e.key}=${e.value}').join(", ")}',
  );
  stdout.writeln('실행형=$runnable 부분/기타=$snippet 의사코드=$pseudo 잘못된=$incorrect');
  stdout.writeln('출처 있음=$withSource 검토일 있음=$withReview 최신확인필요=$needsFresh');
}

String _normalize(String s) =>
    s.toLowerCase().replaceAll(RegExp(r'\s+'), ' ').trim();

double _jaccardSimilarity(String a, String b) {
  final sa = _normalize(a).split(' ').where((w) => w.length > 2).toSet();
  final sb = _normalize(b).split(' ').where((w) => w.length > 2).toSet();
  if (sa.isEmpty || sb.isEmpty) return 0;
  final inter = sa.intersection(sb).length;
  final union = sa.union(sb).length;
  return inter / union;
}

double _normalizedCodeSimilarity(String a, String b) {
  String norm(String c) => c
      .replaceAll(RegExp(r'#.*'), '')
      .replaceAll(RegExp(r'//.*'), '')
      .replaceAll(RegExp(r'\s+'), '')
      .toLowerCase();
  final na = norm(a);
  final nb = norm(b);
  if (na.isEmpty || nb.isEmpty) return 0;
  final minLen = min(na.length, nb.length);
  var match = 0;
  for (var i = 0; i < minLen; i++) {
    if (na[i] == nb[i]) match++;
  }
  return match / max(na.length, nb.length);
}
