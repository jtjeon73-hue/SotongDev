import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sotong_dev/data/catalog.dart';
import 'package:sotong_dev/theme/responsive.dart';

void main() {
  test('content counts remain after mobile scroll fixes', () {
    expect(allLessons.length, 382);
    expect(allQuizzes.length, 382);
    expect(allTerms.length, 382);
    expect(allCommands.length, greaterThanOrEqualTo(100));
  });

  testWidgets('PageScroll uses a single primary vertical scroll', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: PageScroll(
            child: Column(
              children: [
                Text('header'),
                SizedBox(height: 2000, child: Text('long body')),
              ],
            ),
          ),
        ),
      ),
    );

    expect(find.byType(SingleChildScrollView), findsOneWidget);
    final scroll = tester.widget<SingleChildScrollView>(
      find.byType(SingleChildScrollView),
    );
    expect(scroll.scrollDirection, Axis.vertical);
    expect(scroll.primary, isTrue);
  });

  test('breakpoints treat under 768 as mobile', () {
    expect(Breakpoints.mobile, 768);
    expect(Breakpoints.tablet, 1100);
  });
}
