import 'package:flutter_test/flutter_test.dart';
import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/models/enums.dart';
import 'package:sotong_dev/services/content_repository.dart';

void main() {
  final repo = ContentRepository.instance;

  test('all lesson ids are unique', () {
    final ids = allLessons.map((l) => l.id).toList();
    expect(ids.toSet().length, ids.length);
  });

  test('all quiz ids are unique and answers valid', () {
    final ids = allQuizzes.map((q) => q.id).toList();
    expect(ids.toSet().length, ids.length);
    for (final q in allQuizzes) {
      expect(q.isValidAnswer, isTrue, reason: q.id);
      expect(q.explanation.isNotEmpty, isTrue);
      expect(q.choices.length, greaterThanOrEqualTo(2));
    }
  });

  test('related lesson ids exist', () {
    final ids = allLessons.map((l) => l.id).toSet();
    for (final l in allLessons) {
      for (final r in l.relatedLessonIds) {
        expect(ids.contains(r), isTrue, reason: '${l.id} -> $r');
      }
    }
  });

  test('domain minimum lesson counts', () {
    int count(ContentDomain d) => allLessons.where((l) => l.domain == d).length;
    expect(count(ContentDomain.fundamentals), greaterThanOrEqualTo(35));
    expect(count(ContentDomain.python), greaterThanOrEqualTo(45));
    expect(count(ContentDomain.dart), greaterThanOrEqualTo(30));
    expect(count(ContentDomain.flutter), greaterThanOrEqualTo(35));
    expect(count(ContentDomain.practical), greaterThanOrEqualTo(35));
    expect(count(ContentDomain.senior), greaterThanOrEqualTo(40));
    expect(count(ContentDomain.ai), greaterThanOrEqualTo(40));
    expect(count(ContentDomain.projects), greaterThanOrEqualTo(20));
  });

  test('code examples have required fields', () {
    var n = 0;
    for (final l in allLessons) {
      for (final c in [
        ...l.codeExamples,
        ...l.badExamples,
        ...l.improvedExamples,
      ]) {
        n++;
        expect(c.language.isNotEmpty, isTrue, reason: c.id);
        expect(c.code.isNotEmpty, isTrue, reason: c.id);
        expect(c.expectedOutput.isNotEmpty, isTrue, reason: c.id);
      }
    }
    expect(n, greaterThanOrEqualTo(120));
  });

  test('content counts meet targets', () {
    expect(allQuizzes.length, greaterThanOrEqualTo(200));
    expect(allTerms.length, greaterThanOrEqualTo(200));
    expect(allCommands.length, greaterThanOrEqualTo(100));
    expect(allRoadmaps.length, greaterThanOrEqualTo(13));
  });

  test('search finds python lessons', () {
    final r = repo.searchLessons('Python');
    expect(r, isNotEmpty);
  });

  test('filter by domain', () {
    expect(repo.lessonsByDomain(ContentDomain.ai), isNotEmpty);
  });

  test('roadmap steps reference existing lessons when possible', () {
    final ids = allLessons.map((l) => l.id).toSet();
    for (final rm in allRoadmaps) {
      expect(rm.title.isNotEmpty, isTrue);
      expect(rm.steps, isNotEmpty);
      for (final s in rm.steps) {
        expect(
          ids.contains(s.lessonId),
          isTrue,
          reason: '${rm.id} ${s.lessonId}',
        );
      }
    }
  });

  test('compare-python-dart lesson exists', () {
    expect(repo.lessonById('compare-python-dart'), isNotNull);
  });

  test('glossary terms unique', () {
    final ids = allTerms.map((t) => t.id).toList();
    expect(ids.toSet().length, ids.length);
  });
}
