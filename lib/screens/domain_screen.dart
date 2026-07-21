import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../data/menu_catalog.dart';
import '../models/lesson.dart';
import '../models/enums.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class DomainScreen extends StatelessWidget {
  const DomainScreen({super.key, this.domain, this.menuId})
    : assert(domain != null || menuId != null);

  final ContentDomain? domain;
  final String? menuId;

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;

    String title;
    List<Lesson> items;

    if (menuId != null) {
      final menuItem = menuItemById(menuId!);
      title = menuItem?.title ?? menuId!;
      final prefix = menuItem?.lessonPrefix;
      items = prefix == null
          ? repo.lessons
          : repo.lessonsByMenuPrefix(prefix);
      if (items.isEmpty && menuItem != null) {
        items = repo.searchLessons(menuItem.title);
      }
      if (items.isEmpty && domain != null) {
        items = repo.lessonsByDomain(domain!);
      }
    } else {
      title = domain!.label;
      items = repo.lessonsByDomain(domain!);
    }

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 8),
              Text(
                '${items.length}개 레슨',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 24),
              if (items.isEmpty)
                SectionCard(
                  title: '콘텐츠 준비 중',
                  icon: Icons.hourglass_empty,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('이 영역의 학습 콘텐츠가 곧 등록됩니다.'),
                      if (menuId != null) ...[
                        const SizedBox(height: 12),
                        Text('메뉴 ID: $menuId'),
                      ],
                    ],
                  ),
                )
              else
                ...items.map((lesson) {
                  return Card(
                    child: ListTile(
                      title: Text(lesson.title),
                      subtitle: Text(
                        '${lesson.chapter} · ${lesson.estimatedMinutes}분',
                      ),
                      trailing: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          if (appState.isLessonComplete(lesson.id))
                            const Icon(
                              Icons.check_circle,
                              color: Colors.green,
                              size: 18,
                            ),
                          const SizedBox(width: 8),
                          DifficultyBadge(
                            difficulty: lesson.difficulty,
                            compact: true,
                          ),
                        ],
                      ),
                      onTap: () => context.go('/lesson/${lesson.id}'),
                    ),
                  );
                }),
            ],
          ),
        ),
      ),
    );
  }
}
