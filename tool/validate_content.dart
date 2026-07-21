import 'dart:io';

import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/models/enums.dart';

const _minimums = <String, int>{
  'fundamentals': 35,
  'python': 45,
  'dart': 30,
  'flutter': 35,
  'tools_vscode': 15,
  'tools_vs': 15,
  'tools_android': 15,
  'tools_git': 15,
  'tools_github': 15,
  'practical': 35,
  'senior': 40,
  'ai': 40,
  'projects': 20,
  'quizzes': 200,
  'terms': 200,
  'commands': 100,
  'roadmaps': 13,
};

void main() {
  final errors = <String>[];
  final warnings = <String>[];

  final lessonIds = <String>{};
  for (final lesson in allLessons) {
    if (lesson.id.isEmpty) errors.add('Lesson with empty id');
    if (!lessonIds.add(lesson.id)) {
      errors.add('Duplicate lesson id: ${lesson.id}');
    }
    if (lesson.title.isEmpty || lesson.summary.isEmpty) {
      errors.add('Empty title/summary: ${lesson.id}');
    }
    if (lesson.objectives.isEmpty) errors.add('Empty objectives: ${lesson.id}');
    if (!_isValidDifficulty(lesson.difficulty)) {
      errors.add('Invalid difficulty on lesson ${lesson.id}');
    }
  }

  final quizIds = <String>{};
  for (final quiz in allQuizzes) {
    if (!quizIds.add(quiz.id)) errors.add('Duplicate quiz id: ${quiz.id}');
    if (quiz.question.isEmpty) errors.add('Empty quiz question: ${quiz.id}');
    if (quiz.choices.length != 4) {
      errors.add('Quiz ${quiz.id} must have 4 choices');
    }
    if (!quiz.isValidAnswer) {
      errors.add('Invalid quiz answer index: ${quiz.id}');
    }
    if (quiz.wrongReasons.length != 3) {
      errors.add('Quiz ${quiz.id} needs 3 wrongReasons');
    }
    for (final lid in quiz.relatedLessonIds) {
      if (!lessonIds.contains(lid)) {
        errors.add('Quiz ${quiz.id} references missing lesson $lid');
      }
    }
  }

  final termIds = <String>{};
  for (final term in allTerms) {
    if (!termIds.add(term.id)) errors.add('Duplicate term id: ${term.id}');
    if (term.term.isEmpty || term.definition.isEmpty) {
      errors.add('Empty term fields: ${term.id}');
    }
    for (final lid in term.relatedLessonIds) {
      if (!lessonIds.contains(lid)) {
        errors.add('Term ${term.id} references missing lesson $lid');
      }
    }
  }

  for (final cmd in allCommands) {
    if (cmd.id.isEmpty || cmd.command.isEmpty) {
      errors.add('Empty command fields: ${cmd.id}');
    }
  }

  for (final rm in allRoadmaps) {
    if (rm.title.isEmpty || rm.steps.isEmpty) {
      errors.add('Invalid roadmap: ${rm.id}');
    }
    for (final step in rm.steps) {
      if (!lessonIds.contains(step.lessonId)) {
        errors.add(
          'Roadmap ${rm.id} references missing lesson ${step.lessonId}',
        );
      }
    }
  }

  if (!lessonIds.contains('compare-python-dart')) {
    errors.add('Missing required lesson id compare-python-dart');
  }

  int countDomain(ContentDomain d) =>
      allLessons.where((l) => l.domain == d).length;

  int countToolsPrefix(String prefix) =>
      allLessons.where((l) => l.id.startsWith(prefix)).length;

  final counts = <String, int>{
    'fundamentals': countDomain(ContentDomain.fundamentals),
    'python': countDomain(ContentDomain.python),
    'dart': countDomain(ContentDomain.dart),
    'flutter': countDomain(ContentDomain.flutter),
    'tools_vscode': countToolsPrefix('tool-vscode-'),
    'tools_vs': countToolsPrefix('tool-vs-'),
    'tools_android': countToolsPrefix('tool-as-'),
    'tools_git': countToolsPrefix('tool-git-'),
    'tools_github': countToolsPrefix('tool-gh-'),
    'practical': countDomain(ContentDomain.practical),
    'senior': countDomain(ContentDomain.senior),
    'ai': countDomain(ContentDomain.ai),
    'projects': countDomain(ContentDomain.projects),
    'quizzes': allQuizzes.length,
    'terms': allTerms.length,
    'commands': allCommands.length,
    'roadmaps': allRoadmaps.length,
    'total_lessons': allLessons.length,
  };

  stdout.writeln('=== SotongDev Content Validation ===');
  for (final entry in counts.entries) {
    stdout.writeln('  ${entry.key}: ${entry.value}');
  }

  stdout.writeln('\nMinimum checks:');
  for (final entry in _minimums.entries) {
    final got = counts[entry.key] ?? 0;
    final ok = got >= entry.value;
    stdout.writeln(
      '  ${entry.key}: $got >= ${entry.value} -> ${ok ? 'OK' : 'FAIL'}',
    );
    if (!ok) {
      errors.add('Minimum not met: ${entry.key} ($got < ${entry.value})');
    }
  }

  if (warnings.isNotEmpty) {
    stdout.writeln('\nWarnings (${warnings.length}):');
    for (final w in warnings) {
      stdout.writeln('  - $w');
    }
  }

  if (errors.isNotEmpty) {
    stdout.writeln('\nErrors (${errors.length}):');
    for (final e in errors) {
      stdout.writeln('  - $e');
    }
    exit(1);
  }

  stdout.writeln('\nAll checks passed.');
}

bool _isValidDifficulty(Difficulty d) => Difficulty.values.contains(d);
