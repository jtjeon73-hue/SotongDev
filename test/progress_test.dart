import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sotong_dev/providers/app_state.dart';
import 'package:sotong_dev/services/local_storage.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late AppState state;

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final storage = LocalStorage(prefs);
    await storage.init();
    state = AppState(storage);
    await state.load();
  });

  test('bookmark toggle persists in memory', () async {
    expect(state.isBookmarked('fund-cpu'), isFalse);
    await state.toggleBookmark('fund-cpu');
    expect(state.isBookmarked('fund-cpu'), isTrue);
    await state.toggleBookmark('fund-cpu');
    expect(state.isBookmarked('fund-cpu'), isFalse);
  });

  test('mark complete updates progress', () async {
    expect(state.isLessonComplete('fund-cpu'), isFalse);
    await state.markComplete('fund-cpu');
    expect(state.isLessonComplete('fund-cpu'), isTrue);
    expect(state.overallProgressPercent, greaterThan(0));
  });

  test('quiz wrong answer goes to wrong list', () async {
    await state.recordQuiz('q-fund-cpu', 1, false);
    expect(state.wrongQuizIds.contains('q-fund-cpu'), isTrue);
    await state.recordQuiz('q-fund-cpu', 0, true);
    expect(state.wrongQuizIds.contains('q-fund-cpu'), isFalse);
  });

  test('recent lessons recorded', () async {
    await state.recordRecent('fund-memory');
    expect(state.recentLessons.first, 'fund-memory');
  });
}
