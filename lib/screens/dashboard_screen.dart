import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../data/menu_catalog.dart';
import '../models/enums.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../theme/responsive.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;
    final now = DateTime.now();

    final isMobile = Breakpoints.isMobile(context);
    return SingleChildScrollView(
      padding: EdgeInsets.all(isMobile ? 16 : 24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 1200),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _HeroHeader(appState: appState),
              SizedBox(height: isMobile ? 16 : 24),
              LayoutBuilder(
                builder: (context, constraints) {
                  final wide = constraints.maxWidth > 900;
                  return Flex(
                    direction: wide ? Axis.horizontal : Axis.vertical,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Flexible(
                        flex: wide ? 2 : 0,
                        fit: wide ? FlexFit.tight : FlexFit.loose,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            DashboardSection(
                              title: '오늘의 학습',
                              action: TextButton(
                                onPressed: () => context.go('/today'),
                                child: const Text('자세히'),
                              ),
                              child: SectionCard(
                                title: '오늘 학습 목표',
                                icon: Icons.today,
                                child: Row(
                                  children: [
                                    ProgressRing(
                                      percent:
                                          appState.settings.dailyGoalMinutes ==
                                              0
                                          ? 0
                                          : (appState.todayStudyMinutes /
                                                    appState
                                                        .settings
                                                        .dailyGoalMinutes *
                                                    100)
                                                .clamp(0, 100),
                                    ),
                                    const SizedBox(width: 16),
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment:
                                            CrossAxisAlignment.start,
                                        children: [
                                          Text(
                                            '${appState.todayStudyMinutes}분 / ${appState.settings.dailyGoalMinutes}분',
                                            style: Theme.of(
                                              context,
                                            ).textTheme.titleMedium,
                                          ),
                                          const SizedBox(height: 4),
                                          Text(
                                            '이번 주 ${appState.weeklyStudyMinutes}분 학습',
                                            style: Theme.of(context)
                                                .textTheme
                                                .bodySmall
                                                ?.copyWith(
                                                  color:
                                                      AppColors.textSecondary,
                                                ),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ),
                            const SizedBox(height: 20),
                            DashboardSection(
                              title: '학습 이어하기',
                              child: _ContinueCard(appState: appState),
                            ),
                            const SizedBox(height: 20),
                            DashboardSection(
                              title: '전체 진행률',
                              child: SectionCard(
                                title: '학습 완료율',
                                icon: Icons.insights,
                                child: Column(
                                  children: [
                                    Row(
                                      children: [
                                        ProgressRing(
                                          percent:
                                              appState.overallProgressPercent,
                                          size: 72,
                                        ),
                                        const SizedBox(width: 16),
                                        Expanded(
                                          child: LinearProgressIndicator(
                                            value:
                                                appState
                                                    .overallProgressPercent /
                                                100,
                                            minHeight: 8,
                                            borderRadius: BorderRadius.circular(
                                              4,
                                            ),
                                          ),
                                        ),
                                      ],
                                    ),
                                    const SizedBox(height: 16),
                                    Wrap(
                                      spacing: 8,
                                      runSpacing: 8,
                                      children: appState.domainProgress.entries
                                          .where(
                                            (e) => repo
                                                .lessonsByDomain(e.key)
                                                .isNotEmpty,
                                          )
                                          .map(
                                            (e) => _DomainChip(
                                              domain: e.key,
                                              percent: e.value,
                                            ),
                                          )
                                          .toList(),
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      SizedBox(width: wide ? 24 : 0, height: wide ? 0 : 24),
                      Flexible(
                        fit: wide ? FlexFit.tight : FlexFit.loose,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            DashboardSection(
                              title: '오늘의 팁',
                              child: Column(
                                children: [
                                  _TipTile(
                                    title: '오늘의 코드',
                                    value:
                                        repo.tipLessonForDay(now)?.title ??
                                        '콘텐츠 준비 중',
                                    icon: Icons.code,
                                    onTap: repo.tipLessonForDay(now) == null
                                        ? null
                                        : () => context.go(
                                            '/lesson/${repo.tipLessonForDay(now)!.id}',
                                          ),
                                  ),
                                  const SizedBox(height: 8),
                                  _TipTile(
                                    title: '오늘의 용어',
                                    value:
                                        repo.tipTermForDay(now)?.term ??
                                        '콘텐츠 준비 중',
                                    icon: Icons.menu_book_outlined,
                                    onTap: () => context.go('/glossary'),
                                  ),
                                  const SizedBox(height: 8),
                                  _TipTile(
                                    title: '오늘의 Git/명령',
                                    value:
                                        repo.tipCommandForDay(now)?.command ??
                                        '콘텐츠 준비 중',
                                    icon: Icons.terminal,
                                  ),
                                  const SizedBox(height: 8),
                                  _TipTile(
                                    title: '오늘의 AI 활용',
                                    value: '프롬프트를 구체적으로 작성하세요',
                                    icon: Icons.auto_awesome,
                                    onTap: () => context.go('/domain/ai'),
                                  ),
                                ],
                              ),
                            ),
                            const SizedBox(height: 20),
                            DashboardSection(
                              title: '역량 맵',
                              child: SectionCard(
                                title: '도메인별 숙련도',
                                icon: Icons.hexagon_outlined,
                                child: Wrap(
                                  spacing: 8,
                                  runSpacing: 8,
                                  children: ContentDomain.values.map((d) {
                                    final pct = appState.domainProgress[d] ?? 0;
                                    return Chip(
                                      avatar: CircleAvatar(
                                        backgroundColor: AppColors.electricBlue
                                            .withValues(alpha: 0.2),
                                        child: Text(
                                          '${pct.toInt()}',
                                          style: const TextStyle(fontSize: 10),
                                        ),
                                      ),
                                      label: Text(d.label),
                                    );
                                  }).toList(),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  );
                },
              ),
              const SizedBox(height: 24),
              DashboardSection(
                title: '최근 · 즐겨찾기 · 복습',
                child: LayoutBuilder(
                  builder: (context, c) {
                    final cols = c.maxWidth > 900 ? 3 : 1;
                    return GridView.count(
                      crossAxisCount: cols,
                      shrinkWrap: true,
                      physics: const NeverScrollableScrollPhysics(),
                      mainAxisSpacing: 12,
                      crossAxisSpacing: 12,
                      childAspectRatio: cols == 1 ? 2.5 : 1.4,
                      children: [
                        _ListPanel(
                          title: '최근 학습',
                          empty: '최근 학습 기록이 없습니다',
                          items: appState.recentLessonObjects
                              .map((l) => _LinkItem(l.title, '/lesson/${l.id}'))
                              .toList(),
                        ),
                        _ListPanel(
                          title: '즐겨찾기',
                          empty: '즐겨찾기한 항목이 없습니다',
                          items: appState.bookmarkedLessons
                              .map((l) => _LinkItem(l.title, '/lesson/${l.id}'))
                              .toList(),
                          actionRoute: '/bookmarks',
                        ),
                        _ListPanel(
                          title: '틀린 퀴즈',
                          empty: '틀린 퀴즈가 없습니다',
                          items: appState.wrongQuizzes
                              .map(
                                (q) => _LinkItem(q.question, '/quiz/${q.id}'),
                              )
                              .toList(),
                          actionRoute: '/quizzes',
                        ),
                      ],
                    );
                  },
                ),
              ),
              const SizedBox(height: 24),
              DashboardSection(
                title: '복습 추천',
                child: appState.reviewSuggestions.isEmpty
                    ? const EmptyContentPlaceholder(
                        message: '학습 콘텐츠가 등록되면 추천이 표시됩니다',
                      )
                    : Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: appState.reviewSuggestions.map((l) {
                          return ActionChip(
                            label: Text(l.title),
                            avatar: DifficultyBadge(
                              difficulty: l.difficulty,
                              compact: true,
                            ),
                            onPressed: () => context.go('/lesson/${l.id}'),
                          );
                        }).toList(),
                      ),
              ),
              const SizedBox(height: 24),
              DashboardSection(
                title: '빠른 링크',
                child: Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final item in menuCatalog.first.items)
                      OutlinedButton.icon(
                        onPressed: () => context.go(item.route),
                        icon: const Icon(Icons.arrow_forward, size: 16),
                        label: Text(item.title),
                      ),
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

class _HeroHeader extends StatelessWidget {
  const _HeroHeader({required this.appState});

  final AppState appState;

  @override
  Widget build(BuildContext context) {
    final isMobile = Breakpoints.isMobile(context);
    final startButton = FilledButton.icon(
      onPressed: () {
        final lesson = appState.continueLesson;
        if (lesson != null) {
          context.go('/lesson/${lesson.id}');
        } else {
          context.go('/roadmap');
        }
      },
      icon: const Icon(Icons.play_arrow),
      label: const Text('학습 시작'),
    );

    return Container(
      width: double.infinity,
      padding: EdgeInsets.all(isMobile ? 14 : 24),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [AppColors.navySurface, AppColors.deepNavy],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(isMobile ? 12 : 16),
        border: Border.all(color: AppColors.border),
      ),
      child: isMobile
          ? Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Image.asset(
                      'assets/icons/logo-192.png',
                      width: 36,
                      height: 36,
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: CompactTitle(
                        'SotongDev',
                        maxLines: 1,
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                SizedBox(width: double.infinity, child: startButton),
              ],
            )
          : Row(
              children: [
                Image.asset('assets/icons/logo-192.png', width: 56, height: 56),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      CompactTitle(
                        'SotongDev',
                        maxLines: 1,
                        style: Theme.of(context).textTheme.headlineMedium
                            ?.copyWith(fontWeight: FontWeight.w800),
                      ),
                      Text(
                        '개발자·프로그래머 전문 학습 플랫폼',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          color: AppColors.textSecondary,
                        ),
                      ),
                    ],
                  ),
                ),
                startButton,
              ],
            ),
    );
  }
}

class _ContinueCard extends StatelessWidget {
  const _ContinueCard({required this.appState});

  final AppState appState;

  @override
  Widget build(BuildContext context) {
    final lesson = appState.continueLesson;
    if (lesson == null) {
      return const SectionCard(
        title: '이어할 레슨',
        icon: Icons.play_circle_outline,
        child: EmptyContentPlaceholder(message: '학습 콘텐츠가 등록되면 표시됩니다'),
      );
    }
    return SectionCard(
      title: lesson.title,
      subtitle: '${lesson.course} · ${lesson.estimatedMinutes}분',
      icon: Icons.play_circle_outline,
      trailing: DifficultyBadge(difficulty: lesson.difficulty),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(lesson.summary),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: () => context.go('/lesson/${lesson.id}'),
            child: const Text('이어서 학습'),
          ),
        ],
      ),
    );
  }
}

class _DomainChip extends StatelessWidget {
  const _DomainChip({required this.domain, required this.percent});

  final ContentDomain domain;
  final double percent;

  @override
  Widget build(BuildContext context) {
    return ActionChip(
      label: Text('${domain.label} ${percent.toStringAsFixed(0)}%'),
      onPressed: () => context.go('/domain/${domain.name}'),
    );
  }
}

class _TipTile extends StatelessWidget {
  const _TipTile({
    required this.title,
    required this.value,
    required this.icon,
    this.onTap,
  });

  final String title;
  final String value;
  final IconData icon;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: AppColors.cardBg,
      borderRadius: BorderRadius.circular(10),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(10),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(10),
            border: Border.all(color: AppColors.border),
          ),
          child: Row(
            children: [
              Icon(icon, color: AppColors.teal, size: 20),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title, style: Theme.of(context).textTheme.labelSmall),
                    Text(
                      value,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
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

class _LinkItem {
  const _LinkItem(this.label, this.route);
  final String label;
  final String route;
}

class _ListPanel extends StatelessWidget {
  const _ListPanel({
    required this.title,
    required this.empty,
    required this.items,
    this.actionRoute,
  });

  final String title;
  final String empty;
  final List<_LinkItem> items;
  final String? actionRoute;

  @override
  Widget build(BuildContext context) {
    return SectionCard(
      title: title,
      trailing: actionRoute == null
          ? null
          : TextButton(
              onPressed: () => context.go(actionRoute!),
              child: const Text('전체'),
            ),
      child: items.isEmpty
          ? Text(
              empty,
              style: Theme.of(
                context,
              ).textTheme.bodySmall?.copyWith(color: AppColors.textSecondary),
            )
          : Column(
              children: items.take(5).map((item) {
                return ListTile(
                  dense: true,
                  contentPadding: EdgeInsets.zero,
                  title: Text(
                    item.label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                  trailing: const Icon(Icons.chevron_right, size: 18),
                  onTap: () => context.go(item.route),
                );
              }).toList(),
            ),
    );
  }
}
