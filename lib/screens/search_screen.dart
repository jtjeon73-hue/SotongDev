import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../models/enums.dart';
import '../models/lesson.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key, this.initialQuery = ''});

  final String initialQuery;

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  late final TextEditingController _controller = TextEditingController(
    text: widget.initialQuery,
  );

  ContentDomain? _domain;
  Difficulty? _difficulty;
  CareerLevel? _career;
  Importance? _importance;
  int? _maxMinutes;
  bool? _completed;
  bool? _bookmarked;

  @override
  void initState() {
    super.initState();
    if (widget.initialQuery.isNotEmpty) {
      context.read<AppState>().setSearchQuery(widget.initialQuery);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  List<Lesson> _filterLessons(AppState appState) {
    var results = ContentRepository.instance.searchLessons(_controller.text);
    if (_domain != null) {
      results = results.where((l) => l.domain == _domain).toList();
    }
    if (_difficulty != null) {
      results = results.where((l) => l.difficulty == _difficulty).toList();
    }
    if (_career != null) {
      results = results.where((l) => l.careerLevel == _career).toList();
    }
    if (_importance != null) {
      results = results.where((l) => l.importance == _importance).toList();
    }
    if (_maxMinutes != null) {
      results = results
          .where((l) => l.estimatedMinutes <= _maxMinutes!)
          .toList();
    }
    if (_completed == true) {
      results = results.where((l) => appState.isLessonComplete(l.id)).toList();
    } else if (_completed == false) {
      results = results.where((l) => !appState.isLessonComplete(l.id)).toList();
    }
    if (_bookmarked == true) {
      results = results.where((l) => appState.isBookmarked(l.id)).toList();
    }
    return results;
  }

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final results = _filterLessons(appState);
    final quizzes = ContentRepository.instance.searchQuizzes(_controller.text);

    return Padding(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 960),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('검색', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 16),
              TextField(
                controller: _controller,
                decoration: InputDecoration(
                  hintText: '키워드를 입력하세요',
                  prefixIcon: const Icon(Icons.search),
                  suffixIcon: IconButton(
                    icon: const Icon(Icons.clear),
                    onPressed: () {
                      _controller.clear();
                      setState(() {});
                    },
                  ),
                ),
                onChanged: (_) => setState(() {}),
                onSubmitted: (q) => appState.setSearchQuery(q),
              ),
              const SizedBox(height: 12),
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(
                  children: [
                    _FilterChip<ContentDomain>(
                      label: '도메인',
                      value: _domain,
                      items: ContentDomain.values,
                      labelOf: (d) => d.label,
                      onChanged: (v) => setState(() => _domain = v),
                    ),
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
                    _FilterChip<Importance>(
                      label: '중요도',
                      value: _importance,
                      items: Importance.values,
                      labelOf: (d) => d.label,
                      onChanged: (v) => setState(() => _importance = v),
                    ),
                    FilterChip(
                      label: Text(
                        _maxMinutes == null ? '시간' : '≤$_maxMinutes분',
                      ),
                      selected: _maxMinutes != null,
                      onSelected: (_) {
                        setState(() {
                          _maxMinutes = _maxMinutes == null
                              ? 30
                              : _maxMinutes == 30
                              ? 60
                              : null;
                        });
                      },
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
                '레슨 ${results.length} · 퀴즈 ${quizzes.length}',
                style: Theme.of(
                  context,
                ).textTheme.bodySmall?.copyWith(color: AppColors.textSecondary),
              ),
              const SizedBox(height: 12),
              Expanded(
                child: results.isEmpty && quizzes.isEmpty
                    ? EmptyContentPlaceholder(
                        message: _controller.text.isEmpty
                            ? '검색어를 입력하거나 필터를 선택하세요'
                            : '검색 결과가 없습니다',
                      )
                    : ListView(
                        children: [
                          if (results.isNotEmpty) ...[
                            Text(
                              '레슨',
                              style: Theme.of(context).textTheme.titleMedium,
                            ),
                            const SizedBox(height: 8),
                            ...results.map((l) => _ResultTile(lesson: l)),
                          ],
                          if (quizzes.isNotEmpty) ...[
                            const SizedBox(height: 16),
                            Text(
                              '퀴즈',
                              style: Theme.of(context).textTheme.titleMedium,
                            ),
                            const SizedBox(height: 8),
                            ...quizzes.map(
                              (q) => ListTile(
                                title: Text(q.question),
                                trailing: DifficultyBadge(
                                  difficulty: q.difficulty,
                                  compact: true,
                                ),
                                onTap: () => context.go('/quiz/${q.id}'),
                              ),
                            ),
                          ],
                        ],
                      ),
              ),
            ],
          ),
        ),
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

class _ResultTile extends StatelessWidget {
  const _ResultTile({required this.lesson});

  final Lesson lesson;

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    return Card(
      child: ListTile(
        title: Text(lesson.title),
        subtitle: Text('${lesson.domain.label} · ${lesson.estimatedMinutes}분'),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (appState.isLessonComplete(lesson.id))
              const Icon(
                Icons.check_circle,
                color: AppColors.success,
                size: 18,
              ),
            const SizedBox(width: 8),
            DifficultyBadge(difficulty: lesson.difficulty, compact: true),
          ],
        ),
        onTap: () => context.go('/lesson/${lesson.id}'),
      ),
    );
  }
}
