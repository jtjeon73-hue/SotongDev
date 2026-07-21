import 'dart:convert';
import 'dart:io';

import 'package:sotong_dev/data/catalog.dart';

void main() {
  final examples = <Map<String, dynamic>>[];

  for (final lesson in allLessons) {
    for (final c in [
      ...lesson.codeExamples,
      ...lesson.badExamples,
      ...lesson.improvedExamples,
    ]) {
      if (c.language != 'python') continue;
      examples.add({
        'id': c.id,
        'lessonId': lesson.id,
        'code': c.code,
        'expected': c.expectedOutput,
        'bad': c.isBadExample,
        'type': c.exampleType.name,
        'verification': c.verificationStatus.name,
        'runnable': c.isRunnable,
      });
    }
  }

  stdout.writeln(jsonEncode(examples));
}
