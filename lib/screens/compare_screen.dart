import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import '../theme/responsive.dart';
import '../widgets/section_card.dart';

class CompareScreen extends StatelessWidget {
  const CompareScreen({super.key});

  static const _rows = [
    ('타입 시스템', '동적 + 타입힌트', '정적 + Null Safety'),
    ('Null 처리', 'None / optional typing', 'nullable · non-nullable · late'),
    ('비동기', 'async/await · asyncio', 'Future · async/await · Stream'),
    ('객체지향', '클래스 · 다중상속 없음', '클래스 · mixin · interface'),
    ('컬렉션', 'list · dict · set', 'List · Map · Set · Record'),
    ('패키지', 'pip · venv · pyproject', 'pub · pubspec.yaml'),
    ('UI 개발', 'tkinter · 웹 프레임워크', 'Flutter Widget'),
    ('테스트', 'pytest · unittest', 'test · flutter_test'),
    ('주요 활용', '데이터 · AI · 자동화', '모바일 · Web · Flutter'),
    ('실행', '인터프리터', 'AOT/JIT 컴파일'),
  ];

  @override
  Widget build(BuildContext context) {
    final isMobile = Breakpoints.isMobile(context);
    return PageScroll(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Python vs Dart 비교',
            style: Theme.of(context).textTheme.headlineMedium,
          ),
          const SizedBox(height: 8),
          Text(
            '두 언어의 핵심 차이를 한눈에 비교합니다',
            maxLines: isMobile ? 2 : 3,
            overflow: TextOverflow.ellipsis,
            style: Theme.of(
              context,
            ).textTheme.bodyMedium?.copyWith(color: AppColors.textSecondary),
          ),
          const SizedBox(height: 24),
          SectionCard(
            title: '비교표',
            icon: Icons.compare_arrows,
            child: ScrollConfiguration(
              behavior: ScrollConfiguration.of(
                context,
              ).copyWith(scrollbars: !isMobile, overscroll: false),
              child: SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                primary: false,
                physics: const ClampingScrollPhysics(),
                child: DataTable(
                  headingRowColor: WidgetStateProperty.all(AppColors.navyLight),
                  columns: const [
                    DataColumn(label: Text('항목')),
                    DataColumn(label: Text('Python')),
                    DataColumn(label: Text('Dart')),
                  ],
                  rows: _rows
                      .map(
                        (row) => DataRow(
                          cells: [
                            DataCell(
                              Text(
                                row.$1,
                                style: const TextStyle(
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                            DataCell(Text(row.$2)),
                            DataCell(Text(row.$3)),
                          ],
                        ),
                      )
                      .toList(),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
