import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../data/menu_catalog.dart';
import '../models/lesson.dart';
import '../models/enums.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/responsive.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class DomainScreen extends StatefulWidget {
  const DomainScreen({super.key, this.domain, this.menuId})
    : assert(domain != null || menuId != null);

  final ContentDomain? domain;
  final String? menuId;

  @override
  State<DomainScreen> createState() => _DomainScreenState();
}

class _DomainScreenState extends State<DomainScreen> {
  Difficulty? _difficulty;
  CareerLevel? _career;
  bool? _completed;
  bool? _bookmarked;

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;

    String title;
    String description;
    List<Lesson> allItems;

    if (widget.menuId != null) {
      final menuItem = menuItemById(widget.menuId!);
      title = menuItem?.title ?? widget.menuId!;
      description = '메뉴 ${menuItem?.number ?? ''} · 세부 강의 탐색';
      final prefix = menuItem?.lessonPrefix;
      allItems = prefix == null
          ? repo.lessons
          : repo.lessonsByMenuPrefix(prefix);
      if (allItems.isEmpty && menuItem != null) {
        allItems = repo.searchLessons(menuItem.title);
      }
      if (allItems.isEmpty && widget.domain != null) {
        allItems = repo.lessonsByDomain(widget.domain!);
      }
    } else {
      title = widget.domain!.label;
      description = _courseDescription(widget.domain!);
      allItems = repo.lessonsByDomain(widget.domain!);
    }

    var items = allItems;
    if (_difficulty != null) {
      items = items.where((l) => l.difficulty == _difficulty).toList();
    }
    if (_career != null) {
      items = items.where((l) => l.careerLevel == _career).toList();
    }
    if (_completed == true) {
      items = items.where((l) => appState.isLessonComplete(l.id)).toList();
    } else if (_completed == false) {
      items = items.where((l) => !appState.isLessonComplete(l.id)).toList();
    }
    if (_bookmarked == true) {
      items = items.where((l) => appState.isBookmarked(l.id)).toList();
    }

    final totalMinutes = allItems.fold<int>(
      0,
      (sum, l) => sum + l.estimatedMinutes,
    );
    final done = allItems.where((l) => appState.isLessonComplete(l.id)).length;
    final completion = allItems.isEmpty ? 0.0 : done / allItems.length * 100;
    final diffDist = <Difficulty, int>{};
    for (final l in allItems) {
      diffDist[l.difficulty] = (diffDist[l.difficulty] ?? 0) + 1;
    }

