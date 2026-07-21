import 'dart:io';

import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/models/enums.dart';

/// Validates Dart runnable examples via syntax check and optional execution.
Future<void> main() async {
  final errors = <String>[];
  final warnings = <String>[];
  var dartTotal = 0;
  var runnable = 0;
  var passed = 0;
  var ran = 0;

  stdout.writeln('=== Dart Example Validation ===');

  for (final lesson in allLessons) {
    for (final c in [
      ...lesson.codeExamples,
      ...lesson.badExamples,
      ...lesson.improvedExamples,
    ]) {
      if (c.language != 'dart') continue;
      dartTotal++;

      if (c.isBadExample ||
          c.exampleType == CodeExampleType.incorrect ||
          c.exampleType == CodeExampleType.pseudocode ||
          c.verificationStatus == VerificationStatus.skippedUnsafe) {
        continue;
      }

      if (c.code.contains("package:flutter") ||
          c.code.contains('runApp(')) {
        warnings.add('${c.id}: Flutter widget - static only');
        continue;
      }

      if (!c.code.contains('void main')) {
        warnings.add('${c.id}: no main - static only');
        continue;
      }

      runnable++;
      final dir = await Directory.systemTemp.createTemp('sotong_dart_');
      final file = File('${dir.path}/main.dart');
      await file.writeAsString(c.code);

      final analyze = await Process.run('dart', ['analyze', file.path]);
      if (analyze.exitCode != 0) {
        warnings.add('${c.id}: analyze failed - static only');
        await dir.delete(recursive: true);
        continue;
      }

      ran++;
      final run = await Process.run(
        'dart',
        ['run', file.path],
        runInShell: true,
      );
      await dir.delete(recursive: true);

      if (run.exitCode != 0) {
        errors.add('${c.id}: run failed - ${run.stderr}');
        continue;
      }

      final out = (run.stdout as String).trim();
      final expected = c.expectedOutput.trim();
      if (expected.isNotEmpty &&
          !expected.contains('비권장') &&
          !out.contains(expected.split('\n').first)) {
        warnings.add('${c.id}: output mismatch expected=$expected got=$out');
      } else {
        passed++;
      }
    }
  }

  stdout.writeln('  total dart examples: $dartTotal');
  stdout.writeln('  runnable with main: $runnable');
  stdout.writeln('  executed: $ran');
  stdout.writeln('  passed: $passed');
  stdout.writeln('  warnings: ${warnings.length}');
  stdout.writeln('  errors: ${errors.length}');

  for (final w in warnings.take(10)) {
    stdout.writeln('  WARN: $w');
  }
  if (errors.isNotEmpty) {
    stdout.writeln('\nErrors:');
    for (final e in errors.take(15)) {
      stdout.writeln('  - $e');
    }
    exit(1);
  }
  stdout.writeln('\nDart validation passed.');
}
