import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../models/enums.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class ProjectScreen extends StatelessWidget {
  const ProjectScreen({super.key, required this.projectId});

  final String projectId;

  static const _projectTitles = {
    'python-mini': 'Python 미니프로젝트',
    'flutter-mini': 'Flutter 미니프로젝트',
    'api': 'API 프로젝트',
    'database': '데이터베이스 프로젝트',
    'automation': '자동화 프로젝트',
    'ai': 'AI 연동 프로젝트',
    'code-review': '코드리뷰 실습',
    'deploy': '배포 실습',
    'refactor': '리팩터링 실습',
    'system-design': '시스템 설계 실습',
  };

  @override
  Widget build(BuildContext context) {
    final title = _projectTitles[projectId] ?? projectId;
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;
    final lessons = [
      ...repo.searchLessons(title),
      ...repo.lessonsByDomain(ContentDomain.projects),
    ];
    final seen = <String>{};
    final items = [
      for (final l in lessons)
        if (seen.add(l.id)) l,
    ];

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
                '목표 · 요구사항 · 단계별 구현 · 테스트 · 완료조건 · 확장과제',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 24),
              SectionCard(
                title: '프로젝트 개요',
                icon: Icons.rocket_launch_outlined,
                child: Text(
                  '$title 실습입니다. 아래 관련 강의를 따라가며 설계·구현·테스트를 완료하세요.',
                ),
              ),
              const SizedBox(height: 16),
              if (items.isEmpty)
                const SectionCard(
                  title: '안내',
                  icon: Icons.info_outline,
                  child: Text('관련 프로젝트 강의를 불러오는 중입니다.'),
                )
              else
                ...items.take(12).map((lesson) {
                  return Card(
                    child: ListTile(
                      title: Text(lesson.title),
                      subtitle: Text(lesson.summary),
                      trailing: DifficultyBadge(difficulty: lesson.difficulty),
                      onTap: () {
                        appState.selectLesson(lesson.id);
                        context.go('/lesson/${lesson.id}');
                      },
                    ),
                  );
                }),
              const SizedBox(height: 16),
              OutlinedButton(
                onPressed: () => context.go('/domain/projects'),
                child: const Text('전체 프로젝트 과정'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