    final isMobile = Breakpoints.isMobile(context);
    return SingleChildScrollView(
      padding: EdgeInsets.all(isMobile ? 16 : 24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              CompactTitle(
                title,
                maxLines: isMobile ? 2 : 3,
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontSize: isMobile ? 22 : null,
                ),
              ),
              const SizedBox(height: 8),
              if (!isMobile || description.length < 80)
                Text(
                  description,
                  maxLines: isMobile ? 2 : 4,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
              if (!isMobile || description.length < 80)
                const SizedBox(height: 16),
              if (isMobile && description.length >= 80) ...[
                Text(
                  description,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                const SizedBox(height: 12),
              ],
              SectionCard(
                title: '과정 개요',
                icon: Icons.school_outlined,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _StatRow('총 강의', '${allItems.length}개'),
                    _StatRow('예상 학습시간', '약 $totalMinutes분'),
                    _StatRow(
                      '완료율',
                      '${completion.toStringAsFixed(0)}% ($done/${allItems.length})',
                    ),
                    if (diffDist.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Text(
                        '난이도 분포',
                        style: Theme.of(context).textTheme.labelLarge,
                      ),
                      const SizedBox(height: 4),
                      Wrap(
                        spacing: 8,
                        runSpacing: 4,
                        children: diffDist.entries.map((e) {
                          return Chip(
                            label: Text('${e.key.label} ${e.value}'),
                            visualDensity: VisualDensity.compact,
                          );
                        }).toList(),
                      ),
                    ],
                  ],
                ),
              ),
              const SizedBox(height: 12),
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(
                  children: [
                    _FilterChip<Difficulty>(
                      label: '난이도',
                      value: _difficulty,
                      items: Difficulty.values,
                      labelOf: (d) => d.label,
                      onChanged: (v) => setState(() => _difficulty = v),
                    ),
                    _FilterChip<CareerLevel>(
                      label: '경력',
                      value: _career,
                      items: CareerLevel.values,
                      labelOf: (d) => d.label,
                      onChanged: (v) => setState(() => _career = v),
                    ),
                    FilterChip(
                      label: const Text('완료'),
                      selected: _completed == true,
                      onSelected: (_) => setState(() {
                        _completed = _completed == true ? null : true;
                      }),
                    ),
                    FilterChip(
                      label: const Text('미완료'),
                      selected: _completed == false,
                      onSelected: (_) => setState(() {
                        _completed = _completed == false ? null : false;
                      }),
                    ),
                    FilterChip(
                      label: const Text('북마크'),
                      selected: _bookmarked == true,
                      onSelected: (_) => setState(() {
                        _bookmarked = _bookmarked == true ? null : true;
                      }),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 16),
              Text(
                '강의 목록 ${items.length}개',
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const SizedBox(height: 12),
              if (items.isEmpty)
                SectionCard(
                  title: '콘텐츠 준비 중',
                  icon: Icons.hourglass_empty,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('필터 조건에 맞는 강의가 없습니다.'),
                      if (widget.menuId != null) ...[
                        const SizedBox(height: 12),
                        Text('메뉴 ID: ${widget.menuId}'),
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
                        '${lesson.chapter} · ${lesson.estimatedMinutes}분 · ${lesson.reviewStatus.label}',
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

  String _courseDescription(ContentDomain domain) {
    return switch (domain) {
      ContentDomain.fundamentals => '컴퓨터·네트워크·자료구조 등 개발 기본기 과정',
      ContentDomain.python => 'Python 입문부터 실무·자동화·데이터까지',
      ContentDomain.dart => 'Dart 언어와 Null Safety·비동기',
      ContentDomain.flutter => 'Flutter 앱 개발·상태관리·배포',
      ContentDomain.tools => 'VS Code·Visual Studio·Android Studio·Git·GitHub',
      ContentDomain.practical => 'API·DB·배포·보안 등 실무 개발',
      ContentDomain.senior => '5년 이상: 설계·분산·리더십·기술부채',
      ContentDomain.ai => 'LLM·RAG·프롬프트·가드레일·AI 검증',
      ContentDomain.projects => '프로젝트 실습·캡스톤',
      _ => '학습 콘텐츠',
    };
  }
}

class _StatRow extends StatelessWidget {
  const _StatRow(this.label, this.value);

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        children: [
          SizedBox(
            width: 120,
            child: Text(label, style: Theme.of(context).textTheme.bodySmall),
          ),
          Text(value, style: Theme.of(context).textTheme.bodyMedium),
        ],
      ),
    );
  }
}

class _FilterChip<T> extends StatelessWidget {
  const _FilterChip({
    required this.label,
    required this.value,
    required this.items,
    required this.labelOf,
    required this.onChanged,
  });

  final String label;
  final T? value;
  final List<T> items;
  final String Function(T) labelOf;
  final ValueChanged<T?> onChanged;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: PopupMenuButton<T?>(
        onSelected: onChanged,
        itemBuilder: (context) => [
          PopupMenuItem(value: null, child: Text('$label 전체')),
          ...items.map(
            (item) => PopupMenuItem(value: item, child: Text(labelOf(item))),
          ),
        ],
        child: Chip(
          label: Text(value == null ? label : labelOf(value as T)),
          deleteIcon: value == null ? null : const Icon(Icons.close, size: 16),
          onDeleted: value == null ? null : () => onChanged(null),
        ),
      ),
    );
  }
}
